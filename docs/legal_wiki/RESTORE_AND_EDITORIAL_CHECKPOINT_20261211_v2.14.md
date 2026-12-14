# LAWYGO TOTAL 법률위키 v2.14 — 2026-12-11, 미승인 초안 160건 이중 QA·Drive 백업

## 재개 기준과 직전 CI
- [v2.13](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261210_v2.13.md) commit `b182630f2b19c70a11c5538a504aaeeecb972f43`의 GitHub Actions **6/6 completed/success** 확인: legal wiki pilot QA 2회, website visual regression, brand/PAN discovery, newsletter validation, edge-first regression.
- 출발 DB 수치: original `wiki_revisions=3003`, source fingerprint `f2936c3acea9a46767dd9590e55a64bc`; `editorial_quality_proposals=1432`; 제안 없는 500자 미만 `draft=1234` / `published beta=0`.
- Google Drive ChatGPT_Library 기존 백업·대기열 및 shared queue-manager skill 확인, 새 소스는 GitHub `feature/legal-wiki-lw05-09` 기능 브랜치에서만 작성.

## 이번 실제 처리: 초안에 대해서만 160개 개별 미승인 편집 후보
| 배치 | GitHub 신규 원본 SQL | 실제 INSERT | 읽기전용 QA |
| --- | --- | --- | --- |
| v19 | [139](../../migrations/legal_wiki/139_draft_short_editorial_proposals_20261211.sql) | 1476–1515, 40개 | [139+140 QA](../../scripts/legal_wiki/proposals_139_140_quality_qa_20261211.sql) |
| v20 | [140](../../migrations/legal_wiki/140_draft_short_editorial_proposals_20261211.sql) | 1516–1555, 40개 | 동일 배치 QA |
| v21 | [141](../../migrations/legal_wiki/141_draft_short_editorial_proposals_20261211.sql) | 1556–1595, 40개 | [141+142 QA](../../scripts/legal_wiki/proposals_141_142_quality_qa_20261211.sql) |
| v22 | [142](../../migrations/legal_wiki/142_draft_short_editorial_proposals_20261211.sql) | 1596–1635, 40개 | 동일 배치 QA |

- 각 제안은 원본 문서별 주제·쟁점·증빙·상대방 반론과 직접 연결한 **미검수 편집 보강안**. 실제 법령·판례의 사건별 적용과 변호사 승인, 법률적 타당성이 검증됐다는 뜻이 아니다.
- SQL은 `tenant='demo'`, `status='draft'`, `author_id='lw06-ai-draft'`, `length(body_markdown)<500`, 문서별 `md5(body_markdown)` 소스 고정, 기존 `editorial_quality_proposals` NOT EXISTS, proposed >=700, `ON CONFLICT DO NOTHING`, `review_state='pending_review'`만 허용. 원래 `wiki_revisions` 본문 미수정.
- Neon 프로젝트 `red-dream-20992254`: 개발 `br-winter-bonus-a1s7vvon/legal_wiki`, 격리 `br-bitter-tooth-a1hgy4oj/lawygo_restore_full_20261202`. 두 환경 모두 139~142 **각 40건, 총 160건 실제 INSERT**. 두 개 80행 QA 각각 `passed_guardrails=true`.

## 통합 데이터 정합성 확인
- [139~142 통합 160건 QA](../../scripts/legal_wiki/proposals_139_142_consolidated_160_quality_qa_20261211.sql)를 개발/격리 **양측에서 실제 실행, `passed_consolidated_guardrails=true`**.
- 신규 160행/중복 없는 160개 원문 ID, draft160, beta0, 원문 해시 일치160, `pending_review`160, 500자 미만 원본160, 제안본문 700자 이상160, run key 4개, 최소 제안본문 910자.
- 신규 제안 통합 fingerprint **`af4534a27104a6922eaf945e7b265916`** 두 환경 동일.
- 전체 원문 3,003행, 전체 원문 fingerprint **`f2936c3acea9a46767dd9590e55a64bc`** 불변.
- 미승인 별도 제안 누계 **1,432→1,592**, 500자 미만이고 기존 제안이 없는 demo draft **1,234→1,074**, demo published beta **0 유지**.
- 등록된 `lawyer_reviews=0`, 실제 `precedent_embeddings=0`, 원래 미검수 published beta는 여전히 `770`. '베타 짧은 글 미제안 0'은 베타 770건 법률검토 완료 의미가 아니다.

