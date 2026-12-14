"""ORM model for the URL table that maps a short key to the long url."""

import base64
import binascii

from sqlalchemy import Integer, String, create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# Largest value of the id column on PostgreSQL, where INTEGER is 32-bit.
# Ids are assigned from 1, so no real record is above it.
MAX_ID = 2**31 - 1

MAX_URL_LENGTH = 4000


class Base(DeclarativeBase):
    pass


class URL(Base):
    __tablename__ = "urls"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    url: Mapped[str] = mapped_column(String(MAX_URL_LENGTH), index=True)

    def key(self) -> str:
        return encode_key(self.id)


def encode_key(id: int) -> str:
    """Short key for a record id. Same format as the 0.0.x releases, so old
    links keep working."""
    return base64.b64encode(str(id).encode()).decode()


def decode_key(key: str) -> int | None:
    """Record id for a short key, or None if the key isn't valid."""
    try:
        raw = base64.b64decode(key, validate=True)
    except (binascii.Error, ValueError):
        return None
    # int() also accepts "01", " 1" and "1_0", which would give one record
    # several keys, so only take the exact form encode_key makes.
    if not raw.isdigit() or raw.startswith(b"0"):
        return None
    id = int(raw)
    if id > MAX_ID:
        return None
    return id


def get_engine(database: str) -> Engine:
    """Creates the engine and the tables if they don't exist yet."""
    engine = create_engine(database)
    Base.metadata.create_all(engine)
    return engine
