"""Export FastAPI's public OpenAPI contract for TypeScript generation."""

import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "backend"))
from main import app

(root / "docs/api.openapi.json").write_text(json.dumps(app.openapi(), indent=2) + "\n")
