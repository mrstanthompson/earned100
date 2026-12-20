from sqlalchemy import Column, Integer, String
from app.models.user import Base


class MemberBill(Base):
    """A member's private monthly bill: a name, an optional amount and the
    day of the month it's due. Never holds account numbers."""
    __tablename__ = "member_bills"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, index=True)
    name = Column(String(40), nullable=False)
    amount_cents = Column(Integer, nullable=False, default=0)   # 0 means "varies"
    due_day = Column(Integer, nullable=False)                   # 1 to 31
    autopay = Column(Integer, nullable=False, default=0)        # 1 when it pays itself
    paid_month = Column(String(7), default="")                  # YYYY-MM last marked paid
    created_at = Column(Integer, nullable=False)
