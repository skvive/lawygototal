-- Review-only editorial proposals and public source observations. Never alter original revisions or source approvals.
WITH v(a,b,title,body) AS (VALUES (1363,1776,'도산절차 중 임대차보증금 반환채권의 귀속·공제 및 지급권한','> AI 통합 편집 제안 · 공식 원문 및 변호사 미검수. 원문 수정 또는 발행 금지.

## 핵심 쟁점
임차인의 회생·파산 절차 유형, 개시일, 임대차 종료일, 목적물 인도일과 보증금 반환채권의 귀속을 시간순으로 구분한다. 임대료 연체·원상회복비 공제 주장과 반환청구권의 채권 분류는 각각 검토한다.
## 증거 및 입증계획
임대차계약 및 변경약정, 보증금 납입증명, 개시결정과 관리인·관재인 권한 자료, 종료 통지 및 인도증빙, 공제항목 정산서, 지급 지시를 확보한다.
## 예상 항변
계약 존속, 미납 임대료 및 원상복구비 공제, 상계 제한 여부, 지급권한 변경. 공제와 상계를 구분하고 상대방 주장별 증거를 대응한다.
## 실무 대응
계약 종료·인도·도산 개시일별 대조표를 작성하고 반환잔액 및 권리자를 구분한다. 절차 유형과 법원 결정에 따른 지급 승인 필요성을 조사한다. 채권 분류와 지급의 적법성은 공식 원문 검토 전 확정하지 않는다.

## 검증 대기
공식 법령·판례 원문, 적용시점, 예외, 입증책임 및 구제절차 확인. 양 원문 및 기존 발행 상태 보존.'),
(1264,1957,'개인회생 중 부양가족·필수 생활비 변동과 변제계획 변경 검토','> AI 통합 편집 제안 · 공식 원문 및 변호사 미검수. 원문 수정 또는 발행 금지.

## 핵심 쟁점
인가된 변제계획의 기초 소득·지출, 부양가족 변화의 시점과 지속성, 실제 부양비 지출을 구분한다. 일시적 지출 증가와 지속적인 생활 여건 변화는 별도로 검토한다.
## 증거 및 입증계획
기존 변제계획 및 인가결정, 변경 전후 급여·소득자료, 가족관계 및 실제 부양관계 자료, 주거·의료 등 필수 지출 증빙, 변경 신청서와 법원 회신을 확보한다.
## 예상 항변
실제 부양관계 부존재, 기존 생계비에 반영된 항목, 일시적 지출, 소득 회복·증가. 동일 비용의 중복 산입 여부와 지출 지속성을 확인한다.
## 실무 대응
기존 계획과 현재 월평균 소득·필수지출·가용재원을 항목별로 대조한다. 부양관계의 변동일과 증빙을 기록하고 변제계획 변경 가능성과 절차를 조사한다. 변경 결정 전 임의로 납부를 줄일 수 있다고 단정하지 않는다.

## 검증 대기
공식 법령·판례 원문, 적용시점, 예외, 입증책임 및 구제절차 확인. 양 원문 및 기존 발행 상태 보존.')) INSERT INTO legal_wiki.duplicate_merge_proposals(run_key,topic_a,topic_b,source_revision_a,source_revision_b,source_hash_a,source_hash_b,proposed_title,proposed_body,review_state) SELECT c.run_key,c.topic_a,c.topic_b,c.revision_a,c.revision_b,c.body_hash_a,c.body_hash_b,v.title,v.body,'pending_review' FROM v JOIN legal_wiki.duplicate_screen_candidates c ON c.topic_a=v.a AND c.topic_b=v.b AND c.run_key='wiki-dedup-20261201-v1' JOIN legal_wiki.wiki_revisions a ON a.id=c.revision_a AND md5(a.body_markdown)=c.body_hash_a JOIN legal_wiki.wiki_revisions b ON b.id=c.revision_b AND md5(b.body_markdown)=c.body_hash_b ON CONFLICT DO NOTHING;

CREATE TABLE IF NOT EXISTS legal_wiki.editorial_quality_proposals(run_key text NOT NULL, revision_id bigint NOT NULL REFERENCES legal_wiki.wiki_revisions(id), source_hash text NOT NULL, proposed_body text NOT NULL, short_body boolean NOT NULL, review_state text NOT NULL DEFAULT 'pending_review' CHECK(review_state='pending_review'), created_at timestamptz NOT NULL DEFAULT now(), PRIMARY KEY(run_key,revision_id));

WITH active AS (SELECT r.id,r.body_markdown,regexp_match(r.body_markdown,'## 증거 및 입증계획\s*([^,\n]+), ([^,\n]+), ([^.\n]+)\.') AS e FROM legal_wiki.wiki_revisions r WHERE r.tenant='demo' AND r.status='draft' AND r.author_id='lw06-ai-draft'), edits AS (SELECT id,body_markdown,CASE WHEN e IS NOT NULL AND body_markdown LIKE '%## 실무 대응%' AND body_markdown LIKE '%사건일 및 대상별로 대조하고%처리결과를 확인한다.%' THEN regexp_replace(body_markdown,'(## 실무 대응\s*)[^\n]+?사건일 및 대상별로 대조하고[^\n]+?처리결과를 확인한다\.','\1자료 1('||e[1]||') 및 자료 2('||e[2]||')에서 사건일과 대상을 비교한다. 자료 3('||e[3]||')에서 실제 처리 결과를 확인한다.') ELSE body_markdown END AS revised FROM active) INSERT INTO legal_wiki.editorial_quality_proposals(run_key,revision_id,source_hash,proposed_body,short_body) SELECT 'wiki-quality-20261202-v1',id,md5(body_markdown),revised,length(body_markdown)<500 FROM edits WHERE revised<>body_markdown ON CONFLICT DO NOTHING;

INSERT INTO legal_wiki.public_source_observations(tenant,label,kind,source_url,observed_date,displayed_effective_or_decision_date,displayed_identifier,observation,suggested_job_id,review_state) SELECT 'demo',v.label,'statute',v.url,DATE '2026-12-02',v.eff::date,v.ident,'공식 검색 결과에서 법령 본문 페이지 및 표시 시행본 링크 확인; 인증된 XML 및 최신 시행본 미검증.',v.job,'pending_review' FROM (VALUES ('스토킹범죄의 처벌 등에 관한 법률','https://www.law.go.kr/LSW/lsInfoP.do?ancNo=21998&ancYd=20260929&efYd=20261002&lsiSeq=289995','2026-10-02','21998',8),('외국인투자 촉진법','https://www.law.go.kr/LSW/lsInfoR.do?ancYnChk=0&chrClsCd=010202&efYd=20260102&lsiSeq=276565','2026-01-02','lsiSeq:276565',6),('행정기본법','https://www.law.go.kr/LSW/lsInfoP.do?ancYnChk=0&chrClsCd=010202&efYd=20260319&lsiSeq=269955','2026-03-19','lsiSeq:269955',15)) v(label,url,eff,ident,job) WHERE NOT EXISTS(SELECT 1 FROM legal_wiki.public_source_observations o WHERE o.tenant='demo' AND o.label=v.label AND o.source_url=v.url) ON CONFLICT DO NOTHING;
