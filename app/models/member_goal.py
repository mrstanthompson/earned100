from sqlalchemy import Column, Integer, String
from app.models.user import Base


class MemberGoal(Base):
    """A member's private savings goal. Amounts are whole cents."""
    __tablename__ = "member_goals"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, index=True)
    kind = Column(String(20), nullable=False)
    name = Column(String(60), nullable=False)
    target_cents = Column(Integer, nullable=False)
    saved_cents = Column(Integer, nullable=False, default=0)
    target_date = Column(String(10), default="")       # YYYY-MM-DD or blank
    completed_on = Column(String(10), default="")      # set when the target is reached
    created_at = Column(Integer, nullable=False)


class GoalEntry(Base):
    """One amount a member logged toward a goal (negative takes money out)."""
    __tablename__ = "goal_entries"

    id = Column(Integer, primary_key=True)
    goal_id = Column(Integer, nullable=False, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    amount_cents = Column(Integer, nullable=False)
    logged_on = Column(String(10), nullable=False)
    created_at = Column(Integer, nullable=False)
