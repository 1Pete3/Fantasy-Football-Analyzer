import logging
from collections.abc import Set as AbstractSet
from typing import Any

from fantasy_football_analyzer.models import Member, Player, Roster, Starter, User
from fantasy_football_analyzer.sleeper import (
    get_all_players,
    get_league,
    get_rosters,
    get_users_in_league,
)

logger = logging.getLogger(__name__)
FANTASY_POSITIONS = frozenset({"QB", "RB", "WR", "TE", "DEF", "K"})


def format_player(first_name, last_name, position, injury_status, team) -> Player:
    return Player(
        first_name=first_name,
        last_name=last_name,
        position=position,
        injury_status=injury_status,
        team=team,
    )


def get_single_player_info(player_id, all_players):
    if player_id != "0":
        player_info = all_players.get(player_id) or {}
        if not player_info:
            logger.warning("Unknown player id %s", player_id)
            return None
        return format_player(
            player_info.get("first_name") or "",
            player_info.get("last_name") or "",
            player_info.get("position") or "",
            player_info.get("injury_status"),
            player_info.get("team"),
        )


def get_player_info(player_list, all_players) -> dict[str, Player]:
    formatted_player_dict = {}
    for player_id in player_list or []:
        if (player := get_single_player_info(player_id, all_players)) is not None:
            formatted_player_dict[player_id] = player
    return formatted_player_dict


def build_starters(starters, all_players):
    list_starters = []
    for player_id, position in starters:
        player = get_single_player_info(player_id, all_players)
        list_starters.append(Starter(slot=position, player_id=player_id, player=player))
    return list_starters


def format_fantasy_points(int_points, decimal_points) -> Any:
    points = int_points + (decimal_points / 100)
    return points


def get_member_info(league_id: str) -> dict[int, Member]:
    all_players = get_all_players()
    users: list[dict[Any, Any]] = get_users_in_league(league_id)
    rosters: list[dict[Any, Any]] = get_rosters(league_id)
    league_info = get_league(league_id)

    users_by_id = {}
    for user in users:
        users_by_id[user["user_id"]] = User(
            user_id=user["user_id"],
            display_name=user["display_name"],
            league_id=user["league_id"],
            team_name=(user.get("metadata") or {}).get("team_name")
            or user["display_name"],
        )

    starting_slots = []
    for position in league_info["roster_positions"]:
        if position not in ["BN", "IR", "TAXI"]:
            starting_slots.append(position)

    members = {}
    for roster in rosters:
        starters: zip[tuple[Any, Any]] = zip(roster["starters"], starting_slots)

        member_roster = Roster(
            user_id=roster["owner_id"],
            co_owners=roster.get("co_owners", None),
            league_id=roster.get("league_id"),
            points_for=format_fantasy_points(
                (roster.get("settings") or {}).get("fpts", 0),
                (roster.get("settings") or {}).get("fpts_decimal", 0),
            ),
            points_against=format_fantasy_points(
                (roster.get("settings") or {}).get("fpts_against", 0),
                (roster.get("settings") or {}).get("fpts_against_decimal", 0),
            ),
            wins=(roster.get("settings") or {}).get("wins", 0),
            losses=(roster.get("settings") or {}).get("losses", 0),
            ties=(roster.get("settings") or {}).get("ties", 0),
            roster_id=roster.get("roster_id"),
            players=get_player_info(roster.get("players"), all_players),
            reserve=get_player_info(roster.get("reserve"), all_players),
            starters=build_starters(starters, all_players),
            record=(roster.get("metadata") or {}).get("record", None),
            streak=(roster.get("metadata") or {}).get("streak", None),
        )
        members[roster["roster_id"]] = Member(
            user=users_by_id.get(member_roster.user_id), roster=member_roster
        )

    return members


def get_my_team(members: dict[int, Member], user_id: str) -> Roster:

    for member in members.values():
        if member.user is None:
            continue
        if member.user.user_id == user_id:
            logger.debug(member.roster)
            return member.roster
    raise ValueError(f"User ID not found: {user_id}")


def filter_players(
    all_players: dict[str, dict],
    active_only: bool = True,
    require_team: bool = True,
    positions: AbstractSet[str] = FANTASY_POSITIONS,
) -> dict[str, dict]:
    filtered_players = {}
    for player_id, player_info in all_players.items():
        if active_only and not player_info.get("active"):
            continue
        if require_team and not player_info.get("team"):
            continue
        if set(player_info.get("fantasy_positions") or []).isdisjoint(positions):
            continue
        filtered_players[player_id] = player_info
    return filtered_players


def get_free_agents(
    members: dict[int, Member], filtered_players: dict[str, dict]
) -> dict[str, Player]:
    combined = set()
    for roster_id, member in members.items():
        logger.debug(
            "Member %s roster count: %s",
            roster_id,
            len(member.roster.players.keys()),
        )
        combined.update(member.roster.players.keys())
        combined.update(member.roster.reserve.keys())
    logger.debug("Rostered players: %s", len(combined))
    logger.debug("Filtered players: %s", len(filtered_players))
    free_agents = filtered_players.keys() - combined
    logger.debug("Free agent count: %s", len(free_agents))
    return get_player_info(free_agents, filtered_players)
