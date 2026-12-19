from sqlalchemy import Column, Integer, String, UniqueConstraint
from app.models.user import Base


class SavedScore(Base):
    """A score a member chose to save. Only the total, level and points for
    each area are kept, never the answers. One per member per day."""
    __tablename__ = "saved_scores"
    __table_args__ = (UniqueConstraint("user_id", "saved_on", name="one_score_per_day"),)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, index=True)
    saved_on = Column(String(10), nullable=False)      # YYYY-MM-DD
    score = Column(Integer, nullable=False)
    level = Column(String(40), nullable=False)
    parts = Column(String(400), default="{}")          # points for each area, as JSON
    created_at = Column(Integer, nullable=False)
