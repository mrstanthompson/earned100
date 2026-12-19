from sqlalchemy import Column, Integer, String
from app.models.user import Base


class WinPost(Base):
    """A member's post on the wins wall. Shown only once approved."""
    __tablename__ = "win_posts"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, index=True)
    post_type = Column(String(30), nullable=False)
    title = Column(String(120), nullable=False)
    body = Column(String(1000), nullable=False)
    display_name = Column(String(40), nullable=False)
    level = Column(String(40), default="")
    status = Column(String(12), default="pending", index=True)
    created_at = Column(Integer, nullable=False)
