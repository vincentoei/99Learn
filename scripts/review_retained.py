"""One paid review of a held-fixed retained candidate; no research or generation.

Compare the original review to the current app review prompt, retaining exact
messages, actual usage and provenance. This is a model judgment, not human review.
"""
import argparse
import asyncio
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from live_probe import RecordingTransport
import main  # loads the same private server configuration
from models import Review
from pipeline import REVIEW_PROMPT
from provider import OpenRouter, PipelineFailure
import httpx


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise SystemExit('Use a new output path; never overwrite a previous review.')
    record = json.loads(args.record.read_text())
    previous = next(r for r in record['provider_records'] if r.get('request_payload', {}).get('response_format', {}).get('json_schema', {}).get('name') == 'review')
    transport = RecordingTransport()
    started = time.monotonic()
    failure = None
    response = None
    async with httpx.AsyncClient(transport=transport) as client:
        provider = OpenRouter(client, os.environ['OPENROUTER_API_KEY'], os.getenv('OPENROUTER_MODEL', 'openai/gpt-5.4-mini'))
        try:
            response = await provider.complete('review', REVIEW_PROMPT, previous['request_payload']['messages'][1]['content'], 6000, Review)
        except PipelineFailure as error:
            failure = {'outcome': error.outcome, 'message': error.message}
    await transport.aclose()
    result = {
        'kind': 'one_fresh_model_review_of_held_fixed_real_candidate',
        'attempted_at': datetime.now(timezone.utc).isoformat(), 'source_record': str(args.record),
        'elapsed_ms': round((time.monotonic()-started)*1000), 'paid_calls': len(provider.calls),
        'previous_review': previous['structured_output'],
        'new_review': json.loads(response['content']) if response else None,
        'failure': failure,
        'metadata': [c.model_dump(mode='json') for c in provider.calls],
        'provider_records': transport.records,
        'notice': 'Only the new review is billable. Original Questions, selected excerpts and full user message held fixed. No historical usage is charged again; this is not a fresh generated Quiz or human quality approval.'
    }
    serialized = json.dumps(result, indent=2)
    for name in ('OPENROUTER_API_KEY', 'DEMO_ACCESS_CODE'):
        secret = os.environ.get(name)
        if secret:
            serialized = serialized.replace(secret, '[REDACTED]')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as output:
        output.write(serialized + '\n')
    print(json.dumps({'paid_calls': len(provider.calls), 'previous_approved': result['previous_review']['approved'], 'new_approved': result['new_review']['approved'] if result['new_review'] else None, 'failure': failure, 'elapsed_ms': result['elapsed_ms']}))


if __name__ == '__main__':
    asyncio.run(main())
