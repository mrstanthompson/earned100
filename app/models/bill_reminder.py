from sqlalchemy import Column, Integer, String, UniqueConstraint
from app.models.user import Base


class BillReminderSetting(Base):
    """A Plus member's choice to get bill reminder emails."""
    __tablename__ = "bill_reminder_settings"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, unique=True, index=True)
    enabled = Column(Integer, nullable=False, default=1)
    days_before = Column(Integer, nullable=False, default=3)
    updated_at = Column(Integer, nullable=False)


class BillReminderSent(Base):
    """One reminder sent for one bill's due date, so it's never sent twice."""
    __tablename__ = "bill_reminders_sent"
    __table_args__ = (UniqueConstraint("bill_id", "due_date", name="uq_bill_reminder_once"),)

    id = Column(Integer, primary_key=True)
    bill_id = Column(Integer, nullable=False, index=True)
    due_date = Column(String(10), nullable=False)    # YYYY-MM-DD
    sent_at = Column(Integer, nullable=False)
