
from sqlalchemy import (
    Column, Integer, String, DateTime, Date,
    ForeignKey, Enum, Numeric, Text,
    UniqueConstraint, func
)
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(
        Enum("admin", "user"),
        default="user"
    )
    created_at = Column(DateTime, server_default=func.now())


class Team(Base):
    __tablename__ = "teams"

    id = Column(Integer, primary_key=True, index=True)
    team_name = Column(String(100), unique=True, nullable=False)
    short_name = Column(String(10), unique=True, nullable=False)
    city = Column(String(100))
    captain = Column(String(100))
    logo = Column(String(255))

    players = relationship("Player", back_populates="team")


class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, index=True)
    player_name = Column(String(100), nullable=False)
    age = Column(Integer)
    player_role = Column(String(50))
    nationality = Column(String(50))
    team_id = Column(
        Integer,
        ForeignKey("teams.id", ondelete="SET NULL")
    )

    team = relationship("Team", back_populates="players")


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    match_number = Column(Integer)
    season = Column(Integer, nullable=False)
    team1_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    team2_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    match_date = Column(DateTime, nullable=False)
    venue = Column(String(150))
    status = Column(
        Enum("upcoming", "live", "completed"),
        default="upcoming"
    )
    winner_team_id = Column(Integer, ForeignKey("teams.id"))
    result_description = Column(String(255))

    scores = relationship("InningsScore", back_populates="match")


class InningsScore(Base):
    __tablename__ = "innings_scores"
    __table_args__ = (
        UniqueConstraint("match_id", "innings_number"),
    )

    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    innings_number = Column(Integer, nullable=False)
    batting_team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    total_runs = Column(Integer, default=0)
    wickets = Column(Integer, default=0)
    overs = Column(Numeric(4, 1), default=0)
    extras = Column(Integer, default=0)

    match = relationship("Match", back_populates="scores")
