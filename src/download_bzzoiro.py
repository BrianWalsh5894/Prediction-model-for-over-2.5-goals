"""
Bzzoiro xG download - the xG source for the European leagues since 30 Nov 2026
(replaced Understat, down since ~2 Nov 2026), and the National League shots/xG.
Run automatically by weekly_predict.py --group eu_upper (via
model_v3_eu_upper.refresh_data); can also be run on its own before predicting
the National League.

Downloads per-match xG (and shotmap shot / on-target counts) for every
finished match in:
  La Liga, Serie A, Bundesliga, Ligue 1   2024/25 - today
      (2024/25-Oct 2026 overlap Understat - import_bzzoiro_xg.py fits the
       conversion to the Understat scale on that overlap)
  National League, League Two             2026/27 - today
      (refresh for the v3-conf model)

Output (data/raw/bzzoiro/):
  bzzoiro_xg.csv          one row per match
  bzzoiro_xg_raw.jsonl    full /stats/ payload per match

Reads the API token from config/bzzoiro_token.txt (never printed).
Resumable: run it again and it skips matches already saved.
After the first full download only new matches are fetched. Run from src/:
    python download_bzzoiro.py      (download only)
    python update_bzzoiro.py        (download + import into the database)
"""

import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://sports.bzzoiro.com/api/v2"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN_FILE = os.path.join(ROOT, "config", "bzzoiro_token.txt")
OUT_DIR = os.path.join(ROOT, "data", "raw", "bzzoiro")
CSV_PATH = os.path.join(OUT_DIR, "bzzoiro_xg.csv")
RAW_PATH = os.path.join(OUT_DIR, "bzzoiro_xg_raw.jsonl")
OLD_DIR = os.path.join(ROOT, "scratch")   # first version saved here
TODAY = time.strftime("%Y-%m-%d")

S2425 = ("2024/25", "2024-07-01", "2025-06-30")
S2526 = ("2025/26", "2025-07-01", "2026-06-30")
S2627 = ("2026/27", "2026-07-01", TODAY)

# (our league name, accepted Bzzoiro names, country keyword, known id or None, seasons)
LEAGUES = [
    ("La Liga", ["laliga", "la liga", "primera division", "laliga ea sports"], "spain", None, [S2425, S2526, S2627]),
    ("Serie A", ["serie a"], "italy", None, [S2425, S2526, S2627]),
    ("Bundesliga", ["bundesliga"], "germany", None, [S2425, S2526, S2627]),
    ("Ligue 1", ["ligue 1", "ligue 1 mcdonald's"], "france", None, [S2425, S2526, S2627]),
    ("National League", ["national league"], "england", 91, [S2627]),
    ("League Two", ["league two", "efl league two"], "england", 87, [S2627]),
]
FIELDS = ["event_id", "league", "season", "event_date", "home_team", "away_team", "home_score", "away_score",
          "xg_estimated", "home_xg", "away_xg", "shotmap_len",
          "home_shots_sm", "away_shots_sm", "home_sot_sm", "away_sot_sm"]
TOKEN = None
N_REQ = 0


def get(url, max_retries=5):
    global N_REQ
    for _ in range(max_retries):
        N_REQ += 1
        req = urllib.request.Request(url, headers={"Authorization": f"Token {TOKEN}"})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 401 or e.code == 403:
                sys.exit(f"STOP: Bzzoiro refused the token (HTTP {e.code}). Check config/bzzoiro_token.txt.")
            if e.code == 429:
                wait = int(e.headers.get("Retry-After", "60"))
                print(f"    rate limited - waiting {wait}s")
                time.sleep(wait + 1)
                continue
            if e.code >= 500:
                time.sleep(10)
                continue
            print(f"    HTTP {e.code} for {url}")
            return None
        except urllib.error.URLError as e:
            print(f"    network error ({e}) - retry in 10s")
            time.sleep(10)
    raise RuntimeError(f"gave up: {url}")


def all_pages(url):
    out = []
    while url:
        data = get(url)
        if not data:
            break
        if isinstance(data, list):
            return data
        out.extend(data.get("results", []))
        url = data.get("next")
    return out


