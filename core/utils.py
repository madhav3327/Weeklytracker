import json
import os
import secrets
import hashlib
import base64
from datetime import date
from pathlib import Path
from typing import Dict, Any
from django.conf import settings

# ---------- Password hashing (PBKDF2-HMAC-SHA256) ----------
ITERATIONS = 260_000

def hash_password(plain: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", plain.encode(), salt, ITERATIONS)
    return "pbkdf2_sha256$%d$%s$%s" % (
        ITERATIONS,
        base64.b64encode(salt).decode(),
        base64.b64encode(dk).decode(),
    )

def verify_password(plain: str, encoded: str) -> bool:
    try:
        algo, iters_s, salt_b64, hash_b64 = encoded.split("$")
        assert algo == "pbkdf2_sha256"
        iters = int(iters_s)
        salt = base64.b64decode(salt_b64.encode())
        expected = base64.b64decode(hash_b64.encode())
        dk = hashlib.pbkdf2_hmac("sha256", plain.encode(), salt, iters)
        return secrets.compare_digest(dk, expected)
    except Exception:
        return False

# ---------- JSON storage helpers ----------

def read_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def write_json(path: Path, data: Dict[str, Any]) -> None:
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)

# Users file structure: {"username": {"password": "pbkdf2_sha256$..."}}

def get_users_path() -> Path:
    return settings.USERS_FILE

# Per-user weekly data file: data/user_<username>.json
# structure: {"weeks": {"YYYY-Www": {"items": {id: {"name": str, "goal": int|None, "count": int}}}}}

def user_data_path(username: str) -> Path:
    safe = "".join(ch for ch in username if ch.isalnum() or ch in ("-", "_"))
    return settings.DATA_DIR / f"user_{safe}.json"


def iso_week_key(d: date | None = None) -> str:
    d = d or date.today()
    year, week, _ = d.isocalendar()
    return f"{year}-W{week:02d}"


def ensure_week_dict(data: Dict[str, Any], key: str) -> Dict[str, Any]:
    weeks = data.setdefault("weeks", {})
    week = weeks.setdefault(key, {})
    items = week.setdefault("items", {})
    return items


def new_item_id() -> str:
    return secrets.token_hex(8)