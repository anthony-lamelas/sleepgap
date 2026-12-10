"""Add the 2024 presidential vote to the Findings 'Each dot is a state' chart (section 06).

Republican share of the two-party vote (Republican / (Republican + Democrat)), the same
definition used for 2020, from MIT Election Data and Science Lab, U.S. President 1976-2024
(data/raw/elections/president.csv). Writes rep24 / lean24 into site/src/data/charts.json
and a note into site/api/_data/findings.json for the chat.
Usage: python scripts/update_vote_2024.py
"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "site" / "src" / "data" / "charts.json"
FINDINGS = ROOT / "site" / "api" / "_data" / "findings.json"


def rep_share(year):
    p = pd.read_csv(ROOT / "data" / "raw" / "elections" / "president.csv")
    d = p[p.year == year]
    rep = d[d.party_simplified == "REPUBLICAN"].groupby("state_po").candidatevotes.sum()
    dem = d[d.party_simplified == "DEMOCRAT"].groupby("state_po").candidatevotes.sum()
    return rep / (rep + dem) * 100


def lean(v):
    return "Blue" if v < 45 else ("Purple" if v <= 55 else "Red")


def main():
    s24 = rep_share(2024)
    D = json.load(open(CHARTS))
    for row in D["scatter"]:
        row["rep24"] = round(float(s24[row["state"]]), 1)
        row["lean24"] = lean(row["rep24"])
    json.dump(D, open(CHARTS, "w"), ensure_ascii=False, separators=(",", ":"))

    sc = pd.DataFrame(D["scatter"])
    r = sc.change.corr(sc.rep24)
    F = json.load(open(FINDINGS))
    F["notes"] = [n for n in F["notes"] if not n.startswith("Politics (2024 vote)")]
    F["notes"].append(f"Politics (2024 vote): the Findings section 06 chart uses the 2024 Republican two-party vote share; "
                      f"change in worker short sleep (2013-14 to 2018-22) correlates r={r:+.2f} with it (r=+0.52 with 2020). "
                      f"Dot colors there use 2024 lean: FL, IA, OH, TX moved Purple->Red and NJ, NM, VA Blue->Purple vs 2020. "
                      f"Elsewhere on the site Blue/Purple/Red still means the 2020 vote.")
    json.dump(F, open(FINDINGS, "w"), ensure_ascii=False)
    print(f"updated {len(sc)} states; r = {r:+.3f}")


if __name__ == "__main__":
    main()
