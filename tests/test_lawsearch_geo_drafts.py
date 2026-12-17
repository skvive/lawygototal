import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_source_drafts_are_private_and_match_existing_ids():
    with (ROOT/'docs/planning/lawsearch-geo-questions-1500.csv').open(encoding='utf-8') as f:
        base={r['id']:r for r in csv.DictReader(f)}
    rows=json.loads((ROOT/'docs/planning/lawsearch-geo-drafts-batch-001.json').read_text(encoding='utf-8'))['items']
    assert len(rows)==len({r['id'] for r in rows})==12
    assert len({r['answer'] for r in rows})==12
    for r in rows:
        assert r['id'] in base and base[r['id']]['topic']=='employment'
        assert len(r['answer'])>50 and r['status']=='draft' and r['review_required'] is True
        assert r['reviewed_by'] is None and r['public'] is False
        assert all(u.startswith('https://www.law.go.kr/') for u in r['source_urls'])
    assert 'lawsearch-geo-drafts-batch-001' not in (ROOT/'seo_discovery.py').read_text()

def test_second_batch_no_duplicates_or_publish():
    with (ROOT/'docs/planning/lawsearch-geo-questions-1500.csv').open(encoding='utf-8') as f:
        base={r['id']:r for r in csv.DictReader(f)}
    paths=sorted((ROOT/'docs/planning').glob('lawsearch-geo-drafts-batch-*.json'))
    rows=[r for p in paths for r in json.loads(p.read_text(encoding='utf-8'))['items']]
    assert len(rows)==36==len({r['id'] for r in rows})
    assert len({r['answer'] for r in rows})==36
    for r in rows:
        assert r['id'] in base and base[r['id']]['topic']=='employment'
        assert r['status']=='draft' and r['review_required'] is True and r['reviewed_by'] is None and r['public'] is False
        assert len(r['answer'])>50 and all(u.startswith('https://www.law.go.kr/') for u in r['source_urls'])
