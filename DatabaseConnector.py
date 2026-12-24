import sqlalchemy as sqla
from sqlalchemy.dialects import mysql
import GameState


metadata = sqla.MetaData()

games = sqla.Table(
    "games",
    metadata,
    sqla.Column(
        "id",
        mysql.BIGINT(unsigned=True),
        primary_key=True,
        autoincrement=True,
    ),
    sqla.Column("winners", sqla.Enum("Mafia", "Innocent"), nullable=True),
)

player_ganmes = sqla.Table(
    "game_players",
    metadata,
    sqla.Column(
        "game_id",
        mysql.BIGINT(unsigned=True),
        sqla.ForeignKey("games.id", ondelete="RESTRICT"),
        nullable=False,
        primary_key=True
    ),
    sqla.Column(
        "user_id",
        mysql.BIGINT(unsigned=True),
        sqla.ForeignKey("players.id", ondelete="CASCADE"),
        nullable=False,
        primary_key=True
    ),
    sqla.Column("role", sqla.Enum("Mafia", "Innocent"), nullable=False),
)


class DatabaseConnector:
    def __init__(self, db_url):
        self.engine = sqla.create_engine(db_url)
        self.connection = self.engine.connect()

    def execute_query(self, query):
        if isinstance(query, str):
            query = sqla.text(query)
        result = self.connection.execute(query)
        return result.fetchall()

    def add_game(self, winners=None):
        """Insert a game and return its generated ID.

        ``winners`` may be ``"Mafia"``, ``"Innocent"``, or ``None`` when
        the game has not yet been decided.
        """
        with self.engine.begin() as connection:
            result = connection.execute(sqla.insert(games).values(winners=winners))
            return result.inserted_primary_key[0]

    def add_player_game(self, player_id, game_id, role):
        """Insert a player-game association."""
        with self.engine.begin() as connection:
            connection.execute(
                sqla.insert(player_ganmes).values(
                    game_id=game_id, user_id=player_id, role=role
                )
            )
            
    def get_player(self, player_id):
        """Retrieve a player by ID."""
        query = sqla.select([player_ganmes]).where(player_ganmes.c.user_id == player_id)
        result = self.connection.execute(query)
        return result.fetchone()
    
    def saveGameResults(self, game_state: GameState):
        winners = game_state.getWinningRole()
                
        players = game_state.getWsPlayers()
        game_id = self.add_game(winners=winners)
        
        for player in players:
            self.add_player_game(player.getId(), game_id, player.getRole())

    def close_connection(self):
        self.connection.close()

