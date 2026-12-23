from sqlalchemy import Column, Integer, String, UniqueConstraint
from app.models.user import Base


class DailyCount(Base):
    """A plain count of something that happened on a day, like assessments
    finished. Holds no answers and nothing about who did it."""
    __tablename__ = "daily_counts"
    __table_args__ = (UniqueConstraint("day", "name", name="one_count_per_day"),)

    id = Column(Integer, primary_key=True)
    day = Column(String(10), nullable=False, index=True)   # YYYY-MM-DD, Pacific time
    name = Column(String(40), nullable=False)
    count = Column(Integer, nullable=False, default=0)
