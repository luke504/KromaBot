"""Test per utils/database.py"""
import sqlite3

import pytest

from utils.database import Database


@pytest.fixture
def db(tmp_path):
    """Database temporaneo per ogni test."""
    db_path = tmp_path / "test.db"
    return Database(db_path=str(db_path))


def test_init_creates_table(db, tmp_path):
    """_init_db crea la tabella user_preferences."""
    db_path = tmp_path / "test.db"
    with sqlite3.connect(db_path) as conn:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }
    assert 'user_preferences' in tables


def test_get_num_colors_default(db):
    """Utente non presente → default."""
    assert db.get_num_colors(999) == 6
    assert db.get_num_colors(999, default=8) == 8


def test_set_and_get_num_colors(db):
    db.set_num_colors(1, 5)
    assert db.get_num_colors(1) == 5


def test_set_num_colors_overwrites(db):
    db.set_num_colors(1, 5)
    db.set_num_colors(1, 8)
    assert db.get_num_colors(1) == 8


def test_get_last_colors_empty(db):
    assert db.get_last_colors(1) == []


def test_set_and_get_last_colors(db):
    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255)]
    db.set_last_colors(1, colors)
    assert db.get_last_colors(1) == colors


def test_set_last_colors_preserves_num_colors(db):
    """set_last_colors non deve azzerare num_colors."""
    db.set_num_colors(1, 7)
    db.set_last_colors(1, [(1, 2, 3)])
    assert db.get_num_colors(1) == 7
    assert db.get_last_colors(1) == [(1, 2, 3)]


def test_get_lang_default(db):
    assert db.get_lang(999) == 'it'
    assert db.get_lang(999, default='en') == 'en'


def test_set_and_get_lang(db):
    db.set_lang(1, 'en')
    assert db.get_lang(1) == 'en'


def test_set_lang_preserves_num_colors(db):
    db.set_num_colors(1, 5)
    db.set_lang(1, 'es')
    assert db.get_num_colors(1) == 5
    assert db.get_lang(1) == 'es'


def test_get_all_preferences_empty(db):
    assert db.get_all_preferences() == []


def test_get_all_preferences_returns_all(db):
    db.set_num_colors(1, 5)
    db.set_last_colors(1, [(10, 20, 30)])
    db.set_num_colors(2, 8)
    rows = db.get_all_preferences()
    by_user = {uid: (num, colors) for uid, num, colors in rows}
    assert by_user[1] == (5, [(10, 20, 30)])
    assert by_user[2] == (8, [])