-- LAWYGO TOTAL 2026-12-02 P2 exact review-packet source/old-proposal provenance QA, READ ONLY.
-- Expected hashes are transcribed from the existing ChatGPT_Library Google Doc LAWYGO_WIKI_P2_FULL_REWRITE_DIFF_REVIEW_20261202_v1.
-- This verifies text versions and review states, NOT real legal source correctness or attorney sign-off.
WITH expected(revision_id,run_key,original_status,source_md5,prior_proposed_md5) AS (VALUES
(66,'wiki-deepening-20261202-v1','published','8826be07695b2059673484792744fc30','3f8fb7d28c4464d3353758c127eee2d2'),
(67,'wiki-deepening-20261202-v1','published','e8802f39c8f9d85a90c602afe12d13c2','4ac7384e54e04c885efb0613bbd51f70'),
(90,'wiki-deepening-20261202-v1','published','e83d4b53eaa1018777b566ab8f85b18c','5e84da93a20cdc814d1e8f5f0762c132'),
(91,'wiki-deepening-20261202-v1','published','481801eb886ed0d6e5ef16f19386edca','3854bfbe6d5664e898f87a0118f9b41c'),
(150,'wiki-deepening-20261202-v1','published','7e15d4128d34c90d2acd9ad5e806c8e7','196adfac96b5139d8337f801ba336a36'),
(204,'wiki-deepening-20261202-v1','published','e5abcd88b9d06508932e0d6cee56b084','6c4ad00e1c71beb8824b1d4fd58031cc'),
(205,'wiki-deepening-20261202-v1','published','6b2378fdd72d607fed8e5b37f090db86','aa2a9e06de73a50e88841948289bcb44'),
(247,'wiki-deepening-20261202-v1','published','981dd87f3524bf9ebe1547d70125c1fb','62edf13616ebfe91b48a57786b6e48da'),
(1264,'wiki-deepening-20261202-v1','draft','e514d5991f774371e6523b82819bf1f6','61130dbb68b3c67b5398ad5f27079d96'),
(1363,'wiki-deepening-20261202-v1','draft','e081489d77ee718ada845fc838e77148','3fc025c7475bc6bbf4af91fbbae6f1a1'),
(1779,'wiki-deepening-20261202-v1','draft','254bfc004175006dc29345187682dc24','e585562e14a079691431b168fb0bcbdd'),
(1960,'wiki-deepening-20261202-v1','draft','e1a1894d1a6905e46de25ca31fe6d3c1','b1ece084f3af5aa8ce693823f97fb762'),
(877,'wiki-priority-short-20261202-v1','draft','14f796450ca6c1fcadfe0ef4288b03e2','f9a2b75260081b3147c7fa1f31e1ac1c'),
(913,'wiki-priority-short-20261202-v1','draft','da8ed0b52f88337637e5725c781c8f48','329c0ad74aa377a703b8111148c72570'),
(919,'wiki-priority-short-20261202-v1','draft','e81ce1e0c4d2fe38bb7429c3a2de0d0a','93da1cfd04514e18038ba2c0268a6019'),
(920,'wiki-priority-short-20261202-v1','draft','ad39a39657821e903e357ef0bd81cd98','ea7dc3ebac7b9fa3060da581c599d825'),
(922,'wiki-priority-short-20261202-v1','draft','a06c5f40bc9398128c1c464215535d51','5499a24173ef6559e46c67cc9b89e380'),
(926,'wiki-priority-short-20261202-v1','draft','11ea1433b862f602486b23a871413bd3','e3975730d88c098769b2621dcd5b3183'),
(930,'wiki-priority-short-20261202-v1','draft','94c3f54be105955fc2c4ef7fdf394e5d','85d7cb4f8c008a12124ac2482dbc68de'),
(933,'wiki-priority-short-20261202-v1','draft','b6a4c783217ecd2435a5ed27ce29f0e2','7787dfca05cc296edd27e4a860c95eb8'),
(937,'wiki-priority-short-20261202-v1','draft','ca86099b8e87fea5b7febc05211576d5','386849bba49999efb7e2790833b929c4'),
(940,'wiki-priority-short-20261202-v1','draft','12614ba080d48f920564719b1d441c4d','0cde4271cd2003b89edab060996637fd')
), checked AS MATERIALIZED (
 SELECT e.*,r.id AS actual_revision_id,r.status AS actual_status,r.tenant AS actual_tenant,
        md5(r.body_markdown) AS actual_source_md5,
        p.revision_id AS actual_proposal_id,p.review_state AS proposal_review_state,md5(p.proposed_body) AS actual_proposal_md5
 FROM expected e LEFT JOIN legal_wiki.wiki_revisions r ON r.id=e.revision_id
 LEFT JOIN legal_wiki.editorial_quality_proposals p ON p.revision_id=e.revision_id AND p.run_key=e.run_key
), qa AS (
 SELECT count(*)::int AS expected_sections,
 count(DISTINCT revision_id)::int AS unique_revision_ids,
 count(*) FILTER(WHERE actual_revision_id IS NOT NULL AND actual_proposal_id IS NOT NULL)::int AS resolved_both_texts,
 count(*) FILTER(WHERE source_md5=actual_source_md5)::int AS source_md5_equal,
 count(*) FILTER(WHERE prior_proposed_md5=actual_proposal_md5)::int AS proposal_md5_equal,
 count(*) FILTER(WHERE original_status=actual_status AND actual_tenant='demo')::int AS original_status_tenant_equal,
 count(*) FILTER(WHERE proposal_review_state='pending_review')::int AS pending_review_proposals,
 count(*) FILTER(WHERE run_key='wiki-deepening-20261202-v1')::int AS deepening_twelve,
 count(*) FILTER(WHERE run_key='wiki-priority-short-20261202-v1')::int AS draft_ten,
 md5(string_agg(revision_id::text||':'||source_md5||':'||prior_proposed_md5,'|' ORDER BY revision_id)) AS packet_provenance_fingerprint
 FROM checked
)
SELECT q.*, (SELECT count(*)::int FROM legal_wiki.lawyer_reviews) AS lawyer_reviews,
 (q.expected_sections=22 AND q.unique_revision_ids=22 AND q.resolved_both_texts=22
 AND q.source_md5_equal=22 AND q.proposal_md5_equal=22
 AND q.original_status_tenant_equal=22 AND q.pending_review_proposals=22
 AND q.deepening_twelve=12 AND q.draft_ten=10) AS passed_document_database_provenance
FROM qa q;