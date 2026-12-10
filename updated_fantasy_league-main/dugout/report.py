import numpy as np
import pandas as pd

from dugout.loader import load_players, load_teams
from dugout.matches import load_match
from dugout.points import team_season_points
from dugout.season import load_deliveries
from dugout.tally import BOWLER_WICKETS, player_roles


def per_match_tallies(deliveries):
    """Return one row per match per player, with everything needed to score them."""
    df = deliveries.fillna({"wicket_kind": "", "player_out": "", "fielder": ""}).copy()

    # 1. Batting per match per batter
    df["is_four"] = (df["runs_off_bat"] == 4).astype(int)
    df["is_six"] = (df["runs_off_bat"] == 6).astype(int)
    bat = (
        df.groupby(["match_id", "batter"])
        .agg(
            runs=("runs_off_bat", "sum"),
            balls_faced=("legal_ball", "sum"),
            fours=("is_four", "sum"),
            sixes=("is_six", "sum"),
        )
        .rename_axis(["match_id", "player"])
    )

    # Dismissals per match per player_out (covers non-strikers run out without facing)
    outs = df[df["player_out"] != ""]
    dismissals = (
        outs.groupby(["match_id", "player_out"])
        .size()
        .gt(0)
        .astype(int)
        .rename("dismissed")
        .rename_axis(["match_id", "player"])
    )
    bat = bat.join(dismissals, how="outer").fillna(0)

    # 2. Bowling per match per bowler
    df["conceded_ball"] = df["runs_off_bat"] + df["wides"] + df["noballs"]
    df["is_bowler_wicket"] = df["wicket_kind"].isin(BOWLER_WICKETS).astype(int)
    df["is_bowled_lbw"] = df["wicket_kind"].isin({"bowled", "lbw"}).astype(int)

    bowl = (
        df.groupby(["match_id", "bowler"])
        .agg(
            conceded=("conceded_ball", "sum"),
            legal_balls=("legal_ball", "sum"),
            wickets=("is_bowler_wicket", "sum"),
            bowled_or_lbw=("is_bowled_lbw", "sum"),
        )
        .rename_axis(["match_id", "player"])
    )

    # Maidens: group by (match_id, bowler, over) first, then sum per match per bowler
    overs = df.groupby(["match_id", "bowler", "over"]).agg(
        over_runs=("conceded_ball", "sum"),
        over_balls=("legal_ball", "sum"),
    )
    overs["is_maiden"] = ((overs["over_runs"] == 0) & (overs["over_balls"] >= 6)).astype(int)
    maidens = (
        overs.groupby(["match_id", "bowler"])["is_maiden"]
        .sum()
        .rename("maidens")
        .rename_axis(["match_id", "player"])
    )
    bowl = bowl.join(maidens, how="left").fillna(0)

    # 3. Fielding per match per fielder
    catches_df = df[df["wicket_kind"].isin({"caught", "caught and bowled"})].copy()
    catches_df["catcher"] = np.where(
        catches_df["fielder"] != "", catches_df["fielder"], catches_df["bowler"]
    )
    catches = (
        catches_df.groupby(["match_id", "catcher"])
        .size()
        .rename("catches")
        .rename_axis(["match_id", "player"])
    )

    stumpings_df = df[(df["wicket_kind"] == "stumped") & (df["fielder"] != "")]
    stumpings = (
        stumpings_df.groupby(["match_id", "fielder"])
        .size()
        .rename("stumpings")
        .rename_axis(["match_id", "player"])
    )

    runouts_df = df[(df["wicket_kind"] == "run out") & (df["fielder"] != "")]
    run_outs = (
        runouts_df.groupby(["match_id", "fielder"])
        .size()
        .rename("run_outs")
        .rename_axis(["match_id", "player"])
    )

    field = pd.concat([catches, stumpings, run_outs], axis=1).fillna(0)

    # Combine all three disciplines
    tallies = bat.join(bowl, how="outer").join(field, how="outer").fillna(0).astype(int)
    return tallies.reset_index().set_index("player")


