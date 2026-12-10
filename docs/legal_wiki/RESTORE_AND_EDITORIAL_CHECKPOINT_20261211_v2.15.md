# LAWYGO TOTAL 법률위키 v2.15 — 2026-12-11, 내부 미승인 교정안 160건 이중 검증·Drive 미러

## 재개 전 베이스라인·CI
- 이전 [v2.14](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261211_v2.14.md) commit `12678e63eaea1b26c61a1c33ea99ae78c1db5384`의 GitHub Actions **6/6 completed/success** 확인(legal wiki pilot QA 2회, website visual regression, edge-first, brand/PAN, newsletter).
- Neon 원본 `wiki_revisions=3003`, 원문 통합 MD5 fingerprint `f2936c3acea9a46767dd9590e55a64bc`. 교정 후보 `editorial_quality_proposals=1592`, 신규 제안 없는 500자 미만 `draft=1074`, `published beta=0` 확인. 개발·격리 동일.
- Drive `ChatGPT_Library` 기존 백업과 common queue-manager skill 및 [대기열 v7](https://docs.google.com/document/d/1Blx315uTsgCTBN6fHdodlzfWTS1VQqFdx33xDftDF2M/edit) 재사용. 기존 파일·브랜치·운영 데이터 보존.

## 신규 비공개 편집안 160건 실제 실행
| 배치 | GitHub 원본 SQL | 원문 revision ID/실제 양 환경 INSERT | 배치 QA |
|---|---|---|---|
| v23 | [143](../../migrations/legal_wiki/143_draft_short_editorial_proposals_20261211.sql) | 1636–1675 / 40 | [143+144 QA](../../scripts/legal_wiki/proposals_143_144_quality_qa_20261211.sql) |
| v24 | [144](../../migrations/legal_wiki/144_draft_short_editorial_proposals_20261211.sql) | 1676–1715 / 40 | 동일 |
| v25 | [145](../../migrations/legal_wiki/145_draft_short_editorial_proposals_20261211.sql) | 1716–1755 / 40 | [145+146 QA](../../scripts/legal_wiki/proposals_145_146_quality_qa_20261211.sql) |
| v26 | [146](../../migrations/legal_wiki/146_draft_short_editorial_proposals_20261211.sql) | 1756–1796 중 P2 원문 1779 제외 / 40 | 동일 |

- 법률관계·시점·증거·상대방 반론과 공식 출처 확인 지시를 **각 원문 주제에 따라 별도 작성**. 사건별 법리·실제 판결 검증이나 변호사 승인을 완료했다는 의미가 아님.
- 각 SQL은 `tenant=demo`, 원래 작성자 `lw06-ai-draft`·상태 `draft`, `length(body_markdown)<500`, 해당 원문 `md5(body_markdown)` 고정, 기존 제안 부재 `NOT EXISTS`, 새 제안 700자 이상, `ON CONFLICT DO NOTHING`, 상태 `pending_review` 제약. 원래 `wiki_revisions` 본문을 **UPDATE하지 않음**.
- Neon project `red-dream-20992254` development `br-winter-bonus-a1s7vvon/legal_wiki` 및 isolation `br-bitter-tooth-a1hgy4oj/lawygo_restore_full_20261202` 양쪽에 각 SQL마다 **40행 실제 INSERT**. 양측 동일 원문 ID 집합.

## 배치 및 통합 QA (각 환경 실제 SQL 실행)
- 143+144, 145+146 배치별 SQL QA는 양 환경 모두 `passed_guardrails=true`.
- [143-146 통합 read-only 160건 QA](../../scripts/legal_wiki/proposals_143_146_consolidated_160_quality_qa_20261211.sql) 개발/격리 양측 `passed_consolidated_guardrails=true`.
- 양 환경 동일: `rows_added=160`, `distinct_revisions=160`, `draft_rows=160`, `beta_rows=0`, `original_hash_matches=160`, `pending_demo=160`, `old_short_new_substantial=160`, `distinct_run_keys=4`, 최소 제안 길이 **920자**.
- 신규 제안 통합 fingerprint **`895a901749fd7adab77b4549ee49cfd5`** 일치.
- 원문 3,003건·fingerprint **`f2936c3acea9a46767dd9590e55a64bc`** 변경 없음.
- 전체 교정안 **1592→1752**, 제안 없는 짧은 원문 **draft 1074→914**, beta **0 유지**.
- 기존 `beta_published_revisions=770` 원래 미검수 글은 그대로, `lawyer_reviews=0`, `precedent_embeddings=0`. 이 검증은 데이터 보존·교정제안 상태만 증명하며 **법률적 정확성 승인 아님**.

## Drive 직접 백업
- [SQL/QA Google Drive 매니페스트 v3.1](https://docs.google.com/document/d/1bUwv6RBjMa3woaGfrYB8yeE2yq8s_vQ5E1N3guRZZlU/edit), 이전 [v3.0](https://docs.google.com/document/d/1qIFUQBetbK2lwuRNkNcVxdJTy_ZFrgBPpg2Ahl490B4/edit) 보존.
- 신규 7개 원문 미러: SQL143·144·145·146, QA143+144·145+146, 통합160 QA. 모두 GitHub 본문과 **개행 정규화 후 텍스트 정확 일치** + Google Drive 부모 폴더 `ChatGPT_Library/1uoHQA80zRWB89p0563VCuWIqbzX6c9vv` 확인.
- 누적 SQL/QA 원본 대응 미러 **102+7=109개**. 기존 드라이브 파일 덮어쓰기·삭제 없음.
- [SQL143](https://docs.google.com/document/d/1SPCywb97FcCakEKRLxAbzTpDGhpUd-_b5BaURrUwT54/edit) / [SQL144](https://docs.google.com/document/d/15mHww7Jtv0SzVz-KhkF7ei1CSHNJNYyH5SU5-3S0ius/edit) / [QA143+144](https://docs.google.com/document/d/1gcSejivKB6y12EVtXwyAtgRXyOaq-saCSKHMwf4-wJU/edit).
- [SQL145](https://docs.google.com/document/d/1NKzjQakZdS323d80p45lg_NpIiyvHvpJcLytsUBdJpk/edit) / [SQL146](https://docs.google.com/document/d/1sEy1GApt9-Zw5vhQG6YPUEgTLrb0zHv7RWMeN6NBxQY/edit) / [QA145+146](https://docs.google.com/document/d/1HA80z_AOb8VG1TbOWPiWtSPzQeqSyUbLq0cJAQ03iHc/edit) / [통합 QA](https://docs.google.com/document/d/1ZRytFwiXd-nLUFITLbLNfbnPTLV-vo6aBGX_dC2I8e0/edit).

## 다음 순차 대기열
1. 이번 최신 v2.15 SHA의 GitHub Actions 6개 실제 종료/성공·실패 로그 재확인. 새 CI 결과가 나오기 전 성공으로 기록하지 않음.
2. 미교정 원문 500자 미만 draft **914건**의 문서별 추가 제안(다음 80~160건), 중복 차단·Neon 양 환경 QA·Drive 정본 미러.
3. [P2 핵심 22건 법률·변호사 검수](./P2_22_ITEM_LEGAL_REVIEW_TRIAGE_20261210_v1.md) 및 통상임금 337의 최신 법률 직접성 검증 **BLOCKED**. P2 1779는 이번 배치 자동 보강 제외.
4. [외부 독립 PostgreSQL DR](./INDEPENDENT_DR_READINESS_NONPROD_20261210_v1.md) 별도 서버 pg_dump/pg_restore, roles/ACL/extensions/앱 복구와 저작물 권한 승인 **BLOCKED**. 현재 Neon 개발·격리는 같은 프로젝트 분기라 독립 DR 아님.
5. 법률 전문가의 개별 검증·권리 및 보안·DR 승인이 있기 전 `master` 병합, Neon 생산 변경, 법률위키 공개 발행 **BLOCKED**.

## 운영 보호
- GitHub `master`, 운영 Neon default `br-dark-bread-a1utk6yw`, 기존 원문·승인상태, `kr-law-go.enabled=false`, `redistribution_allowed=false`의 권리 게이트에 **쓰기·변경 없음**.
