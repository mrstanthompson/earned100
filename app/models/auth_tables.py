from sqlalchemy import Column, Integer, String
from app.models.user import Base


class LoginLink(Base):
    """A one-time email sign-in link. Only the hash is stored."""
    __tablename__ = "login_links"

    id = Column(Integer, primary_key=True)
    email = Column(String(254), nullable=False, index=True)
    token_hash = Column(String(64), unique=True, nullable=False)
    created_at = Column(Integer, nullable=False)
    expires_at = Column(Integer, nullable=False)
    used = Column(Integer, default=0)


class MemberSession(Base):
    """A signed-in browser. Only the hash of the cookie value is stored."""
    __tablename__ = "member_sessions"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, index=True)
    token_hash = Column(String(64), unique=True, nullable=False)
    created_at = Column(Integer, nullable=False)
    expires_at = Column(Integer, nullable=False)