def add_match_points(tallies, roles):
    """Return the tallies with batting, bowling, fielding and total points added."""
    df = tallies.copy()
    player_role = df.index.map(lambda name: roles.get(name, "BAT"))

    # Batting points
    runs_bonus = np.select([df["runs"] >= 100, df["runs"] >= 50, df["runs"] >= 30],default=0,)
    duck_penalty = np.where(
        (df["dismissed"] > 0)
        & (df["runs"] == 0)
        & (df["balls_faced"] >= 1)
        & (player_role != "BOWL"),
        -2,
        0,
    )
    df["batting_points"] = df["runs"] + df["fours"] + (2 * df["sixes"]) + runs_bonus + duck_penalty

    # Bowling points
    haul_bonus = np.select(
        [df["wickets"] >= 5, df["wickets"] >= 4, df["wickets"] >= 3],default=0,)
    df["bowling_points"] = (
        (df["wickets"] * 25)
        + (df["bowled_or_lbw"] * 8)
        + (df["maidens"] * 12)
        + haul_bonus
    )

    # Fielding points
    df["fielding_points"] = (
        (df["catches"] * 8)
        + (df["stumpings"] * 12)
        + (df["run_outs"] * 6)
    )

    df["total_points"] = df["batting_points"] + df["bowling_points"] + df["fielding_points"]
    return df


def build_report(deliveries, players):
    """Return the season report: one row per player, sorted by total points."""
    roles = player_roles(players)
    tallies = per_match_tallies(deliveries)
    scored = add_match_points(tallies, roles).reset_index()

    report = scored.groupby("player", as_index=False).agg(
        matches=("match_id", "nunique"),
        runs=("runs", "sum"),
        balls_faced=("balls_faced", "sum"),
        fours=("fours", "sum"),
        sixes=("sixes", "sum"),
        wickets=("wickets", "sum"),
        legal_balls=("legal_balls", "sum"),
        runs_conceded=("conceded", "sum"),
        maidens=("maidens", "sum"),
        catches=("catches", "sum"),
        stumpings=("stumpings", "sum"),
        run_outs=("run_outs", "sum"),
        batting_points=("batting_points", "sum"),
        bowling_points=("bowling_points", "sum"),
        fielding_points=("fielding_points", "sum"),
        total_points=("total_points", "sum"),
    )

    report["overs_bowled"] = (report["legal_balls"] / 6).round(1)
    report["strike_rate"] = np.where(
        report["balls_faced"] > 0,
        ((report["runs"] / report["balls_faced"]) * 100).round(2),
        np.nan,
    )
    report["economy"] = np.where(
        report["legal_balls"] > 0,
        (report["runs_conceded"] / (report["legal_balls"] / 6)).round(2),
        np.nan,
    )

    credits_df = pd.DataFrame(
        [{"player": p.name, "credits": p.credits} for p in players.values()]
    )
    report = report.merge(credits_df, on="player", how="left")
    report["points_per_credit"] = (report["total_points"] / report["credits"]).round(2)

    columns = [
        "player", "matches", "runs", "balls_faced", "strike_rate", "fours", "sixes",
        "wickets", "overs_bowled", "runs_conceded", "economy", "maidens",
        "catches", "stumpings", "run_outs",
        "batting_points", "bowling_points", "fielding_points", "total_points",
        "credits", "points_per_credit",
    ]
    report = report[columns].sort_values("total_points", ascending=False).reset_index(drop=True)
    return report


def best_value(report, min_points=200):
    """Return the players who gave the most fantasy points per credit."""
    filtered = report[report["total_points"] >= min_points].copy()
    return filtered.sort_values("points_per_credit", ascending=False).reset_index(drop=True)


def class_leaderboard(teams, matches, roles):
    """Return the class leaderboard as a DataFrame, highest total first."""
    rows = []
    for team in teams:
        season_pts = team_season_points(team, matches, roles)["total"]
        rows.append({
            "owner": team.owner,
            "team_name": team.team_name,
            "total_points": season_pts,
        })

    df = pd.DataFrame(rows).sort_values("total_points", ascending=False).reset_index(drop=True)
    df["rank"] = range(1, len(df) + 1)
    return df[["owner", "team_name", "total_points", "rank"]]


def main():
    """Build both tables, print them, and save the report to report.csv."""
    players = load_players("data/players.csv")
    roles = player_roles(players)
    deliveries = load_deliveries()

    report = build_report(deliveries, players)
    report.to_csv("report.csv", index=False)

    print("Top 10 Best Value Players (min 200 pts):")
    print(best_value(report).head(10), "\n")

    teams = load_teams("data/class_teams.csv", players)
    season = [load_match(f"data/matches/match_{n:02d}.json") for n in range(1, 13)]
    print("Class Leaderboard:")
    print(class_leaderboard(teams, season, roles))


if __name__ == "__main__":
    main()
