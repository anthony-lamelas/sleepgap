"""Read-only tools the chat model can call. Pure Python over small precomputed tables in api/_data
(built by scripts/build_semantic.py and scripts/build_glossary.py). No microdata; cells with n < 50 are suppressed."""
import math
import gzip
import json
import os
import re
from functools import lru_cache

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_data")
MAX_ROWS = 60

STATES = ["AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "DC", "FL", "GA", "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME",
          "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI",
          "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY"]
YEARS = [2013, 2014, 2016, 2018, 2020, 2022]
DIMS = ["all", "sex", "age", "race", "educ", "income", "employ", "insurance", "housing", "kids"]
ADJ_GROUPS = ["All adults", "Wage employees", "Low-income wage employees", "Retirees", "Black adults", "White adults", "Parents"]
SLEEP_CATS = ["Daylight saving / clock time", "School start times", "Work hours & fatigue", "Infant safe sleep",
              "Sleep health & disorders", "Sleeping in public / camping"]
TOPICS = ["Agriculture & natural resources", "Business, finance & licensing", "Ceremonial & designations", "Civil rights & privacy",
          "Crime, courts & public safety", "Education", "Elections & ethics", "Environment & energy", "Families & social services",
          "Government operations", "Health", "Housing & property", "Labor & employment", "Taxes & budget",
          "Technology & communications", "Transportation", "Veterans & military"]
FINDINGS = ["key_notes", "divergence", "policy_estimates", "worker_subgroups", "state_change_workers", "topic_mix_by_lean", "topic_twfe"]


def _load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=None)
def rates():
    return _load("sleep_rates.json")


@lru_cache(maxsize=None)
def adjusted():
    return _load("sleep_adjusted.json")


@lru_cache(maxsize=None)
def policy():
    return _load("policy.json")


@lru_cache(maxsize=None)
def sleep_bills():
    return _load("sleep_bills.json")


@lru_cache(maxsize=None)
def sleep_laws():
    return _load("sleep_laws.json")


@lru_cache(maxsize=None)
def findings():
    return _load("findings.json")


@lru_cache(maxsize=None)
def glossary():
    return _load("glossary.json")


@lru_cache(maxsize=None)
def enacted():
    rows = []
    with gzip.open(os.path.join(DATA, "enacted_bills.tsv.gz"), "rt", encoding="utf-8") as f:
        for line in f:
            p = line.rstrip("\n").split("\t")
            if len(p) == 5:
                rows.append((p[0], int(p[1]), p[2], p[3], p[4], p[4].lower()))
    return rows


@lru_cache(maxsize=None)
def lean_of():
    return {r["state"]: r["lean"] for r in policy()}


# ---------------------------------------------------------------- helpers
def _states(v):
    if not v:
        return None
    out = {str(s).upper().strip() for s in v}
    bad = out - set(STATES) - {"US"}
    if bad:
        raise ValueError(f"Unknown state code(s): {sorted(bad)}. Use 2-letter codes (DC allowed) or 'US'.")
    return out


def _years(v):
    if not v:
        return None
    out = {int(y) for y in v}
    bad = out - set(YEARS)
    if bad:
        raise ValueError(f"No sleep data for {sorted(bad)}. Sleep years are {YEARS}.")
    return out


def _cap(rows, note=None):
    out = {"rows": rows[:MAX_ROWS], "row_count": len(rows)}
    if len(rows) > MAX_ROWS:
        out["note"] = f"Showing first {MAX_ROWS} of {len(rows)} rows; narrow the filters."
    if note:
        out["note"] = (out.get("note", "") + " " + note).strip()
    return out


def _score(words, text, mode):
    if not words:
        return 0
    n = sum(1 for w in words if w in text)
    if (mode == "all" and n < len(words)) or n == 0:
        return None
    return n


