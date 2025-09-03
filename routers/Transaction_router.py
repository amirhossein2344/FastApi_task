import datetime
from typing import List
from auth import get_current_user
from sqlalchemy import select, func, cast, Date, True_, and_
from fastapi import Depends,HTTPException,APIRouter
import schemas as schemas
import models
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from dependencies import get_db
from sqlalchemy.orm import selectinload
from decimal import Decimal

router = APIRouter()


@router.post('/transaction/', response_model=schemas.TransactionResult)
async def decrease_transaction(
        trans: schemas.Transaction,
        db: AsyncSession = Depends(get_db)
, current_user : models.User = Depends(get_current_user)
):
    query_account = select(models.AccountBank).options(
        selectinload(models.AccountBank.owner)
    ).where(models.AccountBank.card_number == trans.card_number)

    result_account = await db.execute(query_account)
    account = result_account.scalar_one_or_none()

    if not account:
        raise HTTPException(status_code=404, detail="Card number not found")

    owner_first_name = account.owner.first_name
    owner_last_name = account.owner.last_name
    account_number = account.account_number
    card_number = account.card_number
    initial_balance = account.balance

    if initial_balance < trans.amount:
        raise HTTPException(status_code=400, detail="عدم موجودی")

    today = datetime.date.today()
    query_sum = select(func.sum(models.Transaction.amount)).where(
        (models.Transaction.account_id == account.id) &
        (cast(models.Transaction.created_at, Date) == today) &
        (models.Transaction.successful == True) &
        (models.Transaction.transaction_type == models.TransactionType.WITHDRAW)
    )
    result_sum = await db.execute(query_sum)
    total_today = result_sum.scalar() or Decimal(0.00)

    if (total_today + trans.amount) > 50000000:
        unsuccessful_transaction = models.Transaction(
            amount=trans.amount, successful=False, account=account,
            transaction_type=models.TransactionType.WITHDRAW
        )
        db.add(unsuccessful_transaction)
        await db.commit()
        await db.refresh(unsuccessful_transaction)
        raise HTTPException(
            status_code=400,
            detail="Daily transaction limit exceeded. Transaction failed but was recorded."
        )

    account.balance -= trans.amount
    successful_transaction = models.Transaction(
        amount=trans.amount, successful=True, account=account,
        transaction_type=models.TransactionType.WITHDRAW
    )
    db.add(successful_transaction)
    await db.commit()
    await db.refresh(account)
    await db.refresh(successful_transaction)

    return schemas.TransactionResult(
        first_name=owner_first_name, last_name=owner_last_name,
        account_number=account_number, card_number=card_number,
        balance=account.balance,
        created_at=successful_transaction.created_at,
        successful=True
    )

@router.post('/increase/', response_model=schemas.ShowBalance)
async def increase_account(user: schemas.IncreaseBalance, db: AsyncSession = Depends(get_db)
                           , current_user : models.User = Depends(get_current_user)):
    query = select(models.AccountBank).where(models.AccountBank.card_number == user.card_number)
    result = await db.execute(query)
    account = result.scalar_one_or_none()

    if not account:
        raise HTTPException(status_code=404, detail="account number not found")

    account.balance += user.balance
    final_balance = account.balance

    new_transaction = models.Transaction(
        amount=user.balance,
        successful=True,
        account=account,
        transaction_type=models.TransactionType.DEPOSIT
    )

    db.add(new_transaction)
    await db.commit()

    return schemas.ShowBalance(
        card_number=user.card_number,
        new_balance=final_balance
    )



@router.post('/details/',response_model=List[schemas.ShowDetailTransactions])
async def show_detail_transactions(user:schemas.ShowDetail ,db: AsyncSession = Depends(get_db), current_user : models.User = Depends(get_current_user)):
    stmt = (
        select(models.Transaction)
        .join(models.AccountBank, models.Transaction.account_id == models.AccountBank.id)
        .join(models.User, models.AccountBank.owner_slug == models.User.slug)
        .where(models.User.phone == user.phone)
        .options(selectinload(models.Transaction.account).selectinload(models.AccountBank.owner))
        .order_by(models.Transaction.created_at.desc())
        .limit(10)
    )
    result = await db.execute(stmt)
    transactions = result.scalars().all()

    response_list = []
    for transaction in transactions:
        schema_transaction = schemas.ShowDetailTransactions(
            first_name=transaction.account.owner.first_name,
            last_name = transaction.account.owner.last_name ,
            card_number = transaction.account.card_number,
            account_number = transaction.account.account_number,
            created_at= transaction.account.created_at ,
            successful = transaction.successful,
            balance = transaction.account.balance ,
            amount = transaction.amount
        )
        response_list.append(schema_transaction)
    return response_list


