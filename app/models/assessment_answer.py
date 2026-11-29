from sqlalchemy import Column, Integer, String
from app.models.user import Base

class AssessmentAnswer(Base):
    __tablename__ = "assessment_answers"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, nullable=False)

    question_id = Column(Integer, nullable=False)

    answer = Column(String(500))

    points_awarded = Column(Integer, default=0)
