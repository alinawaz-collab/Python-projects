# 🏏 Dugout — Fantasy Cricket Scoring Engine & Analytics

Dugout is a Python-based fantasy cricket scoring engine, season analytics suite, and API service. Built with **NumPy**, **pandas**, and **FastAPI**, it processes ball-by-ball match telemetry to calculate player fantasy points, analyze historical season performance, and generate live league leaderboards.

---

## 📂 Project Architecture

### Core Modules (Weeks 1–2)
Foundation files from earlier milestones (compatible with your own committed implementations):
* `dugout/models.py` — Core data structures for players, teams, and matches.
* `dugout/loader.py` — Data ingestion utilities for JSON match files and CSV datasets.
* `dugout/rules.py` — Fantasy team validation and credit constraints.
* `dugout/errors.py` — Custom exception classes (e.g., `InvalidTeamError`).
* `dugout/matches.py` — Match-level parsing and state helpers.
* `dugout/tally.py` *(Provided)* — Extracts ball-by-ball run arrays (NumPy) alongside wicket and catch counts for every player in a match. Do not modify.

### Week 3 Deliverables (To Implement)
Implement the functions in the files below by replacing `pass` statements. **Tip:** Work top-to-bottom within each file, as lower functions build directly upon earlier helpers.

| File | Sessions | Functions | Purpose |
| :--- | :---: | :---: | :--- |
| `dugout/points.py` | 9 & 10 | 18 | Vectorized NumPy calculations for batting, bowling, and fielding fantasy points. |
| `dugout/season.py` | 11 | 9 | Historical season analysis using pandas (`deliveries.csv`) to evaluate player value. |
| `dugout/report.py` | 12 | 6 | Generates full-season summary reports and official class standings. |
| `dugout/api.py` | 10 | 1 | Exposes the `GET /teams/{id}/points` endpoint to serve team scores via API. |

---

## 📊 Datasets & Reference Files

The `data/` directory separates **historical data** (used for player valuation) from **current season data** (used for live league scoring):

| Path | Description |
| :--- | :--- |
| `data/matches/match_01..12.json` | **Current Season:** Ball-by-ball JSON logs for the 12 matches played so far. |
| `data/deliveries.csv` | **Last Season:** Complete historical dataset (7,672 deliveries) for statistical analysis. |
| `data/worked_innings.csv` | Sample batting innings (ball-by-ball) for testing Session 9 functions. |
| `data/worked_spells.csv` | Sample bowling spells (ball-by-ball) for testing Session 9 functions. |
| `data/*_key.csv` | Ground-truth answer keys corresponding to the worked examples. |
| `data/expected_points.csv` | Reference player point totals across matches 5 through 9. |
| `data/reference_report.csv` | Target output schema and values for the Session 12 report. |
| `data/leaderboard_after_match12.csv` | Official class standings after Match 12. |

---

## ⚙️ Installation & Setup

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv

   # Windows (Command Prompt / PowerShell)
   .venv\Scripts\activate

   # Windows (Git Bash)
   source .venv/Scripts/activate

   # macOS / Linux
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify the dataset:**
   ```bash
   python -c "import pandas; print(pandas.read_csv('data/deliveries.csv').shape)"
   ```
   Expected output: `(7672, 22)`

---

## 🧪 Testing & Verification

Run the verification scripts incrementally (every 2–3 functions) rather than waiting until everything is written:

```bash
# Run automated checks for Sessions 9 & 10 (42 assertions)
# Outputs: 'ok', 'WRONG' (with expected vs. actual), or '--' (unstarted)
python check_points.py

# Validate Session 11 & 12 DataFrame outputs column-by-column
python check_report.py

# Calculate your own fantasy team's current season score
python score.py

# Print answers to the six historical season analysis questions
python -m dugout.season

# Generate the full-season report and class leaderboard
python -m dugout.report
```

---

## 📅 Submission & Attribution

* **Deadline:** Deliverable 3 is due **Friday, December 4 at 11:59 PM** (refer to `Week3_05_Deliverable_3_Brief.docx` for grading criteria).
* **Data Attribution:** Ball-by-ball cricket match data is sourced from [Cricsheet](https://cricsheet.org) and used under its open data terms.
