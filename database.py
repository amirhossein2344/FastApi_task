from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base

# ۱. تغییر در رشته اتصال برای استفاده از درایور asyncpg
SQLALCHEMY_DATABASE_URL = "postgresql+asyncpg://postgres:13801211@localhost:5432/practice"

# ۲. استفاده از create_async_engine به جای create_engine
engine = create_async_engine(SQLALCHEMY_DATABASE_URL)

# ۳. استفاده از async_sessionmaker برای ساخت Session های غیرهمزمان
SessionLocal = async_sessionmaker(autocommit=False, autoflush=False, bind=engine, class_=AsyncSession)

# ۴. این بخش هیچ تغییری نمی‌کند
Base = declarative_base()