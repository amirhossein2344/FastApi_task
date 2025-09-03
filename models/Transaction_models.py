from sqlalchemy import Column, Integer, Boolean, Numeric, DateTime, ForeignKey, func, String,Enum
from sqlalchemy.orm import relationship
from database import Base
import enum


class TransactionType(enum.Enum):
    DEPOSIT ="واریز"
    WITHDRAW = "برداشت "
class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    account_id = Column(Integer, ForeignKey("account_banks.id",ondelete='CASCADE'),nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    transaction_type = Column(Enum(TransactionType), nullable=False)
    successful = Column(Boolean, nullable=False)
    account = relationship("AccountBank", back_populates="transactions")

    def __str__(self):
        return  f"{self.account.owner_slug}-{self.created_at} "