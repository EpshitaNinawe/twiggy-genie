from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from sqlalchemy import select

from .catalog import Fault, require
from .commerce import digest
from .db import Cart, Profile, Session, User, key, now, transaction

hasher = PasswordHasher()


def issue(db, uid, kind):
    token = key()
    db.add(
        Session(
            id=digest(token),
            owner=uid,
            expires=now() + (86400 if kind == "browser" else 3600),
            kind=kind,
        )
    )
    return token


def create(db, p, signup=None):
    u = User(name="Evaluator", role="eval")
    if signup:
        u.name = signup.name
        u.email = signup.email.lower()
        u.role = "customer"
        u.password = hasher.hash(signup.password)
    db.add(u)
    db.flush()
    db.add(Profile(id=u.id, **p.model_dump()))
    db.add(Cart(owner=u.id))
    db.flush()
    return issue(db, u.id, "browser" if signup else "bearer")


def login(db, data):
    u = db.scalar(select(User).filter_by(email=data.email.lower()))
    try:
        require(u and hasher.verify(u.password, data.password), "INVALID_LOGIN", 401)
    except VerificationError:
        raise Fault("INVALID_LOGIN", 401) from None
    return issue(db, u.id, "browser")


def identity(token, kind=None):
    with transaction() as db:
        s = db.get(Session, digest(token))
        require(s and s.expires > now() and (not kind or s.kind == kind), "INVALID_TOKEN", 401)
        return s
