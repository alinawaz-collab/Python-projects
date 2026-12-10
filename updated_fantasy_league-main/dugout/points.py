"""Fantasy scoring with NumPy.

DELIVERABLE 3. Every function in this file is yours to write. They arrive with
their name, their docstring and the word pass, and pass is the only line you
have to delete.
"""

import numpy as np
from dugout.tally import match_arrays

# The bonus tables, biggest first, so the first one that fits is the highest.
RUNS_BONUS = [(100, 32), (50, 16), (30, 8)]
HAUL_BONUS = [(5, 16), (4, 8), (3, 4)]

CAPTAIN_MULTIPLIER = 2.0
VICE_CAPTAIN_MULTIPLIER = 1.5


# ---------------------------------------------------------------------------
# Session 9, part 1: four things an array can tell you
# ---------------------------------------------------------------------------

def total_runs(runs_off_bat):
    """Return the total runs scored off the bat."""
    return int(runs_off_bat.sum())


def count_boundaries(runs_off_bat, value):
    """Return how many balls went for exactly `value` runs off the bat."""
    return int((runs_off_bat == value).sum())


def balls_faced(legal_ball):
    """Return the number of balls faced."""
    return int(legal_ball.sum())


def strike_rate(runs_off_bat, legal_ball):
    """Return runs per 100 balls faced, rounded to 2 decimal places."""
    balls = balls_faced(legal_ball)
    if balls == 0:
        return 0.0
    return round((total_runs(runs_off_bat) / balls) * 100, 2)


# ---------------------------------------------------------------------------
# Session 9, part 2: the batting rules
# ---------------------------------------------------------------------------

def highest_bonus(value, table):
    """Return the largest bonus the value has earned, or 0 if it earned none."""
    for threshold, bonus in table:
        if value >= threshold:
            return bonus
    return 0


def is_duck(runs_off_bat, legal_ball, dismissed, role):
    """Return True if this innings is a duck that costs the player 2 points."""
    return (
        bool(dismissed)
        and total_runs(runs_off_bat) == 0
        and balls_faced(legal_ball) >= 1
        and role != "BOWL"
    )


def batting_points(card, role):
    """Return the batting points in one tally card."""
    runs = card["runs_off_bat"]
    legal = card["legal_ball"]
    dismissed = card["dismissed"]

    scored = total_runs(runs)
    points = scored
    points += count_boundaries(runs, 4) * 1
    points += count_boundaries(runs, 6) * 2
    points += highest_bonus(scored, RUNS_BONUS)
    if is_duck(runs, legal, dismissed, role):
        points -= 2

    return int(points)


# ---------------------------------------------------------------------------
# Session 9, part 3: the bowling rules
# ---------------------------------------------------------------------------

def overs_bowled(bowl_legal):
    """Return the number of overs bowled, as a number such as 3.5."""
    return float(bowl_legal.sum() / 6)


def economy(conceded, bowl_legal):
    """Return runs conceded per over, rounded to 2 decimal places."""
    overs = overs_bowled(bowl_legal)
    if overs == 0:
        return 0.0
    return round(float(conceded.sum()) / overs, 2)


def maiden_overs(conceded, bowl_legal, bowl_over):
    """Return how many maiden overs this bowler bowled."""
    maidens = 0
    for over in np.unique(bowl_over):
        in_this_over = bowl_over == over
        runs_in_over = conceded[in_this_over].sum()
        balls_in_over = bowl_legal[in_this_over].sum()
        if runs_in_over == 0 and balls_in_over >= 6:
            maidens += 1
    return int(maidens)


def bowling_points(card):
    """Return the bowling points in one tally card."""
    wickets = card["wickets_credited"]
    bowled_or_lbw = card["bowled_or_lbw"]
    maidens = maiden_overs(card["conceded"], card["bowl_legal"], card["bowl_over"])

    points = wickets * 25
    points += bowled_or_lbw * 8
    points += maidens * 12
    points += highest_bonus(wickets, HAUL_BONUS)

    return int(points)


def fielding_points(card):
    """Return the fielding points in one tally card."""
    return int(
        card["catches"] * 8
        + card["stumpings"] * 12
        + card["run_outs"] * 6
    )


def innings_worm(runs_off_bat):
    """Return the running total of the innings, ball by ball, as an array."""
    return np.cumsum(runs_off_bat)


# ---------------------------------------------------------------------------
# Session 10: the points engine
# ---------------------------------------------------------------------------

def card_points(card, role):
    """Return everything one player earned in one match, as a dict."""
    bat = batting_points(card, role)
    bowl = bowling_points(card)
    field = fielding_points(card)
    return {
        "batting": bat,
        "bowling": bowl,
        "fielding": field,
        "total": bat + bowl + field,
        "role": role,
    }


def score_match(match, roles):
    """Return a dict of player name -> the dict that card_points returns."""
    cards = match_arrays(match)
    return {
        name: card_points(card, roles.get(name, "BAT"))
        for name, card in cards.items()
    }


def multiplier_for(player, team):
    """Return 2.0 if this player is the team's captain, 1.5 if vice, else 1.0."""
    if team.captain == player:
        return CAPTAIN_MULTIPLIER
    if team.vice_captain == player:
        return VICE_CAPTAIN_MULTIPLIER
    return 1.0


def team_match_points(team, match, roles):
    """Return what one fantasy team scored in one match."""
    scored = score_match(match, roles)
    breakdown = []
    total = 0.0

    for player in team.players:
        card = scored.get(player.name)
        base = card["total"] if card else 0
        mult = multiplier_for(player, team)
        pts = base * mult
        total += pts
        breakdown.append({
            "name": player.name,
            "base": base,
            "multiplier": mult,
            "points": pts,
        })

    return {
        "total": total,
        "players": breakdown,
    }


def team_season_points(team, matches, roles):
    """Return what one fantasy team has scored across several matches."""
    per_match = [team_match_points(team, match, roles)["total"] for match in matches]
    return {
        "total": sum(per_match),
        "per_match": per_match,
    }