def find_league_ids():
    leagues = all_pages(f"{BASE}/leagues/?limit=500")
    ids, problems = {}, []
    for name, accepted, country, known, _ in LEAGUES:
        if known:
            ids[name] = known
            continue
        hits = [lg for lg in leagues
                if str(lg.get("name", "")).strip().lower() in accepted
                and country in str(lg.get("country", lg.get("country_name", ""))).lower()]
        if len(hits) == 1:
            ids[name] = hits[0]["id"]
        else:
            near = [f"{lg.get('id')}: {lg.get('name')} ({lg.get('country', lg.get('country_name'))})"
                    for lg in leagues if country in str(lg.get("country", lg.get("country_name", ""))).lower()]
            problems.append(f"{name}: {len(hits)} matches. Leagues in that country: {near[:15]}")
    for name, i in ids.items():
        print(f"  {name}: league_id {i}")
    if problems:
        print("\nSTOP: couldn't pick these leagues for certain - paste this to Claude:")
        for p in problems:
            print("  " + p)
        sys.exit(1)
    return ids


def list_events(league_id, d_from, d_to):
    q = urllib.parse.urlencode({"league_id": league_id, "status": "finished",
                                "date_from": d_from, "date_to": d_to, "limit": 200})
    return all_pages(f"{BASE}/events/?{q}")


def shotmap_counts(shotmap):
    c = {"home_shots_sm": 0, "away_shots_sm": 0, "home_sot_sm": 0, "away_sot_sm": 0}
    for s in shotmap or []:
        if "own" in str(s.get("gtype", "")).lower():
            continue
        side = "home" if s.get("home") else "away"
        c[f"{side}_shots_sm"] += 1
        if s.get("type") in ("goal", "save"):
            c[f"{side}_sot_sm"] += 1
    return c


def main():
    global TOKEN
    if not os.path.exists(TOKEN_FILE):
        sys.exit(f"STOP: {TOKEN_FILE} not found.")
    with open(TOKEN_FILE, encoding="utf-8-sig") as f:
        TOKEN = f.read().strip()
    if not TOKEN:
        sys.exit(f"STOP: {TOKEN_FILE} is empty.")

    os.makedirs(OUT_DIR, exist_ok=True)
    for f in ("bzzoiro_xg.csv", "bzzoiro_xg_raw.jsonl"):     # one-off move from scratch/
        old, new = os.path.join(OLD_DIR, f), os.path.join(OUT_DIR, f)
        if os.path.exists(old) and not os.path.exists(new):
            import shutil
            shutil.copy2(old, new)
            print(f"Copied {f} from scratch/ to data/raw/bzzoiro/")

    print("Bzzoiro: finding league ids...")
    ids = find_league_ids()

    done = set()
    if os.path.exists(CSV_PATH):
        with open(CSV_PATH, newline="", encoding="utf-8") as f:
            done = {int(r["event_id"]) for r in csv.DictReader(f)}
        print(f"Bzzoiro: {len(done)} matches already saved")
    new_file = not os.path.exists(CSV_PATH)
    with open(CSV_PATH, "a", newline="", encoding="utf-8") as cf, open(RAW_PATH, "a", encoding="utf-8") as rf:
        w = csv.DictWriter(cf, fieldnames=FIELDS)
        if new_file:
            w.writeheader()
        try:
            for name, _, _, _, seasons in LEAGUES:
                for season, d_from, d_to in seasons:
                    events = [e for e in list_events(ids[name], d_from, d_to) if e["id"] not in done]
                    if events:
                        print(f"  {name} {season}: {len(events)} new matches to fetch")
                    for i, e in enumerate(events, 1):
                        s = get(f"{BASE}/events/{e['id']}/stats/") or {}
                        st = s.get("stats") or {}
                        h, a = st.get("home") or {}, st.get("away") or {}
                        row = {"event_id": e["id"], "league": name, "season": season,
                               "event_date": e.get("event_date"),
                               "home_team": e.get("home_team"), "away_team": e.get("away_team"),
                               "home_score": e.get("home_score"), "away_score": e.get("away_score"),
                               "xg_estimated": s.get("xg_estimated"),
                               "home_xg": (h.get("xg") or {}).get("actual"),
                               "away_xg": (a.get("xg") or {}).get("actual"),
                               "shotmap_len": len(s.get("shotmap") or [])}
                        row.update(shotmap_counts(s.get("shotmap")))
                        w.writerow(row)
                        rf.write(json.dumps({"event_id": e["id"], "event": e, "stats": s}) + "\n")
                        done.add(e["id"])
                        if i % 100 == 0 or i == len(events):
                            cf.flush()
                            rf.flush()
                            print(f"  {name} {season}: {i}/{len(events)}  (requests so far: {N_REQ})")
                        time.sleep(0.1)
        except KeyboardInterrupt:
            sys.exit("\nStopped - progress saved, run again to resume. Nothing was predicted.")
    print(f"Bzzoiro: {len(done)} matches saved ({N_REQ} requests this run).")


if __name__ == "__main__":
    main()