## Google Drive 원본 보존·백업
- [SQL·QA 백업 매니페스트 v3.0](https://docs.google.com/document/d/1qIFUQBetbK2lwuRNkNcVxdJTy_ZFrgBPpg2Ahl490B4/edit): 이전 [v2.9](https://docs.google.com/document/d/1Nw6iwlDooBqS5AyNnBnTFm_-LbQoFX6ahunx1-qJ0vw/edit) 유지.
- Google Drive `ChatGPT_Library` 상위폴더에 이번 **7개 신규 SQL/QA 원문 미러**(SQL139~142 네 개, 배치 QA 두 개, 통합QA 한 개) 생성. **7/7** GitHub 원본과 텍스트 개행 정규화 후 일치, **7/7** 부모 폴더 확인. 누적 SQL/QA 정본 대응 미러 **95+7=102개**. 이전 백업 삭제·수정 없음.
- [SQL139](https://docs.google.com/document/d/1VB5zZvpOGtKLYm2x0dQIdYqA2pMWtTbw3WKYZMSY1Vw/edit), [SQL140](https://docs.google.com/document/d/1vQMQe1z1mA7QD5TTqVldcY6Jr9r3WgDC2a0-U0V3MZQ/edit), [QA139+140](https://docs.google.com/document/d/1zfqepNd0-NygkOt8qPPRbXOMUkOYE8vq3qfw8EJZyDc/edit).
- [SQL141](https://docs.google.com/document/d/1lNYII-ZQjYWHbpzXIWwcpC4IU5mZslR6mRyZsnpq6mw/edit), [SQL142](https://docs.google.com/document/d/1m3gYzvm6cHcyvBFrXCR2vi74OAVM55aABYSQOPmCdLk/edit), [QA141+142](https://docs.google.com/document/d/1zj5vLfEwn47RsJEyXSHB-EEggXBPe1FWQU6DoroiGJ8/edit), [통합 QA](https://docs.google.com/document/d/1MuA1egb61qoJjWCNXWBXG9MNO4G970cn8G_De6hpB5g/edit).

## 다음 순차 작업
1. 본 체크포인트 새 GitHub Actions 6개 완료 여부와 오류 여부 재검증; **실패한 실행만** 로그에 따라 수정.
2. 남은 짧은 미제안 draft 1,074개를 다음 80~160건씩 건별 편집 후보로 이어서 작성, 개발·격리 QA, Drive 백업.
3. [P2 핵심 22건](./P2_22_ITEM_LEGAL_REVIEW_TRIAGE_20261210_v1.md)과 통상임금 337 등 실제 법률 적용·변호사 검수 **BLOCKED**.
4. [독립 PostgreSQL DR](./INDEPENDENT_DR_READINESS_NONPROD_20261210_v1.md) `pg_dump/pg_restore`, owner/roles/ACL/`public`/extensions, 실제 앱 복원 테스트 **BLOCKED**. 동일 Neon 프로젝트 내부 두 분기 일치는 독립 DR 증명이 아님.
5. 법령·판결 원문 재배포 허락·전문가 승인·DR/보안 승인 전 운영 배포·공개금지.

## 운영 안전
- 생산 Neon default `br-dark-bread-a1utk6yw`, GitHub `master`, 기존 `wiki_revisions`, 기존 파일 및 미승인 제안 상태/변호사 검수 결과 **변경 없음**.
- `kr-law-go.enabled=false`, `redistribution_allowed=false`의 기존 발행 차단 설정 변경 없음. 검증 결과는 *정합성*의 증거이며 **법률 정확성·전문가 승인·독립 DR이 아니다**.
