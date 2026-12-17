import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def test_geo_draft_only():
    rows=list(csv.DictReader((ROOT/'docs/planning/lawsearch-geo-questions-1500.csv').open(encoding='utf-8')))
    assert len(rows)==len({r['question'] for r in rows})==1500
    assert len({r['topic'] for r in rows})==24
    for r in rows:
        assert r['status']=='draft' and r['review_required']=='true'
        assert (ROOT/r['target'].lstrip('/')).is_file()
