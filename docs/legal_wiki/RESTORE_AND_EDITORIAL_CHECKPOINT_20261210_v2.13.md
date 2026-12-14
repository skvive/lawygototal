# LAWYGO TOTAL 법률위키 v2.13 — 2026-12-10, 비공개 교정 제안 200건 + 미제안 짧은 베타 0건 검증

## 시작점 및 1차 CI
- 직전 [v2.12 체크포인트](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261210_v2.12.md), commit `cb9302225e951f959f19b02a62612d28099a5a8c`에서 GitHub Actions 6개 모두 `completed/success` **실제 실행별 API 재검증**: visual regression 48574477043, Legal wiki QA 48574477083·48574469197, brand/PAN 48574477209, newsletter 48574477185, edge-first 48574477191.
- 본 배치 시작 시 개발·격리 DB 원문 `3003`, 원문 지문 `f2936c3acea9a46767dd9590e55a64bc`, `editorial_quality_proposals=1232`, 기존 제안이 없는 짧은 베타 `100`·초안 `1334`.
- Google Drive ChatGPT_Library 기존 자료/queue-manager 스킬 및 작업대장 v5 확인 후 `feature/legal-wiki-lw05-09`에서만 추가 작업. 운영 branch `br-dark-bread-a1utk6yw`, `master`, 원문 등 변경 없음.

## 실행한 신규 200건: 세 배치
| 배치 | 원래 베타 source-pinned SQL | 원래 초안 source-pinned SQL | 읽기전용 QA |
| --- | --- | --- | --- |
| v16 | [133](../../migrations/legal_wiki/133_beta_short_editorial_proposals_20261210.sql) 40건 | [134](../../migrations/legal_wiki/134_draft_short_editorial_proposals_20261210.sql) 40건 | [133+134 QA](../../scripts/legal_wiki/proposals_133_134_quality_qa_20261210.sql) |
| v17 | [135](../../migrations/legal_wiki/135_beta_short_editorial_proposals_20261210.sql) 40건 | [136](../../migrations/legal_wiki/136_draft_short_editorial_proposals_20261210.sql) 40건 | [135+136 QA](../../scripts/legal_wiki/proposals_135_136_quality_qa_20261210.sql) |
| v18 | [137](../../migrations/legal_wiki/137_beta_short_editorial_proposals_20261210.sql) 20건 | [138](../../migrations/legal_wiki/138_draft_short_editorial_proposals_20261210.sql) 20건 | [137+138 QA](../../scripts/legal_wiki/proposals_137_138_quality_qa_20261210.sql) |

- 초안별 구체적인 법률관계·사실관계·입증원본과 예상 반론·관할/법령 적용시점에 관한 **내부 연구/편집 후보**만 생성.
- 각 SQL은 `tenant=demo`, 원래 `status`·`author_id`, 기존 `md5(body_markdown)`, `length(original)<500`, 기존 제안 없음 `NOT EXISTS`, 제안 700자 이상, `ON CONFLICT DO NOTHING` 및 `pending_review`로 제한. 신규 행만 `editorial_quality_proposals`에 INSERT, 기존 `wiki_revisions`·발행물 미수정.
- Neon 프로젝트 `red-dream-20992254` 개발 `br-winter-bonus-a1s7vvon/legal_wiki`, 격리 `br-bitter-tooth-a1hgy4oj/lawygo_restore_full_20261202` 각각 **실제 신규 200개 행** 삽입 및 배치별 rowID 대조.
- 각 배치 QA 개발/격리 모두 `passed_guardrails=true`. 마지막 v18은 `new_rows=40, beta_rows=20, draft_rows=20`, 제안 fingerprint `be3ee94d982f0593801808ea0837e821` 동일.

## 신규 200건 통합 이중 QA
- [통합 QA SQL](../../scripts/legal_wiki/proposals_133_138_consolidated_200_quality_qa_20261210.sql) 개발·격리 양쪽 모두 **`passed_consolidated_guardrails=true`**.
- `rows_added=200`, `distinct_revisions=200`, `beta_rows=100`, `draft_rows=100`, `original_hash_matches=200`, `pending_demo=200`, `old_short_new_substantial=200`, `distinct_run_keys=6`, 최소 후보 본문 **961자**.
- 전체 신규 후보 fingerprint **`e86937383435997db2989e34457447c6`** 양쪽 일치.
- 전체 원문 `3003`, 지문 **`f2936c3acea9a46767dd9590e55a64bc`** 불변. 총 교정제안 **1,232→1,432**.
- 원문 500자 미만, `tenant=demo`, 이미 후보가 없는 글: **베타 published 0건**, **초안 draft 1,234건**. **베타 전체 770건 검수 완료가 아니다**. `beta_published_revisions=770` 미검수 원상 유지, `lawyer_reviews=0`, 실 `precedent_embeddings=0`.

