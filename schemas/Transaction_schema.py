import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field





class Transaction(BaseModel):
    amount: Decimal =Field(
        ge=1000 ,
        le=50000000,
        description="میزان هر تراکنش حداقل پنج هزار تومن و حداکثر پنجاه میلون تومن"

    )
    card_number : str



class TransactionResult(BaseModel):
    first_name: str
    last_name: str
    account_number: str
    card_number: str
    balance: Decimal
    created_at: datetime.datetime
    successful:bool
    class Config:
        from_attributes = True


class IncreaseBalance(BaseModel):

    card_number: str
    balance: Decimal =Field(
        ge=5000,
        le=50000000,
        description="میزان هر تراکنش حداقل پنج هزار تومن و حداکثر پنجاه میلون تومن"
    )




class ShowBalance(BaseModel):
    card_number: str
    new_balance: Decimal


class ShowDetailTransactions(BaseModel):
    amount:Decimal
    balance:Decimal
    first_name: str
    last_name: str
    card_number: str
    account_number: str
    created_at: datetime.datetime
    successful:bool
class ShowDetail( BaseModel):
    phone:str



class Exchange(BaseModel):
    card_sender: str
    card_receiver: str
    amount: Decimal
    successful: Optional[bool] = None




class TransactionUser(BaseModel):
    first_name: str
    last_name: str
    month: datetime.datetime
    total_amount: Decimal

    class Config:
        from_attributes = True


class TransactionCardInput(BaseModel):
    card_number: str

class TransactionCard(BaseModel):
    card_number: str
    month: datetime.datetime
    total_amount: Decimal

    class Config:
        from_attributes = True