# ---------------------------------------------------------------- tools
def get_sleep_rates(states=None, years=None, dimension="all", groups=None):
    """Raw weighted sleep rates (not adjusted)."""
    dim = dimension or "all"
    two_way = dim.startswith("employ+")
    if dim not in DIMS and not (two_way and dim.split("+", 1)[1] in DIMS):
        raise ValueError(f"dimension must be one of {DIMS} or 'employ+<dimension>' (national only).")
    st = _states(states) or ({"US"} if two_way else None)
    if two_way and st != {"US"}:
        raise ValueError("Two-way 'employ+...' breakdowns exist only for geo 'US'.")
    yr = _years(years)
    gq = [g.lower() for g in groups] if groups else None
    rows = [r for r in rates() if r["dim"] == dim
            and (st is None or r["geo"] in st)
            and (yr is None or r["year"] in yr)
            and (gq is None or any(g in r["group"].lower() for g in gq))]
    rows.sort(key=lambda r: (r["geo"], r["group"], r["year"]))
    return _cap(rows, "short_pct = % sleeping <7h; very_short_pct = % sleeping <=5h; weighted, not adjusted. Cells with n<50 suppressed.")


def get_adjusted_rates(states=None, years=None, groups=None):
    """Adjusted short-sleep % (state x year), the measure used in the findings."""
    st = _states(states)
    yr = _years(years)
    if groups:
        bad = set(groups) - set(ADJ_GROUPS)
        if bad:
            raise ValueError(f"groups must be from {ADJ_GROUPS}")
    rows = [r for r in adjusted() if (st is None or r["geo"] in st) and (yr is None or r["year"] in yr)
            and (not groups or r["group"] in groups)]
    rows.sort(key=lambda r: (r["geo"], r["group"], r["year"]))
    return _cap(rows, "Adjusted for age, sex, race, education, income and employment. State-level only.")


def get_policies(states=None, years=None):
    st = _states(states)
    yr = _years(years)
    rows = [r for r in policy() if (st is None or r["state"] in st) and (yr is None or r["year"] in yr)]
    return _cap(rows, "1 = in effect by July 1 of that year. labor_index = paid_sick + paid_family + (no right_to_work) + mw_high (state minimum wage >= $8.25). lean from 2020 Republican share: Blue <45, Purple 45-55, Red >55.")


def get_finding(name):
    f = findings()
    if name == "key_notes":
        return {"notes": f["notes"]}
    if name == "divergence":
        return f["divergence"]
    if name == "policy_estimates":
        return {"rows": f["labor_index_twfe"], "note": "coef = change in adjusted short sleep (percentage points) per policy (or per $1 of minimum wage above federal for mw_above_fed). fe 'twfe' = state + year fixed effects; 'divyear' = state + Census-division-by-year. Outcomes: short_adj all adults, adj_wage wage employees, adj_lowinc_wage low-income wage employees, adj_retired retirees (placebo). p_permutation from 500 shuffles."}
    if name == "worker_subgroups":
        return {"rows": f["worker_subgroups"], "note": "Wage employees only. coef = change in short sleep per added labor protection (pts). chg_none/chg_strong = change 2013-14 to 2018-22 in states with 0 vs 3-4 protections."}
    if name == "state_change_workers":
        return {"rows": f["state_change_workers"], "note": "Adjusted short sleep among wage employees: early = avg 2013-14, late = avg 2018 & 2022, change in pts. labor22 = 2022 labor index; grp none/1/2/strong."}
    if name == "topic_mix_by_lean":
        return {"rows": f["topic_mix_by_lean"], "note": "Average state's % of enacted bills by topic, 2011-2023, by 2020 lean."}
    if name == "topic_twfe":
        return {"rows": f["topic_twfe"], "note": "Effect of a 10-point higher topic share (2 years before each survey) on adjusted short sleep; none meaningful (1 of 17 significant = chance)."}
    raise ValueError(f"name must be one of {FINDINGS}")


def search_bills(source="sleep_bills", text=None, states=None, year_from=None, year_to=None, category=None,
                 enacted_only=False, count_by=None, limit=10):
    out = _search_bills(source, text, states, year_from, year_to, category, enacted_only, count_by, limit, "all")
    if out["total_matches"] == 0 and text and len(re.findall(r"[a-z0-9]+", text.lower())) > 1:
        out = _search_bills(source, text, states, year_from, year_to, category, enacted_only, count_by, limit, "any")
        out["note"] = ("No title had all the words, so these match ANY word, best matches first. " + out.get("note", "")).strip()
    return out


