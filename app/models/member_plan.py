from sqlalchemy import Column, Integer, String
from app.models.user import Base


class MemberPlan(Base):
    """Whether a member has Earned100 Plus. Holds no payment details:
    a payment company keeps those."""
    __tablename__ = "member_plans"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, unique=True, index=True)
    plan = Column(String(20), nullable=False, default="plus")
    status = Column(String(20), nullable=False, default="active")   # active or cancelled
    source = Column(String(20), nullable=False, default="owner")    # owner (a gift) or payment
    started_at = Column(Integer, nullable=False)
    ends_at = Column(Integer, nullable=False, default=0)            # 0 means no end date
