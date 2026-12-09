"""Build the small, precomputed tables the chat agent queries (site/api/_data/).

No microdata ships with the site: only weighted rates by cell, with cells of
fewer than 50 respondents suppressed.
"""
import gzip, json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data" / "processed"
OUT = ROOT / "out"
DST = ROOT / "site" / "api" / "_data"
DST.mkdir(parents=True, exist_ok=True)
MIN_N = 50


def wrate(g):
    w = g["w"]
    return pd.Series({
        "short_pct": round(100 * np.average(g["short"], weights=w), 2),
        "very_short_pct": round(100 * np.average(g["very_short"], weights=w), 2),
        "mean_hours": round(float(np.average(g["sleep_h"], weights=w)), 3),
        "n": int(len(g)),
    })


def sleep_rates():
    d = pd.read_parquet(P / "brfss_individual.parquet",
                        columns=["year", "state", "w", "sleep_h", "short", "very_short",
                                 "age5", "female", "race", "educ", "income", "employ",
                                 "uninsured", "renter", "children"])
    d = d.dropna(subset=["short", "w"])
    d["sex"] = np.where(d["female"] == 1, "Women", "Men")
    d["age"] = pd.cut(d["age5"], [0, 3, 7, 9, 99], labels=["18-34", "35-54", "55-64", "65+"]).astype(str)
    d["insurance"] = np.where(d["uninsured"] == 1, "Uninsured", "Insured")
    d["housing"] = np.where(d["renter"] == 1, "Renter", "Owner/other")
    d["kids"] = np.where(d["children"] > 0, "Kids at home", "No kids at home")
    dims = ["sex", "age", "race", "educ", "income", "employ", "insurance", "housing", "kids"]
    for c in dims:
        d[c] = d[c].astype(str).replace({"nan": None})
    rows = []
    # state x year, all adults
    for (s, y), g in d.groupby(["state", "year"]):
        r = wrate(g); rows.append({"geo": s, "year": int(y), "dim": "all", "group": "All adults", **r})
    # state x year x one dimension
    for dim in dims:
        for (s, y, v), g in d.dropna(subset=[dim]).groupby(["state", "year", dim]):
            if len(g) < MIN_N:
                continue
            r = wrate(g); rows.append({"geo": s, "year": int(y), "dim": dim, "group": v, **r})
    # national x year x one dim, and two-way with employment
    for (y), g in d.groupby("year"):
        r = wrate(g); rows.append({"geo": "US", "year": int(y), "dim": "all", "group": "All adults", **r})
    for dim in dims:
        for (y, v), g in d.dropna(subset=[dim]).groupby(["year", dim]):
            r = wrate(g); rows.append({"geo": "US", "year": int(y), "dim": dim, "group": v, **r})
        if dim != "employ":
            for (y, e, v), g in d.dropna(subset=[dim, "employ"]).groupby(["year", "employ", dim]):
                if len(g) < MIN_N:
                    continue
                r = wrate(g); rows.append({"geo": "US", "year": int(y), "dim": f"employ+{dim}",
                                           "group": f"{e} | {v}", **r})
    out = pd.DataFrame(rows)
    # adjusted rates (state x year) from the model output
    adj = pd.read_csv(P / "brfss_state_year.csv")
    adj_cols = {"short_adj": "All adults", "adj_wage": "Wage employees", "adj_lowinc_wage": "Low-income wage employees",
                "adj_retired": "Retirees", "adj_black": "Black adults", "adj_white": "White adults", "adj_parents": "Parents"}
    arows = []
    for _, r in adj.iterrows():
        for c, name in adj_cols.items():
            if pd.notna(r[c]):
                arows.append({"geo": r["state"], "year": int(r["year"]), "group": name,
                              "short_adj_pct": round(100 * r[c], 2)})
    return out, pd.DataFrame(arows)


