"""Prepare readable real Quizzes, a create-only owner checklist, and exact prompts.

Free: prompt capture substitutes OpenRouter at its external transport boundary.
Never overwrite owner annotations. Run from any directory using the backend venv.
"""
import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
import httpx
from main import create_app
from tests.fixtures import fixture_provider

DEST = ROOT / "docs/evaluation"
IDS = ["valuation-fundamentals", "professional-skills", "buyer-objections"]


def readable(example, review_path='../../docs/evaluation/owner-review.md'):
    q = example["quiz"]
    lines = [f'# Saved real Quiz: {example["id"]}', '',
             f'Original generation record: {example["record_url"]}', '',
             f'Saved record; inspect its provenance for the original model generation and any disclosed editorial changes. Playback makes no paid call. Model review is fallible. See [personal owner review and findings]({review_path}). These are evaluation samples, not a guarantee of content quality.', '',
             f'Topic: {q["topic"]}', f'Difficulty: {q["difficulty"]}; count: {q["count"]}',
             f'Generated: {q["metadata"]["generated_at"]}', '', '## Context and actual model/settings', '',
             '```json', json.dumps({"context": q["context"], "metadata": q["metadata"]}, indent=2), '```', '']
    for question in q['questions']:
        lines += [f'## {question["id"]}: {question["text"]}', '']
        lines += [f'- {c["id"]}. {c["text"]}' for c in question['choices']]
        lines += ['', f'Correct: {question["correct_choice_id"]}', '', question['explanation'], '']
        for c in question['citations']:
            lines += [f'Evidence: {c["source_id"]} / {c["passage_id"]}', '', '> ' + c['quote'].replace('\n', '\n> '), '']
    lines += ['## Retained Sources (excerpts, not full articles)', '', '```json', json.dumps(q['sources'], indent=2), '```', '']
    # Markdown presentation trims line endings; exact excerpt whitespace remains
    # inspectable in the structured record and JSON blocks below.
    return '\n'.join(line.rstrip() for line in '\n'.join(lines).splitlines()) + '\n'


