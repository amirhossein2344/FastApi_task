# seeder.py
import asyncio
import random
from faker import Faker
from decimal import Decimal
from database import SessionLocal, Base, engine
import models
import auth  # <--- اضافه شدن این ایمپورت
from passlib.context import CryptContext


fake = Faker('fa_IR')
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def seed_data():

    print("شروع فرآیند تولید داده‌های تستی...")

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all) # <-- برای شروع تمیز، جداول قبلی را پاک می‌کند
        await conn.run_sync(Base.metadata.create_all)

    # یک session برای کار با دیتابیس باز می‌کنیم
    async with SessionLocal() as db:

        # --- ۱. ساخت کاربران (Users) ---
        print("در حال ساخت کاربران...")
        users = []
        for _ in range(100):  # مثلا ۲۰ کاربر تستی

            def generate_iranian_national_code():
                return "".join([str(random.randint(0, 9)) for _ in range(10)])

            # ✅ یک تابع کمکی برای ساخت شماره موبایل ۱۱ رقمی ایرانی
            def generate_iranian_phone_number():
                return f"09{random.randint(100_000_000, 999_999_999)}"


            # ایجاد یک پسورد واقعی و سپس هش کردن آن
            fake_password = fake.password()
            hashed_password = auth.get_password_hash(fake_password) # <-- استفاده از تابع هش

            user = models.User(
                email=fake.unique.email(),
                first_name=fake.first_name(),
                last_name=fake.last_name(),
                phone=generate_iranian_phone_number(),
                password=hashed_password,  # <-- استفاده از پسورد هش‌شده
                national_code=generate_iranian_national_code(),
            )
            users.append(user)

        db.add_all(users)
        await db.commit()
        await db.refresh(user)


        # --- ۲. ساخت حساب‌های بانکی (Accounts) ---
        print("در حال ساخت حساب‌های بانکی...")
        accounts = []
        for user in users:
            for _ in range(random.randint(1, 3)):
                account = models.AccountBank(
                    account_number=str(random.randint(10 ** 11, 10 ** 12 - 1)),
                    card_number=str(random.randint(10 ** 15, 10 ** 16 - 1)),
                    balance=Decimal(random.randint(50000, 10000000)),
                    is_active=True,
                    owner=user  # اتصال حساب به کاربر
                )
                accounts.append(account)

        db.add_all(accounts)
        await db.commit()

        # --- ۳. ساخت تراکنش‌های تستی (Transactions) ---
        print("در حال ساخت تراکنش‌های تستی...")
        transactions = []
        for i in range(100000):
            # یک حساب تصادفی از لیست حساب‌های موجود انتخاب می‌کنیم
            random_account = random.choice(accounts)

            # نوع تراکنش و مبلغ را به صورت تصادفی انتخاب می‌کنیم
            trans_type = random.choice(list(models.TransactionType))
            amount = Decimal(random.randint(1000, 5000000))

            transaction = models.Transaction(
                amount=amount,
                successful=fake.boolean(chance_of_getting_true=90),  # ۹۰٪ تراکنش‌ها موفق باشند
                transaction_type=trans_type,
                account=random_account  # اتصال تراکنش به حساب
            )
            transactions.append(transaction)

        db.add_all(transactions)
        await db.commit()
        print("تولید داده‌های تستی با موفقیت انجام شد.")

if __name__ == "__main__":
    asyncio.run(seed_data())