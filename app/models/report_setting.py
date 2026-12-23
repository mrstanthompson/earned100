from sqlalchemy import Column, Integer, String
from app.models.user import Base


class ReportEmailSetting(Base):
    """A Plus member's choice to get their monthly report by email."""
    __tablename__ = "report_email_settings"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, unique=True, index=True)
    enabled = Column(Integer, nullable=False, default=1)
    last_sent_month = Column(String(7), default="")    # YYYY-MM of the last report emailed
    updated_at = Column(Integer, nullable=False)
