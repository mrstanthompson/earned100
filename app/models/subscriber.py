from sqlalchemy import Column, Integer, String
from app.models.user import Base


class Subscriber(Base):
    __tablename__ = "subscribers"

    id = Column(Integer, primary_key=True)

    email = Column(String(254), unique=True, nullable=False)

    signed_up_on = Column(String(50))

    unsubscribe_token = Column(String(64), unique=True, nullable=False)
