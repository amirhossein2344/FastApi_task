import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, constr




class AccountShow(BaseModel):
    account_number: str
    card_number: str
    balance: Decimal


class userInfo(BaseModel):
    first_name: str
    last_name: str
    national_code: constr(pattern=r'^\d{10}$')
    phone: constr(pattern=r'^09\d{9}$')

class AccountCreate(userInfo):
    account_number: str
    card_number: str
    balance: Decimal
    created_at: datetime.datetime
    is_active: bool
    owner_id : int
    class Config:
        from_attributes = True


