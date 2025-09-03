from fastapi import Depends,HTTPException,APIRouter
from sqlalchemy.orm import Session
from starlette import status

from schemas import users_schema as schemas
from models import users_models as models
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from dependencies import get_db
from fastapi import FastAPI, Depends
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta
from auth import create_access_token, get_current_user
import schemas
import auth


app = FastAPI()
router=APIRouter()

@router.post("/token", response_model=schemas.Token)
async def login_for_access_token(
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: AsyncSession = Depends(get_db)
):

    user_query = select(models.User).where(models.User.phone == form_data.username)
    result = await db.execute(user_query)
    account = result.scalar_one_or_none()

    if not account or not auth.verify_password(form_data.password, account.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect phone number or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(days=30)
    access_token = create_access_token(
        data={"sub": account.phone}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}



@router.post('/users/',response_model=schemas.User)
async def create_user(user: schemas.UserCreate,db: AsyncSession = Depends(get_db)
):
    query = select(models.User).where(models.User.phone == user.phone)
    result = await db.execute(query)
    db_user = result.scalar_one_or_none()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = auth.get_password_hash(user.password)

    new_user = models.User(
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        password=hashed_password,
        phone=user.phone,
        national_code=user.national_code
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

@router.get('/users/{user_slug}', response_model=schemas.User)
async def read_user(user_slug: str, db: AsyncSession = Depends(get_db), current_user : models.User = Depends(get_current_user)):
    result = await db.execute(select(models.User).where(models.User.slug == user_slug))
    db_user = result.scalar_one_or_none()
    if db_user:
        return db_user
    raise HTTPException(status_code=404, detail="User not found")


