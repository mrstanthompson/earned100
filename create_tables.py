from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base

engine = create_engine(
    "postgresql+psycopg2://earned100:Earned100Dev123@localhost/earned100"
)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)


class Goal(Base):
    __tablename__ = "goals"

    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    target = Column(Integer, nullable=False)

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

Base.metadata.create_all(engine)

print("Tables created!")
