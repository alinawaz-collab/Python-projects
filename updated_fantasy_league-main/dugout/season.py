import pandas as pd
from dugout.tally import BOWLER_WICKETS


def load_deliveries(path="data/deliveries.csv"):
    """Return the de    liveries file as a DataFrame."""
    return pd.read_csv(path).fillna({"wicket_kind": "", "player_out": "", "fielder": ""})


def add_flags(deliveries):
    """Return the DataFrame with four new True/False columns added."""
    df = deliveries.copy()
    df["is_four"] = df["runs_off_bat"] == 4
    df["is_six"] = df["runs_off_bat"] == 6
    df["is_wicket"] = df["wicket_kind"] != ""
    df["is_dot"] = df["total_runs"] == 0
    return df


def most_sixes(deliveries, how_many=5):
    """Return the batters who hit the most sixes, as a Series of name -> count."""
    sixes = deliveries[deliveries["runs_off_bat"] == 6]
    return sixes["batter"].value_counts().head(how_many)


def most_dot_balls(deliveries, how_many=5):
    """Return the bowlers who bowled the most dot balls, as a Series."""
    dots = deliveries[deliveries["total_runs"] == 0]
    return dots["bowler"].value_counts().head(how_many)


def highest_scoring_venue(deliveries):
    """Return a DataFrame of venue -> runs, matches and runs per match."""
    summary = deliveries.groupby("venue").agg(
        total_runs=("total_runs", "sum"),
        matches=("match_id", "nunique"),
    )
    summary["runs_per_match"] = (summary["total_runs"] / summary["matches"]).round(1)
    return summary.sort_values("runs_per_match", ascending=False)


def run_rate_by_phase(deliveries):
    """Return the run rate in each phase of the innings, as a Series."""
    phases = {
        "powerplay": deliveries[deliveries["over"] < 6],
        "middle": deliveries[(deliveries["over"] >= 6) & (deliveries["over"] < 15)],
        "death": deliveries[deliveries["over"] >= 15],
    }
    rates = {}
    for name, subset in phases.items():
        legal = subset["legal_ball"].sum()
        rates[name] = round((subset["total_runs"].sum() / legal) * 6, 2) if legal > 0 else 0.0

    return pd.Series(rates)


def strike_rates(deliveries, min_balls=200):
    """Return a DataFrame of batter -> runs, balls faced and strike rate."""
    summary = deliveries.groupby("batter").agg(
        runs=("runs_off_bat", "sum"),
        balls_faced=("legal_ball", "sum"),
    )
    summary = summary[summary["balls_faced"] >= min_balls].copy()
    summary["strike_rate"] = ((summary["runs"] / summary["balls_faced"]) * 100).round(2)
    return summary.sort_values("strike_rate", ascending=False)


def wickets_by_bowler(deliveries, how_many=5):
    """Return the leading wicket-takers, as a Series of name -> wickets."""
    bowler_wickets = deliveries[deliveries["wicket_kind"].isin(BOWLER_WICKETS)]
    return bowler_wickets["bowler"].value_counts().head(how_many)


def main():
    """Print the answer to each question, with a heading, so the output reads."""
    df = load_deliveries()
    df = add_flags(df)

    print(f"Last season: {len(df)} balls, {df['match_id'].nunique()} matches, {df['venue'].nunique()} grounds\n")

    print("1. Most sixes")
    print(most_sixes(df), "\n")

    print("2. Most dot balls")
    print(most_dot_balls(df), "\n")

    print("3. Highest scoring venue")
    print(highest_scoring_venue(df), "\n")

    print("4. Run rate by phase")
    print(run_rate_by_phase(df), "\n")

    print("5. Strike rates (min 200 balls)")
    print(strike_rates(df).head(5), "\n")

    print("6. Leading wicket-takers")
    print(wickets_by_bowler(df), "\n")

df = pd.read_csv("data/deliveries.csv")

print(df.groupby("batting_team")["total_runs"].sum().sort_values(ascending=False), "\n")

# 2. For each batter: their runs, their balls faced, and how many matches they played
print("For each batter: their runs, their balls faced, and how many matches they played")
print(df.groupby("batter").agg(
    runs=("runs_off_bat", "sum"),
    balls_faced=("legal_ball", "sum"),
    matches=("match_id", "nunique"),
).head(10), "\n")

# 3. Which bowler conceded the most runs? (off the bat, wides, and no-balls only)
print(" Which bowler conceded the most runs? (off the bat, wides, and no-balls only)")
df["conceded"] = df["runs_off_bat"] + df["wides"] + df["noballs"]
print(df.groupby("bowler")["conceded"].sum().sort_values(ascending=False).head(5))


if __name__ == "__main__":
    main()