def _search_bills(source, text, states, year_from, year_to, category, enacted_only, count_by, limit, mode):
    """source: sleep_bills (1,104 bills about sleep, any status), sleep_laws (101 hand-checked enacted sleep laws),
    enacted (all 261,372 enacted bills with a model-assigned topic)."""
    st = _states(states)
    words = [w for w in re.findall(r"[a-z0-9]+", (text or "").lower()) if len(w) > 1]
    limit = max(1, min(int(limit or 10), 25))
    yf, yt = int(year_from or 0), int(year_to or 9999)
    if count_by and count_by not in ("state", "year", "category", "lean"):
        raise ValueError("count_by must be state, year, category or lean")
    lean = lean_of()
    if source in ("sleep_bills", "sleep_laws"):
        data = sleep_bills() if source == "sleep_bills" else sleep_laws()
        if category and category not in SLEEP_CATS:
            raise ValueError(f"category must be one of {SLEEP_CATS}")
        hits = []
        for r in data:
            t = r["title"].lower()
            if st and r["state"] not in st:
                continue
            if not (yf <= r["year"] <= yt):
                continue
            if category and r["category"] != category:
                continue
            if enacted_only and source == "sleep_bills" and not r["enacted"]:
                continue
            sc = _score(words, t, mode)
            if sc is None:
                continue
            hits.append((sc, r))
        hits = [h for _, h in sorted(hits, key=lambda x: -x[0])]
        examples = [{**r, "url": r.get("url") or f"https://legiscan.com/{r['state']}/bill/{r['bill_number']}/{r['year']}"}
                    for r in hits[:limit]]
    elif source == "enacted":
        if category and category not in TOPICS:
            raise ValueError(f"For enacted bills, category is a topic from {TOPICS}")
        hits = []
        for s, y, num, topic, title, low in enacted():
            if st and s not in st:
                continue
            if not (yf <= y <= yt):
                continue
            if category and topic != category:
                continue
            sc = _score(words, low, mode)
            if sc is None:
                continue
            hits.append((sc, {"state": s, "year": y, "bill_number": num, "category": topic, "title": title, "lean": lean.get(s)}))
        hits = [h for _, h in sorted(hits, key=lambda x: -x[0])]
        examples = [{**h, "url": f"https://legiscan.com/{h['state']}/bill/{h['bill_number']}/{h['year']}"} for h in hits[:limit]]
    else:
        raise ValueError("source must be sleep_bills, sleep_laws or enacted")
    out = {"total_matches": len(hits), "examples": examples}
    if count_by:
        counts = {}
        for h in hits:
            k = lean.get(h["state"]) if count_by == "lean" else h.get(count_by)
            counts[k] = counts.get(k, 0) + 1
        out["counts"] = dict(sorted(counts.items(), key=lambda kv: (-kv[1], str(kv[0]))))
    if source == "enacted":
        out["note"] = "Topics come from a text classifier that is right about 65% of the time; titles truncated to 160 characters."
    return out


def define(term):
    q = (term or "").lower().strip()
    g = glossary()
    exact = [x for x in g if x["term"].lower() == q or x["id"] == q.replace(" ", "-")]
    hits = exact or [x for x in g if q and (q in x["term"].lower() or q in x["definition"].lower())]
    if not hits:
        return {"found": False, "note": "Not in the site glossary.", "terms_available": [x["term"] for x in g]}
    return {"found": True, "entries": hits[:5]}


