from sqlalchemy import Column, Integer, String
from app.models.user import Base

class HealthScoreHistory(Base):
    __tablename__ = "health_score_history"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, nullable=False)

    total_score = Column(Integer, nullable=False)

    level = Column(String(50))

    assessment_date = Column(String(50))
