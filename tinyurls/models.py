"""ORM model for the URL table that maps a short key to the long url."""

import base64
import binascii

from sqlalchemy import Integer, String, create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class URL(Base):
    __tablename__ = "urls"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    url: Mapped[str] = mapped_column(String(4000), index=True)

    def key(self) -> str:
        return encode_key(self.id)


def encode_key(id: int) -> str:
    """Short key for a record id. Same format as the 0.0.x releases, so old
    links keep working."""
    return base64.b64encode(str(id).encode()).decode()


def decode_key(key: str) -> int | None:
    """Record id for a short key, or None if the key isn't valid."""
    try:
        return int(base64.b64decode(key, validate=True))
    except (binascii.Error, ValueError):
        return None


def get_engine(database: str) -> Engine:
    """Creates the engine and the tables if they don't exist yet."""
    engine = create_engine(database)
    Base.metadata.create_all(engine)
    return engine
