"""Relational state. All timestamps are Unix seconds, all prices whole INR."""

import os
import secrets
import time
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Column,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")
URL = os.environ["DATABASE_URL"]
PROD = os.getenv("ENVIRONMENT") == "production"
ORIGIN = os.getenv("FRONTEND_URL", "http://localhost:5173")
TTL = int(os.getenv("CONFIRMATION_TTL_SECONDS", "300"))
STEP = int(os.getenv("ORDER_SIMULATOR_INTERVAL_SECONDS", "45"))
if (
    STEP < 1
    or TTL < 1
    or (PROD and (not ORIGIN.startswith("https://") or not URL.startswith("postgresql+psycopg://")))
):
    raise RuntimeError("Check production origin, PostgreSQL URL and intervals")
engine = create_engine(URL, pool_pre_ping=True, hide_parameters=True)
transaction = sessionmaker(engine, expire_on_commit=False).begin


def now():
    return int(time.time())


def key():
    return secrets.token_urlsafe(32)


def pk():
    return Column(String, primary_key=True, default=key)


def fk(target, **kw):
    return Column(String, ForeignKey(target + ".id"), nullable=False, index=True, **kw)


def stamp():
    return Column(Integer, default=now, nullable=False)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id = pk()
    email = Column(String, unique=True)
    name = Column(String, nullable=False)
    password = Column(String)
    role = Column(String, default="customer")
    created = stamp()
    forget_before = Column(Integer, default=0)


class Profile(Base):
    __tablename__ = "profiles"
    id = fk("users", primary_key=True)
    city = Column(String, nullable=False)
    address = Column(String)
    diet = Column(String, nullable=False)
    allergens = Column(JSON, nullable=False)
    budget = Column(Integer)
    spice = Column(Integer)
    lat = Column(Float)
    lng = Column(Float)


class Session(Base):
    __tablename__ = "sessions"
    id = pk()
    owner = fk("users")
    expires = Column(Integer, index=True)
    kind = Column(String)
    state = Column(JSON, default=dict)


class Conversation(Base):
    __tablename__ = "conversations"
    id = pk()
    owner = fk("users")
    title = Column(String(90), nullable=False)
    updated = stamp()
    version = Column(Integer, nullable=False, default=0)
    context = Column(JSON, nullable=False, default=dict)


class ChatTurn(Base):
    __tablename__ = "chat_turns"
    conversation = Column(
        String, ForeignKey("conversations.id", ondelete="CASCADE"), primary_key=True
    )
    position = Column(Integer, primary_key=True)
    created = stamp()
    message = Column(String, nullable=False)
    reply = Column(String, nullable=False)
    notes = Column(JSON, nullable=False)


class Restaurant(Base):
    __tablename__ = "restaurants"
    id = pk()
    name = Column(String)
    description = Column(String)
    cuisine = Column(String, index=True)
    city = Column(String, index=True)
    lat = Column(Float)
    lng = Column(Float)
    rating = Column(Float)
    open_hours = Column(String)
    is_open = Column(Boolean)
    price_band = Column(Integer)


class Dish(Base):
    __tablename__ = "dishes"
    id = pk()
    restaurant_id = fk("restaurants")
    name = Column(String, index=True)
    price = Column(Integer, nullable=False)
    veg_type = Column(String)
    jain_friendly = Column(Boolean)
    spice_level = Column(Integer)
    prep_minutes = Column(Integer)
    allergens = Column(JSON)
    rating = Column(Float)
    available = Column(Boolean, default=True)
    __table_args__ = (CheckConstraint("price > 0"),)


class Cart(Base):
    __tablename__ = "carts"
    id = pk()
    owner = fk("users")
    shared = Column(Boolean, default=False)
    locked = Column(Boolean, nullable=False, default=False, server_default="false")
    version = Column(Integer, default=0)
    created = stamp()
    updated = stamp()
    budget = Column(Integer)
    invite = Column(String, unique=True)
    expires = Column(Integer)
    rules = Column(JSON, default=dict)
    __table_args__ = (UniqueConstraint("owner", "shared"),)


class Member(Base):
    __tablename__ = "members"
    cart = fk("carts", primary_key=True)
    owner = fk("users", primary_key=True)


class Line(Base):
    __tablename__ = "lines"
    cart = fk("carts", primary_key=True)
    owner = fk("users", primary_key=True)
    dish = fk("dishes", primary_key=True)
    quantity = Column(Integer, nullable=False)
    __table_args__ = (CheckConstraint("quantity between 1 and 20"),)


class Confirmation(Base):
    __tablename__ = "confirmations"
    id = pk()
    owner = fk("users")
    cart = fk("carts")
    version = Column(Integer)
    snapshot = Column(JSON)
    expires = Column(Integer)
    used = Column(Integer)
    challenge = Column(String)


class Purchase(Base):
    __tablename__ = "purchases"
    id = pk()
    owner = fk("users")
    restaurant_id = fk("restaurants")
    confirmation = fk("confirmations", unique=True)
    address = Column(String)
    total = Column(Integer)
    eta = Column(Integer)
    status = Column(String, index=True)
    created = stamp()
    updated = stamp()


class Item(Base):
    __tablename__ = "items"
    id = pk()
    order_id = fk("purchases")
    dish = fk("dishes")
    snapshot = Column(JSON)


class Transition(Base):
    __tablename__ = "transitions"
    order_id = fk("purchases", primary_key=True)
    status = Column(String, primary_key=True)
    created = stamp()


class Favorite(Base):
    __tablename__ = "favorites"
    owner = fk("users", primary_key=True)
    target = Column(String, primary_key=True)


class Schedule(Base):
    __tablename__ = "schedules"
    id = pk()
    owner = fk("users")
    due = Column(Integer, index=True)
    version = Column(Integer)
    result = Column(JSON)


class Event(Base):
    __tablename__ = "events"
    id = pk()
    owner = fk("users")
    created = stamp()
    action = Column(String)
    source = Column(String)
    code = Column(String)
    metrics = Column(JSON)