def make_chart(type, title, x_label, y_label, series, charts_out):
    if type not in ("line", "bar", "scatter"):
        raise ValueError("type must be line, bar or scatter")
    if not (x_label and y_label and str(x_label).strip() and str(y_label).strip()):
        raise ValueError("Both x_label and y_label are required.")
    if not isinstance(series, list) or not series or len(series) > 5:
        raise ValueError("series must be a list of 1-5 series")
    if len(charts_out) >= 2:
        raise ValueError("At most 2 charts per answer.")
    clean = []
    for s in series:
        if not isinstance(s, dict):
            continue
        pts = []
        for p in (s.get("points") or [])[:80]:
            if not isinstance(p, (list, tuple)) or len(p) < 2:
                continue
            try:
                y = float(p[1])
            except (TypeError, ValueError):
                continue
            if not math.isfinite(y) or abs(y) > 1e12:      # NaN/Infinity aren't valid JSON; huge values hang the axis maths
                continue
            if isinstance(p[0], bool):
                continue
            if isinstance(p[0], (int, float)) and (not math.isfinite(p[0]) or abs(p[0]) > 1e12):
                continue
            x = p[0] if isinstance(p[0], (int, float)) else str(p[0])[:40]
            item = [x, round(y, 3)]
            if len(p) > 2:
                item.append(str(p[2])[:20])
            pts.append(item)
        if pts:
            clean.append({"name": str(s.get("name", ""))[:60], "points": pts})
    if not clean:
        raise ValueError("No valid points. Each point is [x, y] or [x, y, label].")
    charts_out.append({"type": type, "title": str(title)[:120], "x_label": str(x_label)[:80],
                       "y_label": str(y_label)[:80], "series": clean})
    return {"ok": True, "note": "Chart will be shown under your answer. Don't repeat every number in text."}


# ---------------------------------------------------------------- schemas
_arr_states = {"type": "array", "items": {"type": "string"}, "description": "2-letter state codes (DC ok) or 'US' for national. Omit for all."}
_arr_years = {"type": "array", "items": {"type": "integer", "enum": YEARS}, "description": "Survey years. Omit for all."}