def main():
    rates, adj = sleep_rates()
    rates.to_json(DST / "sleep_rates.json", orient="records")
    adj.to_json(DST / "sleep_adjusted.json", orient="records")

    pol = pd.read_csv(P / "policy_panel.csv")
    vote = pd.read_csv(P / "pres_vote.csv")
    v20 = vote[vote.eyear == 2020].set_index("state")["rep2"].round(1)
    lean = {s: ("Red" if x > 55 else "Blue" if x < 45 else "Purple") for s, x in v20.items()}
    pol["rep_share_2020"] = pol["state"].map(v20)
    pol["lean"] = pol["state"].map(lean)
    pol.to_json(DST / "policy.json", orient="records")

    sb = pd.read_csv(P / "sleep_bills.csv")
    sb["lean"] = sb["state"].map(lean)
    sb["title"] = sb["title"].str.slice(0, 240)
    sb[["state", "year", "bill_number", "status_desc", "enacted", "category", "lean", "title"]] \
        .to_json(DST / "sleep_bills.json", orient="records")

    laws = pd.read_csv(OUT / "enacted_sleep_bills_curated.csv")
    laws = laws[laws["status_review"] == "confirmed"].copy()
    laws["lean"] = laws["state"].map(lean)
    laws["title"] = laws["title"].str.slice(0, 240)
    laws[["state", "year", "bill_number", "category", "work_direction", "lean", "title", "url"]] \
        .fillna("").to_json(DST / "sleep_laws.json", orient="records")

    en = pd.read_parquet(P / "enacted_topics.parquet",
                         columns=["state", "year_start", "bill_number", "title", "topic"])
    en["title"] = en["title"].fillna("").str.replace(r"\s+", " ", regex=True).str.slice(0, 160)
    with gzip.open(DST / "enacted_bills.tsv.gz", "wt", encoding="utf-8") as f:
        for r in en.itertuples(index=False):
            f.write(f"{r.state}\t{r.year_start}\t{r.bill_number}\t{r.topic}\t{r.title.replace(chr(9), ' ')}\n")

    findings = {
        "divergence": {
            "description": "Adjusted short sleep (<7h) among wage employees, average of 2013-14 vs 2022, by state labor-protection group (2022 labor index).",
            "groups": {"none (0 protections, 18 states)": {"change_pts": 3.2}, "strong (3-4 protections, 14 states)": {"change_pts": 1.5}},
            "series": json.load(open(ROOT / "site" / "src" / "data" / "charts.json"))["workers_adj"] if (ROOT / "site" / "src" / "data" / "charts.json").exists() else None,
        },
        "labor_index_twfe": pd.read_csv(OUT / "policy_inference.csv").to_dict("records"),
        "worker_subgroups": pd.read_csv(OUT / "worker_subgroups.csv").to_dict("records"),
        "state_change_workers": pd.read_csv(OUT / "state_change_workers.csv").to_dict("records"),
        "topic_mix_by_lean": pd.read_csv(OUT / "topic_mix_by_lean.csv").to_dict("records"),
        "topic_twfe": pd.read_csv(OUT / "topic_twfe.csv").to_dict("records"),
        "notes": [
            "Each additional labor protection: wage employees -0.84 pts short sleep (permutation p<0.001); low-income wage employees -1.06 (p=0.02); retirees -0.40 (p=0.07, not significant, placebo).",
            "Survives Census-division x year fixed effects (wage employees -0.70, p=0.024).",
            "Caveat: short sleep was already falling 1-2 waves before adoption (pre-trend) and the effect disappears with state-specific linear trends. Association, not cause.",
            "Black wage employees: -0.33 (se 0.54), no divergence.",
            "Very short sleep (<=5h): wage employees -0.50 (se 0.13); retirees -0.11 (n.s.).",
            "Dropping 2020: -0.79; dropping 2020 and 2022: -0.52 (se 0.22). Divergence visible by 2018 (none +2.1 vs strong +0.6).",
            "Politics: 2013-2022 change in worker short sleep correlates r=+0.46 with 2020 Republican share; level unrelated (r=-0.04).",
            "Sleep bills per 10,000 introduced: daylight saving time Red 4.9 vs Blue 1.7; work hours & fatigue Blue 4.2 vs Red 1.2.",
            "Enacted work-hour laws that protect workers: Blue 15, Purple 1, Red 0; that loosen limits: Blue 0, Purple 3, Red 2.",
            "Topic mix of all 261,372 enacted bills: Taxes & budget Red 14.4% vs Blue 8.9%; Labor Blue 3.5% vs Red 2.2%. No topic share predicts sleep within states (1 of 17 significant, chance level).",
        ],
    }
    json.dump(findings, open(DST / "findings.json", "w"))
    for f in sorted(DST.iterdir()):
        print(f.name, f.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
