from sqlalchemy import Column, Integer, String
from app.models.user import Base

class CommunityPost(Base):
    __tablename__ = "community_posts"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, nullable=False)

    post_type = Column(String(50), nullable=False)

    title = Column(String(255), nullable=False)

    content = Column(String(2000), nullable=False)

    likes = Column(Integer, default=0)

    comments = Column(Integer, default=0)

    effort_score = Column(Integer, default=0)

    featured = Column(Integer, default=0)

    pinned = Column(Integer, default=0)

    completed = Column(Integer, default=0)

    edited = Column(Integer, default=0)
