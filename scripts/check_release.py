"""Free delivered-change checks. Run with the locked backend environment.

Chromium must be installed. These tests replace OpenRouter; no paid requests.
"""
import argparse
import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'docs/evaluation/checks.json'
CHECKS = [
    ('API tests', ['uv', 'run', '--no-env-file', '--directory', 'backend', 'python', '-m', 'pytest']),
    ('API types', ['uv', 'run', '--no-env-file', '--directory', 'backend', 'mypy', 'main.py', 'models.py', 'provider.py', 'pipeline.py', 'offers.py']),
    ('API lint', ['uv', 'run', '--no-env-file', '--directory', 'backend', 'ruff', 'check', '.']),
    ('Score tests', ['npm', '--prefix', 'frontend', 'test']),
    ('Browser journeys', ['npm', '--prefix', 'frontend', 'run', 'test:browser', '--', '--reporter=line']),
    ('Frontend types', ['npm', '--prefix', 'frontend', 'run', 'typecheck']),
    ('Production build', ['npm', '--prefix', 'frontend', 'run', 'build']),
    ('Export OpenAPI', ['uv', 'run', '--no-env-file', '--directory', 'backend', 'python', '../scripts/export_contract.py']),
    ('Generate TypeScript contract', ['npm', '--prefix', 'frontend', 'run', 'contract']),
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=DEST)
    args = parser.parse_args()
    destination = args.output if args.output.is_absolute() else ROOT / args.output
    destination.parent.mkdir(parents=True, exist_ok=True)
    contracts = [ROOT / 'docs/api.openapi.json', ROOT / 'frontend/lib/api.generated.ts']
    before = [p.read_bytes() for p in contracts]
    record = {
        'kind': 'automated_delivered_change_checks', 'started_at': datetime.now(timezone.utc).isoformat(),
        'prior_attempts': [
            'Saved professional-skills API test: HTTP 404 before endpoint, then 20/20 example tests passed.',
            'Buyer-objections API test: HTTP 503 before retained file, then 21/21 example tests passed.',
            'Browser startup failed because sandbox could not bind localhost; rerun outside port sandbox.',
            'Browser startup failed at default browser path; used installed /tmp/99learn-playwright Chromium.',
            'Selector browser check failed waiting for Saved Quiz before UI existed; targeted rerun passed after implementation.',
            'Prettier invoked with wrong relative paths once; corrected repository-relative paths.'
        ], 'checks': [],
    }
    for name, command in CHECKS:
        started = time.monotonic()
        result = subprocess.run(command, cwd=ROOT, env={**os.environ, 'NEXT_TELEMETRY_DISABLED': '1'}, capture_output=True, text=True)
        output = result.stdout + result.stderr
        record['checks'].append({'name': name, 'command': command, 'exit_code': result.returncode, 'elapsed_seconds': round(time.monotonic()-started, 3), 'output': output})
        destination.write_text(json.dumps(record, indent=2) + '\n')
        print(json.dumps({'check': name, 'exit_code': result.returncode}), flush=True)
        if result.returncode:
            raise SystemExit(result.returncode)
    unchanged = before == [p.read_bytes() for p in contracts]
    record['contract_regeneration_unchanged'] = unchanged
    record['finished_at'] = datetime.now(timezone.utc).isoformat()
    destination.write_text(json.dumps(record, indent=2) + '\n')
    if not unchanged:
        raise SystemExit('Generated contract drift; inspect and rerun affected checks.')


if __name__ == '__main__':
    main()
