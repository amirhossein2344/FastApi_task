import random
from fastapi import Depends,HTTPException,APIRouter

from auth import get_current_user
from schemas import account_bank_schema as schemas
import models as models
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from dependencies import get_db
from typing import List
router= APIRouter()

@router.post("/register/",response_model=schemas.AccountShow)
async def register_account(
        user: schemas.userInfo,
        db :AsyncSession = Depends(get_db)
, current_user : models.User = Depends(get_current_user)):
    nationalQuery =select(models.User).where(models.User.national_code == user.national_code,models.User.phone == user.phone)
    result  = await  db.execute(nationalQuery)
    find_user = result.scalar_one_or_none()
    random_length =random.randint(8,14)
    if not find_user:
        raise HTTPException(status_code=404, detail="User not found")

    account=models.AccountBank(
            account_number = str(random.randint(10**(random_length - 1), 10**random_length - 1)),
            card_number = str(random.randint(10**15, 10**16 - 1)),
            balance = 0.00,
            is_active = True,
            owner = find_user
        )
    db.add(account)
    await db.commit()
    await db.refresh(account)
    return account





@router.get('/allCard/{national_code}',response_model=List[schemas.AccountShow])
async def showAllCards(national_code:str,db:AsyncSession = Depends(get_db), current_user : models.User = Depends(get_current_user)):
    query =await db.execute( select(models.AccountBank).where(models.AccountBank.owner_slug == national_code))
    result = query.scalars().all()
    if not result :
        raise HTTPException(status_code=404, detail="User not found")
    return result
