from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# ===================================================================
# بخش ۱: وارد کردن (Import) مدل‌ها و تنظیمات دیتابیس
# ===================================================================

# ۱. آدرس دیتابیس را از فایل اصلی برنامه خود وارد کنید.
#    (مسیر 'database' باید از ریشه پروژه شما قابل دسترس باشد)
from database import SQLALCHEMY_DATABASE_URL

# ۲. پکیج مدل‌های خود را وارد کنید.
#    این خط حیاتی است، چون باعث اجرای models/__init__.py شده
#    و تمام مدل‌ها را به Base متصل می‌کند.
import models

# ===================================================================

# این شیء Config خود Alembic است که به مقادیر فایل .ini دسترسی دارد.
config = context.config

# ===================================================================
# بخش ۲: تنظیم رشته اتصال برای حالت همزمان (Sync)
# ===================================================================

# یک رشته اتصال همزمان برای Alembic با حذف '+asyncpg' می‌سازیم.
sync_db_url = SQLALCHEMY_DATABASE_URL.replace("+asyncpg", "")

# آدرس جدید را در تنظیمات Alembic قرار می‌دهیم تا در ادامه استفاده شود.
config.set_main_option("sqlalchemy.url", sync_db_url)

# ===================================================================

# این خط لاگ‌های پایتون را بر اساس فایل کانفیگ تنظیم می‌کند.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# مدل MetaData خود را برای پشتیبانی از 'autogenerate' اینجا اضافه کنید.
# چون در بالا models را import کردیم، models.Base.metadata حالا کامل است.
target_metadata = models.Base.metadata

# دیگر مقادیر از کانفیگ که توسط env.py نیاز است را می‌توان به دست آورد:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()