TOOLS = [
    {"name": "get_sleep_rates",
     "description": "Raw weighted sleep measures from the CDC BRFSS by state (or 'US') x survey year x one demographic dimension: short_pct (% sleeping under 7h), very_short_pct (% 5h or less), mean_hours, n. National data also has two-way breakdowns 'employ+<dim>' (e.g. 'Wage employee | Women'). Use for descriptive questions about who sleeps less.",
     "input_schema": {"type": "object", "properties": {
         "states": _arr_states, "years": _arr_years,
         "dimension": {"type": "string", "description": "One of: " + ", ".join(DIMS) + ", or employ+<dim> (US only). Groups: sex Men/Women; age 18-34/35-54/55-64/65+; race White/Black/Hispanic/Asian/PI/AIAN/Other; educ <HS/HS/Some college/College grad; income <$15k/$15-25k/$25-35k/$35-50k/$50k+/Missing; employ Wage employee/Self-employed/Unemployed/Homemaker/Student/Retired/Unable to work; insurance Insured/Uninsured; housing Renter/Owner/other; kids Kids at home/No kids at home."},
         "groups": {"type": "array", "items": {"type": "string"}, "description": "Optional substring filter on group names."}},
         "additionalProperties": False}},
    {"name": "get_adjusted_rates",
     "description": "Demographically adjusted short-sleep % by state x year for: " + ", ".join(ADJ_GROUPS) + ". This is the measure used in the site's findings (compares like with like across states).",
     "input_schema": {"type": "object", "properties": {
         "states": _arr_states, "years": _arr_years,
         "groups": {"type": "array", "items": {"type": "string", "enum": ADJ_GROUPS}}}, "additionalProperties": False}},
    {"name": "get_policies",
     "description": "State labor/health policy by survey year: medicaid_exp, paid_sick, paid_family, right_to_work, mw_eff (effective minimum wage $), mw_high, labor_index (0-4), rep_share_2020, lean (Blue/Purple/Red).",
     "input_schema": {"type": "object", "properties": {"states": _arr_states, "years": _arr_years}, "additionalProperties": False}},
    {"name": "get_finding",
     "description": "Pre-computed results from the project's analysis. key_notes = headline numbers and caveats (start here for 'what did you find' or causal questions); divergence = worker short-sleep series by state group; policy_estimates = regression table; worker_subgroups; state_change_workers = per-state change for wage workers (use to rank states); topic_mix_by_lean; topic_twfe.",
     "input_schema": {"type": "object", "properties": {"name": {"type": "string", "enum": FINDINGS}}, "required": ["name"], "additionalProperties": False}},
    {"name": "search_bills",
     "description": "Find real state bills. source='sleep_bills': 1,104 bills about sleep (any status, 2011-2023) with category; 'sleep_laws': 101 hand-checked enacted sleep laws with work_direction and LegiScan links; 'enacted': all 261,372 enacted bills with a model-assigned topic. text must all appear in the title. Use count_by for tallies. Returns total_matches, examples (with url), optional counts.",
     "input_schema": {"type": "object", "properties": {
         "source": {"type": "string", "enum": ["sleep_bills", "sleep_laws", "enacted"]},
         "text": {"type": "string", "description": "Words that must all appear in the title, e.g. 'nurse overtime'."},
         "states": _arr_states,
         "year_from": {"type": "integer"}, "year_to": {"type": "integer"},
         "category": {"type": "string", "description": "sleep_bills/sleep_laws: " + "; ".join(SLEEP_CATS) + ". enacted: one of " + "; ".join(TOPICS) + "."},
         "enacted_only": {"type": "boolean", "description": "sleep_bills only."},
         "count_by": {"type": "string", "enum": ["state", "year", "category", "lean"]},
         "limit": {"type": "integer", "description": "Examples to return, max 25 (default 10)."}},
         "required": ["source"], "additionalProperties": False}},
    {"name": "define",
     "description": "Look up a term in the site's glossary (plain-language definitions).",
     "input_schema": {"type": "object", "properties": {"term": {"type": "string"}}, "required": ["term"], "additionalProperties": False}},
    {"name": "make_chart",
     "description": "Show a chart under your answer when a trend or comparison is clearer as a picture (max 2 per answer). line = values over years; bar = compare categories (x = category name); scatter = two measures per state (point = [x, y, 'ST']). Both axis labels are required and must name the measure and unit.",
     "input_schema": {"type": "object", "properties": {
         "type": {"type": "string", "enum": ["line", "bar", "scatter"]},
         "title": {"type": "string"},
         "x_label": {"type": "string", "description": "e.g. 'Survey year'"},
         "y_label": {"type": "string", "description": "e.g. 'Adults sleeping < 7 h (%)'"},
         "series": {"type": "array", "maxItems": 5, "items": {"type": "object", "properties": {
             "name": {"type": "string"},
             "points": {"type": "array", "items": {"type": "array", "items": {"type": ["number", "string"]}}, "description": "[[x, y], ...] or [[x, y, label], ...]"}},
             "required": ["name", "points"], "additionalProperties": False}}},
         "required": ["type", "title", "x_label", "y_label", "series"], "additionalProperties": False}},
]


def run_tool(name, args, charts_out):
    args = args or {}
    if name == "get_sleep_rates":
        return get_sleep_rates(args.get("states"), args.get("years"), args.get("dimension", "all"), args.get("groups"))
    if name == "get_adjusted_rates":
        return get_adjusted_rates(args.get("states"), args.get("years"), args.get("groups"))
    if name == "get_policies":
        return get_policies(args.get("states"), args.get("years"))
    if name == "get_finding":
        return get_finding(args.get("name"))
    if name == "search_bills":
        return search_bills(args.get("source", "sleep_bills"), args.get("text"), args.get("states"), args.get("year_from"),
                            args.get("year_to"), args.get("category"), bool(args.get("enacted_only")), args.get("count_by"),
                            args.get("limit", 10))
    if name == "define":
        return define(args.get("term"))
    if name == "make_chart":
        return make_chart(args.get("type"), args.get("title", ""), args.get("x_label"), args.get("y_label"),
                          args.get("series"), charts_out)
    raise ValueError(f"Unknown tool {name}")
