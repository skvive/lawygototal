# LAWYGO TOTAL 법률위키 v2.11 — 2026-12-10 대량 320개 비공개 교정 후보, P2 QA·DR 준비현황

## 재개·안전 기준
- [이전 v2.10](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261210_v2.10.md) SHA `3ede49f168c3f369d558f7c7a8bc62b30636eee6`의 GitHub Actions **6/6 completed/success** 확인 후 작업 재개.
- 출발 수치: 개발/격리 원본 3,003, 전체 editorial_quality_proposals 752, 기존 후보 없는 500자 미만 `draft=1574`, `beta=340` (총 1,914).
- 기존 GitHub `feature/legal-wiki-lw05-09` 및 Neon 개발/격리 분기만 수정. 원문·기존 후보·`master`·운영 Neon·콘텐츠 게시상태는 유지. 기존 Drive ChatGPT_Library와 렉시드 공통 queue-manager 스킬 재사용.

## 이번 턴 실제 구현 — 4개 배치, 총 320건
| 배치 | 베타 40 source-pinned SQL | 초안 40 source-pinned SQL | 읽기 전용 배치 QA |
| --- | --- | --- | --- |
| v10 | [121](../../migrations/legal_wiki/121_beta_short_editorial_proposals_20261210.sql) | [122](../../migrations/legal_wiki/122_draft_short_editorial_proposals_20261210.sql) | [QA](../../scripts/legal_wiki/proposals_121_122_quality_qa_20261210.sql) |
| v11 | [123](../../migrations/legal_wiki/123_beta_short_editorial_proposals_20261210.sql) | [124](../../migrations/legal_wiki/124_draft_short_editorial_proposals_20261210.sql) | [QA](../../scripts/legal_wiki/proposals_123_124_quality_qa_20261210.sql) |
| v12 | [125](../../migrations/legal_wiki/125_beta_short_editorial_proposals_20261210.sql) | [126](../../migrations/legal_wiki/126_draft_short_editorial_proposals_20261210.sql) | [QA](../../scripts/legal_wiki/proposals_125_126_quality_qa_20261210.sql) |
| v13 | [127](../../migrations/legal_wiki/127_beta_short_editorial_proposals_20261210.sql) | [128](../../migrations/legal_wiki/128_draft_short_editorial_proposals_20261210.sql) | [QA](../../scripts/legal_wiki/proposals_127_128_quality_qa_20261210.sql) |

- 소스 문서별 구체적인 쟁점과 증빙·예상 반론, 법령 적용 기준일 검토 질문을 덧붙인 **비공개 `pending_review` 교정 후보**를 작성했다. 법률적 정확성이나 공식 판결의 적용성을 인증하지 않는다.
- 각 SQL은 원문 `md5(body_markdown)`을 조회시점 값으로 고정하고 `tenant='demo'`, 적합한 `status`, 원 작성자, 단문 조건, 기존 proposal `NOT EXISTS`, `ON CONFLICT DO NOTHING`으로 중복과 원문 불일치를 차단한다.
- Neon project `red-dream-20992254`, 개발 `br-winter-bonus-a1s7vvon/legal_wiki`, 격리 `br-bitter-tooth-a1hgy4oj/lawygo_restore_full_20261202`. **각 DB에 실제 121~128의 8개 SQL을 순서대로 실행**: 베타 160 + 초안 160, 합계 신규 320행 / 각 배치 80행. 각 배치 QA **두 환경 모두 `passed_guardrails=true`**.

## 통합 QA — 320/320, 개발·격리 일치
- [121~128 통합 읽기 전용 SQL](../../scripts/legal_wiki/proposals_121_128_consolidated_320_quality_qa_20261210.sql) 개발/격리 모두 `passed_consolidated_guardrails=true`.
- `rows_added=320`, `distinct_revisions=320`, `beta_rows=160`, `draft_rows=160`, `original_hash_matches=320`, `pending_demo=320`, `old_short_new_substantial=320`, `distinct_run_keys=8`. 최소 제안문 **965자**.
- 신규 교정안 통합 fingerprint **`1f616a41b7fe358dbc5c4fb9d7e04be2`** 양쪽 일치.
- 전체 원문 수 3,003 유지. 전체 원문 fingerprint **`f2936c3acea9a46767dd9590e55a64bc`** 불변.
- 전체 비공개 교정 제안 **752→1,072**.
- 원본 중 *아직 별도 제안이 없는* 짧은 문서 **1,594** = 초안 **1,414** + 베타 **180**.
- 기존 미검수 원래 published beta 770; `lawyer_reviews=0`, 실 판례 `precedent_embeddings=0`. 후보 분량/일관성 QA는 **법률 전문 검수 완료 아님**.

