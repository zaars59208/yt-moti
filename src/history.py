"""Upload history (committed back to the repo by the workflow) -> 48h spacing + no repeated topics."""
import json
import os
from datetime import datetime, timezone

from config import DATA_DIR, MIN_HOURS_BETWEEN_UPLOADS

HISTORY_FILE = DATA_DIR / "history.json"


# The repo this run belongs to ("owner/name"). Copies made with "Use this template" inherit
# history.json from the template, so entries logged by another repo are ignored.
REPO = os.environ.get("GITHUB_REPOSITORY")


def _load_all():
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    return []


def load():
    items = _load_all()
    if REPO:
        items = [i for i in items if i.get("repo") in (None, REPO)]
    return items


def save(items):
    HISTORY_FILE.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def hours_since_last_upload():
    items = load()
    if not items:
        return None
    last = datetime.fromisoformat(items[-1]["uploaded_at"])
    return (datetime.now(timezone.utc) - last).total_seconds() / 3600


def is_due():
    h = hours_since_last_upload()
    return h is None or h >= MIN_HOURS_BETWEEN_UPLOADS


def add(entry):
    items = load()  # drops entries inherited from the template repo
    if REPO:
        entry["repo"] = REPO
    entry["uploaded_at"] = datetime.now(timezone.utc).isoformat()
    items.append(entry)
    save(items)


def used_titles():
    return [i.get("title", "") for i in load()]


def used_reference_ids():
    return {i["reference_id"] for i in load() if i.get("reference_id")}
