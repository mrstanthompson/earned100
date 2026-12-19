from sqlalchemy import create_engine, Column, Integer, String

from app.database.database import DATABASE_URL
from sqlalchemy.orm import declarative_base

engine = create_engine(DATABASE_URL)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)

class Progress(Base):
    __tablename__ = "progress"

    id = Column(Integer, primary_key=True)
    goal_id = Column(Integer, nullable=False)
    amount = Column(Integer, nullable=False)

class Points(Base):
    __tablename__ = "points"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    points = Column(Integer, nullable=False)

class CommunityPost(Base):
    __tablename__ = "community_posts"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, nullable=False)

    post_type = Column(String(50), nullable=False)

    title = Column(String(255), nullable=False)

    content = Column(String(2000), nullable=False)

    likes = Column(Integer, default=0)

    comments = Column(Integer, default=0)

    featured = Column(Integer, default=0)

    pinned = Column(Integer, default=0)

    completed = Column(Integer, default=0)

    edited = Column(Integer, default=0)

class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True)

    post_id = Column(Integer, nullable=False)

    user_id = Column(Integer, nullable=False)

    content = Column(String(1000), nullable=False)

class AssessmentQuestion(Base):
    __tablename__ = "assessment_questions"

    id = Column(Integer, primary_key=True)

    category = Column(String(100), nullable=False)

    question = Column(String(500), nullable=False)

    max_points = Column(Integer, nullable=False)

class AssessmentAnswer(Base):
    __tablename__ = "assessment_answers"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, nullable=False)

    question_id = Column(Integer, nullable=False)

    answer = Column(String(500))

    points_awarded = Column(Integer, default=0)

class HealthScore(Base):
    __tablename__ = "health_scores"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, nullable=False)

    safety_score = Column(Integer, default=0)

    cashflow_score = Column(Integer, default=0)

    debt_score = Column(Integer, default=0)

    habits_score = Column(Integer, default=0)

    credit_score = Column(Integer, default=0)

    wealth_score = Column(Integer, default=0)

    total_score = Column(Integer, default=0)

class HealthScoreHistory(Base):
    __tablename__ = "health_score_history"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, nullable=False)

    total_score = Column(Integer, nullable=False)

    level = Column(String(50))

    assessment_date = Column(String(50))

class Goal(Base):
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer)

    title = Column(String(200))

    target_amount = Column(Integer)

    current_amount = Column(Integer, default=0)

    status = Column(String(50), default="active")


class Subscriber(Base):
    __tablename__ = "subscribers"

    id = Column(Integer, primary_key=True)

    email = Column(String(254), unique=True, nullable=False)

    signed_up_on = Column(String(50))

    unsubscribe_token = Column(String(64), unique=True, nullable=False)


Base.metadata.create_all(engine)

print("Tables created!")
