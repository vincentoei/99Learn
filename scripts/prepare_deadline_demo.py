"""Stage disposable hosted copies without credentials or production changes.

Run from the repository root: python3 scripts/prepare_deadline_demo.py /tmp/<new-dir>
Deploy the resulting backend/ and frontend/ as separate temporary Vercel projects.
"""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parents[1]
destination = Path(sys.argv[1]).resolve()
destination.mkdir(parents=True, exist_ok=False)
copied = {}
for area in ("backend", "frontend"):
    paths = subprocess.check_output(
        ["git", "ls-files", area], cwd=root, text=True
    ).splitlines()
    for relative in paths:
        source = root / relative
        if "/tests/" in relative or source.name == "AGENTS.md":
            continue
        target = destination / relative
        if relative == "backend/main.py":
            target = destination / "backend/application.py"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        copied[relative] = hashlib.sha256(source.read_bytes()).hexdigest()

shutil.copyfile(
    root / "scripts/fixtures/deadline_entry.py", destination / "backend/main.py"
)
manifest = {
    "source_commit": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True
    ).strip(),
    "source_sha256": copied,
    "entrypoint": "Unmodified backend/main.py is application.py; temporary fixture is main.py",
    "fixture_sha256": hashlib.sha256(
        (destination / "backend/main.py").read_bytes()
    ).hexdigest(),
    "provider": "In-process httpx.MockTransport sleeps 120s; no paid network calls",
    "application_deadline_seconds": 90,
    "function_deadline_seconds": 95,
}
(destination / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(json.dumps({"staged": str(destination), "source_files": len(copied)}))
