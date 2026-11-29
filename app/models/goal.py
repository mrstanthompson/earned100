from sqlalchemy import Column, Integer, String
from app.models.user import Base

class Goal(Base):
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer)

    title = Column(String(200))

    target_amount = Column(Integer)

    current_amount = Column(Integer, default=0)

    status = Column(String(50), default="active")
