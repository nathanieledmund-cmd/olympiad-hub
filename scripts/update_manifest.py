#!/usr/bin/env python3
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETS_DIR = ROOT / "data" / "sets"
MANIFEST = ROOT / "data" / "manifest.json"
SUBJECTS = {"Algebra", "Number Theory", "Combinatorics", "Geometry"}
COMPLEXITIES = {"A", "B", "C", "D"}

def fail(message):
    raise SystemExit(f"Validation error: {message}")

entries = []
global_ids = set()

for path in sorted(SETS_DIR.glob("*.json")):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}\.json", path.name):
        fail(f"{path.name}: filename must be YYYY-MM-DD.json")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        fail(f"{path.name}: invalid JSON ({exc})")

    date = data.get("date")
    if not isinstance(date, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        fail(f"{path.name}: date must use YYYY-MM-DD")
    if path.stem != date:
        fail(f"{path.name}: filename date must match JSON date")
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        fail(f"{path.name}: title is required")
    problems = data.get("problems")
    if not isinstance(problems, list) or not problems:
        fail(f"{path.name}: problems must be a non-empty array")

    local_ids = set()
    for i, problem in enumerate(problems, 1):
        where = f"{path.name}, problem {i}"
        if not isinstance(problem, dict):
            fail(f"{where}: each problem must be an object")
        for field in ("id", "subject", "title", "statement", "solution"):
            if not isinstance(problem.get(field), str) or not problem[field].strip():
                fail(f"{where}: {field} is required")
        pid = problem["id"]
        if pid in local_ids or pid in global_ids:
            fail(f"{where}: duplicate problem id {pid!r}")
        local_ids.add(pid)
        if problem["subject"] not in SUBJECTS:
            fail(f"{where}: invalid subject {problem['subject']!r}")
        if type(problem.get("difficulty")) is not int or not 1 <= problem["difficulty"] <= 7:
            fail(f"{where}: difficulty must be an integer from 1 to 7")
        if problem.get("complexity") not in COMPLEXITIES:
            fail(f"{where}: complexity must be A, B, C, or D")
        if not isinstance(problem.get("skills"), list) or not all(isinstance(x, str) for x in problem["skills"]):
            fail(f"{where}: skills must be an array of strings")
    global_ids.update(local_ids)
    entries.append({"date": date, "title": data["title"], "file": path.name})

entries.sort(key=lambda item: item["date"], reverse=True)
MANIFEST.write_text(
    json.dumps({"schema_version": 1, "sets": entries}, ensure_ascii=False, indent=2) + "\n",
    encoding="utf-8"
)
print(f"Validated {len(entries)} set(s); manifest updated.")
