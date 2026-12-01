from pydantic import BaseModel, Field


class User(BaseModel):
    user_id: str
    display_name: str
    league_id: str
    team_name: str


class Player(BaseModel):
    first_name: str
    last_name: str
    position: str
    injury_status: str | None = None
    team: str | None = None


class Starter(BaseModel):
    slot: str
    player_id: str
    player: Player | None = None


class Roster(BaseModel):
    user_id: str | None
    co_owners: list[str] | None = None
    keepers: list[str] | None = None
    league_id: str
    record: str | None = None
    streak: str | None = None
    points_for: float
    points_against: float
    wins: int
    losses: int
    ties: int
    roster_id: int
    players: dict[str, Player]
    reserve: dict[str, Player] = Field(default_factory=dict)
    starters: list[Starter] = Field(default_factory=list)


class Member(BaseModel):
    user: User | None = None
    roster: Roster
