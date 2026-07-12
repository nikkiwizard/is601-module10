import logging

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from tests.conftest import create_fake_user, managed_db_session


logger = logging.getLogger(__name__)


def test_database_connection(db_session):
    """
    Verify that the database connection works.
    """
    result = db_session.execute(text("SELECT 1"))

    assert result.scalar() == 1


def test_managed_session():
    """
    Test the managed_db_session context manager.
    """
    with managed_db_session() as session:
        result = session.execute(text("SELECT 1"))
        assert result.scalar() == 1


def test_create_user_with_faker(db_session):
    """
    Create one user using Faker-generated data.
    """
    user_data = create_fake_user()
    user = User.register(db_session, user_data)

    db_session.commit()
    db_session.refresh(user)

    assert user.id is not None
    assert user.email == user_data["email"]
    assert user.username == user_data["username"]
    assert user.password_hash != user_data["password"]


def test_create_multiple_users(db_session):
    """
    Create multiple users and verify they were saved.
    """
    users = []

    for _ in range(3):
        user_data = create_fake_user()
        user = User.register(db_session, user_data)
        users.append(user)

    db_session.commit()

    assert len(users) == 3
    assert db_session.query(User).count() == 3


def test_query_methods(db_session, seed_users):
    """
    Test basic query methods.
    """
    user_count = db_session.query(User).count()

    assert user_count >= len(seed_users)

    first_user = seed_users[0]
    found_user = db_session.query(User).filter_by(email=first_user.email).first()

    assert found_user is not None
    assert found_user.email == first_user.email


def test_transaction_rollback(db_session):
    """
    Test that a failed transaction rolls back properly.
    """
    initial_count = db_session.query(User).count()

    try:
        user_data = create_fake_user()
        user = User.register(db_session, user_data)
        db_session.add(user)

        db_session.execute(text("SELECT * FROM nonexistent_table"))
        db_session.commit()
    except Exception:
        db_session.rollback()

    final_count = db_session.query(User).count()

    assert final_count == initial_count


def test_unique_email_constraint(db_session):
    """
    Create two users with the same email and expect an IntegrityError.
    """
    first_user_data = create_fake_user()
    first_user = User(
        username=first_user_data["username"],
        email=first_user_data["email"],
        password_hash=User.hash_password(first_user_data["password"]),
    )

    db_session.add(first_user)
    db_session.commit()

    second_user_data = create_fake_user()
    second_user = User(
        username=second_user_data["username"],
        email=first_user_data["email"],
        password_hash=User.hash_password(second_user_data["password"]),
    )

    db_session.add(second_user)

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()


def test_unique_username_constraint(db_session):
    """
    Create two users with the same username and expect an IntegrityError.
    """
    first_user_data = create_fake_user()
    first_user = User(
        username=first_user_data["username"],
        email=first_user_data["email"],
        password_hash=User.hash_password(first_user_data["password"]),
    )

    db_session.add(first_user)
    db_session.commit()

    second_user_data = create_fake_user()
    second_user = User(
        username=first_user_data["username"],
        email=second_user_data["email"],
        password_hash=User.hash_password(second_user_data["password"]),
    )

    db_session.add(second_user)

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()


def test_user_persistence_after_constraint(db_session):
    """
    Confirm original user remains after duplicate user fails.
    """
    initial_user_data = {
        "username": "firstuser",
        "email": "first@example.com",
        "password": "Password123",
    }

    initial_user = User.register(db_session, initial_user_data)
    db_session.commit()
    db_session.refresh(initial_user)

    saved_id = initial_user.id

    duplicate_user = User(
        username="seconduser",
        email="first@example.com",
        password_hash=User.hash_password("Password456"),
    )

    db_session.add(duplicate_user)

    with pytest.raises(IntegrityError):
        db_session.commit()

    db_session.rollback()

    found_user = db_session.query(User).filter_by(id=saved_id).first()

    assert found_user is not None
    assert found_user.email == "first@example.com"
    assert found_user.username == "firstuser"