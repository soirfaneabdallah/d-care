"""Tests unitaires de la dépendance de session SQLAlchemy."""

from unittest.mock import MagicMock

import pytest

from app.core import dependencies


def test_get_db_closes_session_after_normal_completion(monkeypatch):
    session = MagicMock()
    session_factory = MagicMock(return_value=session)
    monkeypatch.setattr(dependencies, "SessionLocal", session_factory)

    generator = dependencies.get_db()

    assert next(generator) is session
    session_factory.assert_called_once_with()
    session.close.assert_not_called()

    with pytest.raises(StopIteration):
        next(generator)

    session.close.assert_called_once_with()


def test_get_db_closes_session_when_consumer_raises(monkeypatch):
    session = MagicMock()
    session_factory = MagicMock(return_value=session)
    monkeypatch.setattr(dependencies, "SessionLocal", session_factory)

    generator = dependencies.get_db()

    assert next(generator) is session

    with pytest.raises(RuntimeError, match="database operation failed"):
        generator.throw(RuntimeError("database operation failed"))

    session_factory.assert_called_once_with()
    session.close.assert_called_once_with()
