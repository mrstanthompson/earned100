from sqlalchemy import Column, Integer, String, UniqueConstraint
from app.models.user import Base


class WinCheer(Base):
    """One member cheering one win. A member can cheer a post once."""
    __tablename__ = "win_cheers"
    __table_args__ = (UniqueConstraint("post_id", "user_id", name="one_cheer_per_member"),)

    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, nullable=False, index=True)
    user_id = Column(Integer, nullable=False)


class WinReply(Base):
    """A member's reply to a win. Shown only once the owner approves it."""
    __tablename__ = "win_replies"

    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, nullable=False, index=True)
    user_id = Column(Integer, nullable=False, index=True)
    display_name = Column(String(40), nullable=False)
    body = Column(String(500), nullable=False)
    status = Column(String(12), default="pending", index=True)
    created_at = Column(Integer, nullable=False)