## Google Drive 정본 SQL 미러 v2.9
- [백업 매니페스트 v2.9](https://docs.google.com/document/d/1Nw6iwlDooBqS5AyNnBnTFm_-LbQoFX6ahunx1-qJ0vw/edit), 직전 [v2.8](https://docs.google.com/document/d/1-RTpC7JTsGCG76E1q-Yg0UYsDxat-bD8gnHZ4CvKaIw/edit) 보존. **SQL/QA 정본 대응 미러 누계 85+10=95개**.
- 이번 새 파일 **10개**: SQL 133·134·135·136·137·138 = 6개, 각 배치 QA 3개, 200건 통합 QA 1개.
- 10개 모두 GitHub 원본 텍스트와 Google Docs 본문의 개행/표시 차이를 정규화한 뒤 일치, 상위폴더가 `ChatGPT_Library` (`1uoHQA80zRWB89p0563VCuWIqbzX6c9vv`)임을 확인.
- 단 한 문서 [QA 137+138](https://docs.google.com/document/d/1dF051RwfDsfMTRKOYbqGz759IcYJhB_UxfCAIMmMIL8/edit)에서 생성 중 입력이 누락된 사실을 확인해 **기존 새 문서 자체에 내용 삽입 후 재검증**. 원본 삭제·중복 업로드 없음.
- [SQL133](https://docs.google.com/document/d/1mY9_-2ZojKO_NdIFntOlbr5AbqojPYqo1Wa6gvJceXE/edit), [SQL134](https://docs.google.com/document/d/14kDnwOlIfflK74xmLU7j1b9KztFy95CPjQeav47JFXo/edit), [QA133+134](https://docs.google.com/document/d/1WbnM5WAA41cpbaGHsQnbT1UL-s_Y-k1EBSOMKb8cc_E/edit).
- [SQL135](https://docs.google.com/document/d/1ZKBOnjk84GI4PF7HEjT5I9lXze-Y3_2ePLe5FUqq8P0/edit), [SQL136](https://docs.google.com/document/d/1UTo8BvEpTVBRH7Ox9IIPy0C9HBDmBrIHK97NCtAjfWw/edit), [QA135+136](https://docs.google.com/document/d/15QL3eLb7A8GeH_ILxtW3IvAr5FOiMo2RT3FZ0jvFgAc/edit).
- [SQL137](https://docs.google.com/document/d/14s7TvZ88G0oCZJvg9gnJwPqf7ty-qK8bsNM1jZRGVvs/edit), [SQL138](https://docs.google.com/document/d/1Mkx84q408bUyaoTOLZBwEh9IqinMuQMe1QQbnqW2QUk/edit), [QA 200건](https://docs.google.com/document/d/1ruFEpv1mKgi0imQmdRxf0G6LGg3xTIfKELmVtjKEatY/edit).

## 남은 대기열 및 차단
1. **이번 최신 체크포인트 CI 결과 확인**: GitHub Actions 6개 종료·실패 시 관련 워크플로 오류만 복구.
2. **원본 500자 미만 미제안 초안 1,234건**의 주제별 개별 보강, 개발·격리 DB QA 및 Google Drive 증분 미러 계속.
3. **P2 핵심 22건과 기타 법률 사건별 공식 법령·판례·변호사 검수 BLOCKED**: [P2 대기열](./P2_22_ITEM_LEGAL_REVIEW_TRIAGE_20261210_v1.md), 247·1363 조문/판례 적용 시점까지 전문 검수 필요.
4. **독립 외부 PostgreSQL 복원 BLOCKED**: 동일 Neon 프로젝트 내 격리 분기 검증은 외부 백업/DR이 아님. [독립 DR 준비현황](./INDEPENDENT_DR_READINESS_NONPROD_20261210_v1.md).
5. **운영 배포·공개 BLOCKED**: 법령·판례 재배포권, 법률 검수 및 보안·DR 승인 전까지 원문·운영 콘텐츠를 공개 발행하지 않음.

## 안전 선언
`kr-law-go.enabled=false`, `redistribution_allowed=false` 설정 변경 없음. `master` 병합·운영 Neon 쓰기·원문 수정·삭제·법률위키 공개 발행 **없음**. 통과된 QA는 **편집 후보의 데이터 정합성과 원문 보존**을 검증하며 법률 해석의 정확성·변호사 승인·독립 DR을 입증하지 않는다.
