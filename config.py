from fastapi import FastAPI
from routers import users_router,account_bank_router,Transaction_router


app = FastAPI()
app.include_router(users_router.router,tags=['users'])
app.include_router(account_bank_router.router,tags=['account'])
app.include_router(Transaction_router.router,tags=['transaction'])