## P2 22건 read-only 검수와 법률 검토 대기열
- [P2 22건 무수정 SQL QA](../../scripts/legal_wiki/p2_22_item_source_and_review_status_qa_20261210.sql) 개발/격리 모두 `passed_readonly_guardrails=true`.
- 기존 [P2 22 원문-교정 대조](https://docs.google.com/document/d/1hbR2HC4t3Ply2LbAEGWkUQXCbHSegcObS-aSnP0Fk_E/edit)에서 대상 ID 확인. `22/22` 원본 hash 일치, `22/22 pending_review`, 후보문 700자 미만 14, 최소 656자. P2 지문 **`728fb89604e712c63fa3de709d6a766e`** 두 환경 일치.
- [P2 22 법률검토 우선순위 등록부](./P2_22_ITEM_LEGAL_REVIEW_TRIAGE_20261210_v1.md). 최우선 1363(채무자회생법 제415조 **제3항** 상가건물임차인 준용) 및 247(대법원 2001다77697 주택과 2023다257600 상가 판례의 적용차이). 공식 출처 조문/판결의 서지 및 핵심 법리를 일부 확인했지만 **사건별 법령 적용·변호사 검수 미완료**, DB 후보 수정 및 게시 0.
- P2/실제 판례 심사에는 사건 연혁, 개정 법령, 재판사실과 반대·후속판례, 변호사 승인 필요. 337 통상임금 기존 연구도 동일한 법률검수 차단 유지.

## 독립 DR/보안 점검
- [비파괴 독립 PostgreSQL 복원 준비 점검](./INDEPENDENT_DR_READINESS_NONPROD_20261210_v1.md).
- Neon 프로젝트 분기 확인: 운영(default) `br-dark-bread-a1utk6yw`; 개발 `br-winter-bonus-a1s7vvon`은 운영 자식, 격리 `br-bitter-tooth-a1hgy4oj`은 개발 자식. **동일 클러스터·동일 프로젝트**.
- 읽기전용 조회에서 `list_snapshots` 프로젝트 스냅샷 **0**, 개발·격리의 자동 스냅샷 일정 **둘 다 빈 배열**. 개발·격리 PostgreSQL **18.7**, extensions `pg_stat_statements 1.12, plpgsql 1.0, vector 0.8.7`. 개발 스키마 tables37 / views6 / sequences19 / information_schema table privilege entries304.
- 독립 서버·별도 공급자 복구, `pg_dump/pg_restore`, owner·roles·ACL·`public`/extension 회귀와 애플리케이션 실제 복구 검증 **미완료**. 새 유료 리소스·스냅샷을 임의 생성하지 않음.

## Google Drive 증분 미러·체크포인트
- [SQL 증분 매니페스트 v2.7](https://docs.google.com/document/d/1T9TpBrI148jH040CDS1jxwPIiuFzEIcjQD7RilaoCNo/edit) — 이전 [v2.6](https://docs.google.com/document/d/1F15gGLkMIqBDFvF1-lBYLdRxd-BioPOQZ_VHCXj0TC4/edit) 보존.
- 이번 SQL 121~128 8개, 배치 QA 4개, 통합 QA 1개, P2 QA 1개 = **14개 신규 GitHub 소스 미러**. 14개 모두 GitHub 정본과 Google Docs 텍스트가 표시 개행 정규화 후 일치, 부모 폴더 **ChatGPT_Library** 확인. SQL 원본 미러 누계 **64+14=78개**.
- [P2 법률검토 대기열 Google Doc](https://docs.google.com/document/d/1bdOL6JpY7xEewVdvOBKMRPrLV7sWpqDF9iVg4ze75cM/edit), [DR 준비 기록 Google Doc](https://docs.google.com/document/d/1jAfZGboFHzy9y0EQvhvbeE49htAa5hSq_NpV5dW1ruU/edit) 역시 GitHub 원본과 일치, 부모 폴더 검증. 이전 Drive 파일 삭제·수정 없음.

## 다음 작업 대기열
1. **CI 최신 체크포인트 검증:** 이 커밋의 GitHub Actions 6개가 종료됐는지 확인 후 오류가 있으면 해당 워크플로만 복구.
2. **단문 후속 확장:** beta 180 / draft 1,414 중 기존 후보 없는 다음 문서에 대해 문서별 개별화·source-pinned 신규 `pending_review` 후보, 이중 DB QA 및 Drive SQL 미러.
3. **P2 22 법률 전문 검토:** 필요 법령 원문·판례와 사건시점·대항요건을 실제 법률 전문가가 승인하기 전까지 **BLOCKED**.
4. **독립 PostgreSQL DR:** 별도 저장 장소/권한·실제 pg_dump/pg_restore와 roles/ACL/extensions/앱 회귀까지 **BLOCKED**.
5. **공개 발행·운영 승격:** 재배포 권한·법률정확성·독립 DR·보안 승인 전 **BLOCKED**.

## 선언
`master` 병합·운영 Neon 쓰기·기존 원문 삭제/변경·법률위키 신규 공개발행·법령 권리 플래그 변경 **없음**. `kr-law-go.enabled=false`, `redistribution_allowed=false`인 기존 게이트를 조작하지 않는다. 검증된 것은 **개발 데이터 정합성과 비공개 편집후보**이며, 법률 검수 및 독립 DR은 보류한다.
