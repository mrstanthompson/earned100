from sqlalchemy import Column, Integer, String, UniqueConstraint
from app.models.user import Base


class WeeklyCheckin(Base):
    """A member's private weekly check-in. One per member per week."""
    __tablename__ = "weekly_checkins"
    __table_args__ = (UniqueConstraint("user_id", "week_start", name="one_checkin_per_week"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, index=True)
    week_start = Column(String(10), nullable=False)      # Monday, YYYY-MM-DD
    spending = Column(String(20), nullable=False)
    saved = Column(String(20), nullable=False)
    feeling = Column(String(20), nullable=False)
    step = Column(String(30), nullable=False)
    note = Column(String(280), default="")
    created_at = Column(Integer, nullable=False)
