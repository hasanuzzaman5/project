"""Integration layer: the ONLY file that talks to teammates' code.
When their modules exist, the UI uses them automatically. Until then, a small in-memory
stand-in lets you run and demo the interface. Expected contract:

  database.add_report(kind, data: dict) -> int
  database.get_report(kind, report_id) -> dict | None
  database.list_reports(kind=None, status=None, query=None, limit=None) -> list[dict]
        each dict has: id, kind, item_name, category, color, description, location, date, status
  matching.find_matches(kind, report: dict) -> list[dict]
        each: {"report": dict, "score": 0-100, "reasons": [str]}   (sorted high -> low)
  database.add_claim(lost_id, found_id, answers: dict) -> None   (optional; Part 5 owner)
"""
from difflib import SequenceMatcher

try:
    import database as _db
except ImportError:
    _db = None
try:
    import matching as _matching
except ImportError:
    _matching = None

_mem = {"lost": [], "found": [], "notes": []}  # stand-in storage (demo only)


def add_report(kind, data):
    if _db:
        return _db.add_report(kind, data)
    row = {**data, "id": len(_mem[kind]) + 1, "kind": kind, "status": "Open"}
    _mem[kind].append(row)
    return row["id"]


def get_report(kind, report_id):
    if _db:
        return _db.get_report(kind, report_id)
    return next((r for r in _mem[kind] if r["id"] == report_id), None)


def list_reports(kind=None, status=None, query=None, limit=None):
    if _db:
        return _db.list_reports(kind=kind, status=status, query=query, limit=limit)
    rows = [r for k in ("lost", "found") if kind in (None, k) for r in _mem[k]]
    if status:
        rows = [r for r in rows if r["status"] == status]
    if query:
        rows = [r for r in rows if query.lower() in (r["item_name"] + r["description"]).lower()]
    rows.sort(key=lambda r: r["date"], reverse=True)
    return rows[:limit] if limit else rows


def get_matches(kind, report_id):
    report = get_report(kind, report_id)
    if _matching:
        return _matching.find_matches(kind, report)
    other = "found" if kind == "lost" else "lost"  # demo scoring only
    out = []
    for c in _mem[other]:
        if c["status"] != "Open":
            continue
        text = SequenceMatcher(None, report["description"].lower(), c["description"].lower()).ratio()
        cat, col = report["category"] == c["category"], report["color"] == c["color"]
        score = round(text * 50 + cat * 25 + col * 25)
        reasons = [f"Descriptions are {round(text*100)}% similar"]
        reasons += ["Same category: " + c["category"]] if cat else []
        reasons += ["Same color: " + c["color"]] if col else []
        out.append({"report": c, "score": score, "reasons": reasons})
    return sorted(out, key=lambda m: m["score"], reverse=True)[:5]


def get_stats():
    rows = list_reports()
    return {"lost": sum(r["kind"] == "lost" for r in rows), "found": sum(r["kind"] == "found" for r in rows),
            "recovered": sum(r["status"] == "Recovered" for r in rows)}


def submit_claim(lost_id, found_id, answers):
    if _db and hasattr(_db, "add_claim"):
        return _db.add_claim(lost_id, found_id, answers)
    _mem["notes"].append(f"Claim submitted for lost #{lost_id} / found #{found_id}. Waiting for staff review.")


def get_notifications():
    return _mem["notes"][::-1]


def unread_notification_count():
    return len(_mem["notes"])
