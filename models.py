from sqlalchemy import Column, Integer, String, BigInteger, TEXT
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    telegram_id = Column(BigInteger, unique=True)
    phone = Column(String)
    first_name = Column(String)
    last_name = Column(String)
    who_else = Column(TEXT, default="")
    phone_else = Column(TEXT, default="")