@router.post('/exchange/')
async def exchange_transaction(card: schemas.Exchange, db: AsyncSession = Depends(get_db), current_user : models.User = Depends(get_current_user)):
    card_sender_query = select(models.AccountBank).where(models.AccountBank.card_number == card.card_sender)
    card_receiver_query = select(models.AccountBank).where(models.AccountBank.card_number == card.card_receiver)

    result_sender = await db.execute(card_sender_query)
    result_receiver = await db.execute(card_receiver_query)

    account_sender = result_sender.scalar_one_or_none()
    account_receiver = result_receiver.scalar_one_or_none()

    if not account_sender:
        raise HTTPException(status_code=404, detail="شماره کارت فرستنده یافت نشد")
    if not account_receiver:
        raise HTTPException(status_code=404, detail="شماره کارت دریافت کننده یافت نشد")

    if account_sender.balance < card.amount:
        raise HTTPException(status_code=403, detail="عدم موجودی")
    if card.amount<1000 :
        raise HTTPException(status_code=403, detail="حداقل مبلغ تراکنش 1000 تومان میباشد")
    if card.amount > 50000000  :
        raise HTTPException(status_code=403, detail="مبلغ درخواستی بیش از حد توان است. ")
    try:
        account_sender.balance -= (card.amount+ 500)
        account_receiver.balance += card.amount

        transaction_sender = models.Transaction(
            account=account_sender,
            amount=card.amount,
            successful=True,
            transaction_type=models.TransactionType.WITHDRAW
        )
        transaction_receiver = models.Transaction(
            account=account_receiver,
            amount=card.amount,
            successful=True,
            transaction_type=models.TransactionType.DEPOSIT
        )

        db.add(transaction_sender)
        db.add(transaction_receiver)

        await db.commit()
        await db.refresh(account_sender)
        await db.refresh(account_receiver)

        return {"message": "Transaction successful"}

    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Transaction failed: " + str(e))


@router.get('/reports_hour/')
async def transactions_hour(
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    one_hour_ago = datetime.datetime.now() - datetime.timedelta(hours=1)

    query = (
        select(
            func.date_trunc('hour', models.Transaction.created_at).label("hour"),
            func.count(models.Transaction.id).label("successful_transactions")
        )
        .join(models.AccountBank, models.Transaction.account_id == models.AccountBank.id)
        .where(
            and_(
                models.Transaction.successful == True,
                models.AccountBank.owner_slug == current_user.slug,
                models.Transaction.created_at >= one_hour_ago
            )
        )
        .group_by('hour')
        .order_by("hour")
    )

    result = await db.execute(query)
    data = result.all()

    return {
        "report_type": "Successful transactions per hour",
        "user_slug": current_user.slug,
        "data": [
            {"hour": row.hour.isoformat(), "successful_transactions": row.successful_transactions}
            for row in data
        ]
    }

#تراکنش های یک ماه اخیر کاربر لاگین کرده
@router.get("/reports_month/", response_model=List[schemas.TransactionUser])
async def transaction_user_month(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = select(
        models.User.first_name,
        models.User.last_name,
        func.date_trunc('month', models.Transaction.created_at).label("month"),
        func.sum(models.Transaction.amount).label("total_amount")
    ).select_from(models.User).join(
        models.AccountBank, models.User.slug == models.AccountBank.owner_slug
    ).join(
        models.Transaction, models.AccountBank.id == models.Transaction.account_id
    ).where(
        models.User.slug == current_user.slug
    ).group_by(
        models.User.first_name,
        models.User.last_name,
        "month"
    ).order_by(
        "month"
    )

    result = await db.execute(query)
    return result.all()


@router.post("/reports_card/", response_model=List[schemas.TransactionCard])
async def transaction_card(
        card_input: schemas.TransactionCardInput,
        db: AsyncSession = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    card_query = select(models.AccountBank).where(
        and_(
            models.AccountBank.card_number == card_input.card_number,
            models.AccountBank.owner_slug == current_user.slug
        )
    )
    card_result = await db.execute(card_query)
    card = card_result.scalar_one_or_none()

    if not card:
        raise HTTPException(
            status_code=404,
            detail="همچین شماره کارتی وجود نداره ."
        )

    month_ago = datetime.datetime.now() - datetime.timedelta(days=30)

    query = (
        select(
            models.AccountBank.card_number,
            func.date_trunc('month', models.Transaction.created_at).label("month"),
            func.sum(models.Transaction.amount).label("total_amount")
        )
        .join(models.AccountBank, models.Transaction.account_id == models.AccountBank.id)
        .where(
            and_(
                models.Transaction.account_id == card.id,
                models.Transaction.created_at >= month_ago
            )
        )
        .group_by(
            models.AccountBank.card_number,
            'month'
        )
        .order_by("month")
    )

    result = await db.execute(query)
    data = result.all()

    if not data:
        return []

    return [
        {
            "card_number": row.card_number,
            "month": row.month.isoformat(),
            "total_amount": row.total_amount
        }
        for row in data
    ]