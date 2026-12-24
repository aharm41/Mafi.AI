import sqlite3

import pytest
from sqlalchemy.exc import IntegrityError

from DatabaseConnector import DatabaseConnector


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "games.db"
    with sqlite3.connect(path) as connection:
        connection.execute(
            "CREATE TABLE games ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "winners TEXT CHECK (winners IN ('Mafia', 'Innocent'))"
            ")"
        )
        connection.execute(
            "CREATE TABLE game_players ("
            "game_id INTEGER NOT NULL, user_id INTEGER NOT NULL, "
            "role TEXT NOT NULL, PRIMARY KEY (game_id, user_id)"
            ")"
        )
    connector = DatabaseConnector(f"sqlite:///{path}")
    yield connector, path
    connector.close_connection()


def test_add_game_commits_and_returns_id(database):
    connector, path = database

    first_id = connector.add_game("Mafia")
    second_id = connector.add_game()

    with sqlite3.connect(path) as connection:
        games = connection.execute(
            "SELECT id, winners FROM games ORDER BY id"
        ).fetchall()
    assert games == [(first_id, "Mafia"), (second_id, None)]
    assert first_id != second_id


def test_add_game_rolls_back_failed_insert(database):
    connector, _ = database

    with pytest.raises(IntegrityError):
        connector.add_game("invalid winner")

    game_id = connector.add_game("Innocent")
    assert connector.execute_query("SELECT id, winners FROM games") == [
        (game_id, "Innocent")
    ]


def test_add_player_game_saves_association(database):
    connector, path = database

    connector.add_player_game(player_id=7, game_id=3, role="Mafia")

    with sqlite3.connect(path) as connection:
        players = connection.execute(
            "SELECT game_id, user_id, role FROM game_players"
        ).fetchall()
    assert players == [(3, 7, "Mafia")]
