from sqlalchemy.engine import Engine
from sqlalchemy.orm import sessionmaker

from app import database


def test_base_declaration():
    """
    Test that Base exists.
    """
    assert database.Base is not None


def test_get_engine_success():
    """
    Test that get_engine returns a SQLAlchemy engine.
    """
    engine = database.get_engine()

    assert isinstance(engine, Engine)


def test_get_sessionmaker():
    """
    Test that get_sessionmaker returns a SQLAlchemy sessionmaker.
    """
    engine = database.get_engine()
    SessionLocal = database.get_sessionmaker(engine)

    assert isinstance(SessionLocal, sessionmaker)