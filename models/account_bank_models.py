from sqlalchemy import Column, Integer, String, Boolean, Numeric, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from database import Base


class AccountBank(Base):
    __tablename__ = "account_banks"
    id = Column(Integer, primary_key=True)
    owner_slug = Column(String , ForeignKey(
        "users.slug", ondelete='CASCADE'), nullable=False)
    account_number = Column(String(20), unique=True, nullable=False)
    card_number = Column(String(16), unique=True, nullable=False)
    balance = Column(Numeric(12, 2), default=0.00, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    is_active = Column(Boolean, default=True)
    owner = relationship("User",back_populates='accounts')
    transactions = relationship("Transaction", back_populates="account")

    def __str__(self):
        return  f"Account ({self.account_number}) - Owner: {self.owner.first_name} {self.owner.last_name}"