from sqlalchemy import Column, Integer, String, DateTime, func, event
from sqlalchemy.orm import relationship
from database import Base
import slugify

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    phone = Column(String, unique=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    password = Column(String, nullable=False)
    national_code = Column(String(10), unique=True, nullable=False)
    accounts = relationship("AccountBank", back_populates="owner")
    slug = Column(String, unique=True, nullable=False)
    def get_national_code(self):
        return self.national_code

@event.listens_for(User, "before_insert")
def create_slug(mapper, connection, target):
    target.slug = slugify.slugify(target.national_code)
