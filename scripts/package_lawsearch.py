"""Package the module and reviewed preview assets only, no environment or database files."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1]
roots=['static/lawsearch','static/b2c','templates/lawsearch','qa-output/lawsearch']
files=['lawsearch_directory.py','lawsearch_provider_sandbox.py','tests/test_lawsearch_provider_sandbox.py','docs/planning/LAWSEARCH_PROVIDER_SANDBOX_V110_20261217.md','docs/planning/lawsearch-geo-drafts-batch-002.json','docs/planning/lawsearch-geo-drafts-batch-001.json','tests/test_lawsearch_geo_drafts.py','docs/planning/LAWSEARCH_GEO_GATEWAY_QA_V19_20261217.md','tests/test_lawsearch_statutory.cjs','qa/lawsearch-statutory-qa.cjs','docs/planning/LAWSEARCH_STATUTORY_V19_20261217.md','lawsearch_booking.py','lawsearch_handoff.py','migrations/lawsearch_gateway_redemption.sql','docs/planning/LAWSEARCH_GATEWAY_V17_20261213.md','lawsearch_payment_guard.py','migrations/lawsearch_payment_reference.sql','docs/planning/LAWSEARCH_PAYMENT_REFERENCE_V18_20261213.md','lawsearch_publication.py','migrations/lawsearch_publication_review.sql','tests/test_lawsearch_publication.py','tests/test_lawsearch_geo.py','docs/planning/lawsearch-geo-questions-1500.csv','docs/planning/LAWSEARCH_LS06_09_20261212.md','tests/test_lawsearch_security.py','docs/planning/LAWSEARCH_LS04_05_20261212.md','migrations/lawsearch_free_pilot.sql','scripts/lawsearch_blogger_drafts.py','scripts/package_lawsearch.py','tests/test_lawsearch_booking.py','tests/test_lawsearch_preview.py','tests/test_lawsearch_blogger.py','tests/test_lawsearch_http.py','docs/planning/LAWSEARCH_LS01_LS02_20261210.md','docs/planning/LAWSEARCH_PILOT_HTTP_V14.md','qa/lawsearch-browser-qa.cjs','qa/lawsearch-blog-qa.cjs','static/brand/icon-32.png','docs/planning/LAWSEARCH_FREE_PILOT_20261210.md','docs/planning/LAWSEARCH_BLOGGER_HANDOFF_20261210.md','docs/planning/LAWSEARCH_V1_20261210.md','docs/planning/LAWSEARCH_TEMPLATE_V13.md']
for name in roots:
    files.extend(str(p.relative_to(ROOT)) for p in (ROOT/name).rglob('*') if p.is_file())
files.extend(str(p.relative_to(ROOT)) for p in (ROOT/'static/img/design').glob('lawygo-*-v6.webp'))
files.extend(['static/brand/lawygo-mark-flat-20261124.svg','static/favicon.ico'])
out=ROOT/'qa-output/LAWSEARCH_TEMPLATE_v1.10.zip'
out.parent.mkdir(exist_ok=True)
with ZipFile(out,'w',ZIP_DEFLATED) as z:
    for p in sorted(set(files)):
        f=ROOT/p
        if not f.is_file():raise FileNotFoundError(p)
        z.write(f,p)
    z.writestr('README.txt','LAWSEARCH v1.10 integration module. See docs/planning/LAWSEARCH_TEMPLATE_V13.md. No credentials or production DB. Requires LAWYGO TOTAL host for API and shared assets. Preview only.')
print('PACKAGED',out.name,len(set(files))+1)
