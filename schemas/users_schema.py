from pydantic import BaseModel
from typing import Optional


#یک سری اطلاعات که به صورت مشترک وجود دارد را اینجا تعریف میکنیم و سپس مواردی که خاص هستن و میخوایم نمایش بدهیم یا بگیریم را در کلاس های دیگه ترعیف میکنیم
class UserBase(BaseModel):
    email: str
    first_name: str
    last_name: str
    phone: str



#به همراه تمامی مواردی که در کلاس UserBase  وجود داره پسوورد را هم در اینجا میگیریم ولی حالت write_only در جنگو را دارد
class UserCreate(UserBase):
    password: str
    national_code:str
#حالت read_only در جنگو را دارد
class User(UserBase):
    id:Optional[int]
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str