async def repair_capture(force_invalid=True):
    # Temporary fixture credentials never become prompt text or public artifacts.
    names = ('OPENROUTER_API_KEY', 'DEMO_ACCESS_CODE')
    previous = {n: os.environ.get(n) for n in names}
    for n in names:
        os.environ[n] = 'fixture-only'
    records = []
    generated = 0

    async def provider(request):
        nonlocal generated
        body = json.loads(request.content)
        records.append(body)
        result = fixture_provider(request)
        if body.get('response_format', {}).get('json_schema', {}).get('name') == 'candidate':
            generated += 1
            if generated == 1 and force_invalid:
                content = json.loads(result['choices'][0]['message']['content'])
                content['questions'][0]['correct_choice_id'] = 'Z'
                result['choices'][0]['message']['content'] = json.dumps(content)
        return httpx.Response(200, json=result)

    try:
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=create_app(transport=httpx.MockTransport(provider))), base_url='http://fixture') as client:
            response = await client.post('/api/quizzes', json={}, headers={'X-Demo-Code': 'fixture-only'})
        assert response.status_code == 200, response.text
    finally:
        for n, value in previous.items():
            if value is None:
                os.environ.pop(n, None)
            else:
                os.environ[n] = value
    return records


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quiz-record', type=Path, default=Path('docs/evaluation/remediation/valuation-fundamentals-release.json'))
    parser.add_argument('--scope-record', type=Path, default=Path('docs/evaluation/remediation/buyer-objections-corrected.json'))
    args = parser.parse_args()
    examples = [json.loads((ROOT / f'backend/examples/{i}.json').read_text()) for i in IDS]
    for example in examples:
        (ROOT / f'backend/examples/{example["id"]}.md').write_text(readable(example, '../../docs/evaluation/remediation/editorial-review.md'))
    checklist = DEST / 'owner-review.md'
    if not checklist.exists():
        lines = ['# Personal owner review — pending', '',
                 'Owner: PENDING. Review date: PENDING. Completed annotations: 0/15.', '',
                 'Only the project owner fills this file. Agent and model observations are separate.',
                 'For each Question, read its choices, correct answer, explanation and cited passage in the linked readable record.',
                 'Use pass / fail / unsure for each dimension; add a specific reason, especially for fail or unsure.', '',
                 '- Support: does the passage support both the answer and explanation without outside assumptions?',
                 '- Ambiguity: is exactly one answer defensible in the stated context?',
                 '- Distractors: are wrong choices plausible, distinct and clearly incorrect?',
                 '- Repetition: is this a distinct learning point within this Quiz?',
                 '- Source suitability: is the publisher appropriate, attribution fair, and geography/period/date scope honest?', '',
                 'Submit the completed file or paste annotations in chat using `example-id/qN: support=..., ambiguity=..., distractors=..., repetition=..., source=...; note=...`.',
                 'Do not infer pass from an empty row. Changes prompted by findings require a recorded rerun.', '']
        for example in examples:
            lines += [f'## {example["id"]}', '', f'[Questions, answers and evidence](../../backend/examples/{example["id"]}.md)', '',
                      '| Question | Support | Ambiguity | Distractors | Repetition | Source suitability | Personal note |',
                      '| --- | --- | --- | --- | --- | --- | --- |']
            for q in example['quiz']['questions']:
                lines += [f'| {q["id"]}: {q["text"].replace("|", "/")} | PENDING | PENDING | PENDING | PENDING | PENDING | PENDING |']
            lines += ['']
        checklist.write_text('\n'.join(lines))
    repair = await repair_capture()
    normal_capture = await repair_capture(force_invalid=False)
    (DEST / 'prompt-normal-fixture.json').write_text(json.dumps({'kind': 'controlled_current_prompt_capture_not_live_evidence', 'requests': normal_capture}, indent=2) + '\n')
    (DEST / 'prompt-repair-fixture.json').write_text(json.dumps({'kind': 'controlled_prompt_capture_not_live_evidence', 'requests': repair}, indent=2) + '\n')
    normal = json.loads((ROOT / args.quiz_record).read_text())['provider_records']
    buyer = json.loads((ROOT / args.scope_record).read_text())['provider_records']
    # Exact expanded user messages and provider configuration, without headers.
    captures = [('scope', buyer[0]['request_payload'], 'live release buyer-objections'),
                ('research', normal[0]['request_payload'], 'live release valuation-fundamentals'),
                ('generation', normal_capture[1], 'controlled final-prompt capture after personal findings'),
                ('review', normal_capture[2], 'controlled final-prompt capture after personal findings'),
                ('repair', repair[2], 'controlled structural-failure capture'),
                ('re_review', repair[3], 'controlled structural-failure capture')]
    lines = ['# Exact final application prompts and configuration', '',
             'Generated by `scripts/prepare_submission.py` from actual public-API provider-boundary requests.',
             'Scope/research below retain actual live messages. Generation/review below are actual current-application messages from a controlled API run after two final instruction clarifications about publisher identity and non-exhaustive lists. Repair/re-review come from a controlled API run forcing an invalid answer identifier. Controlled captures are not paid results or real evaluation Questions; every earlier paid prompt remains in its original run record.',
             'Dynamic user messages change with the request, clock, retained excerpts, candidate and review. These are complete expanded examples, not a claim that all attempts used identical user text.',
             'All six stage system messages are the current application constants; re-review uses REVIEW_PROMPT and repair extends GENERATION_PROMPT.', '',
             'Endpoint: `https://openrouter.ai/api/v1/chat/completions`. Model configurable, tested `openai/gpt-5.4-mini`; reasoning low for scope/research and medium for generation/review/repair/re-review; temperature omitted; required parameter support; no provider fallback or transport retries.',
             'Research: explicit Exa web plugin, max_results 5. Other stages: strict JSON schemas. Deadline 90 seconds shared, at most five paid attempts. Token caps: scope 700; research 1500; generation/repair 6500; review/re-review 6000. Response cap 1 MB; passage cap 1600 characters / 16000 total.', '']
    for stage, payload, provenance in captures:
        lines += [f'## {stage} ({provenance})', '', 'System prompt:', '', '```text', payload['messages'][0]['content'], '```', '',
                  'User prompt (complete expanded message):', '', '```text', payload['messages'][1]['content'], '```', '',
                  'Configuration:', '', '```json', json.dumps({k:v for k,v in payload.items() if k != 'messages'}, indent=2), '```', '']
    (DEST / 'prompts.md').write_text('\n'.join(lines))
    print('Prepared three readable Quizzes, owner checklist, and six exact prompt/config captures. No paid calls.')


if __name__ == '__main__':
    asyncio.run(main())
