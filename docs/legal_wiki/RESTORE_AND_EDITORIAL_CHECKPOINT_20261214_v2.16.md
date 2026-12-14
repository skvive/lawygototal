# LAWYGO TOTAL 법률위키 v2.16 — 2026-12-14

## 검증된 출발점
- 이전 [v2.15 체크포인트](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261211_v2.15.md), SHA `33981ae0fccd83469858cda109fd812748386dab`에 대해 GitHub Actions **6/6 completed/success** 확인: Legal wiki pilot QA 2회, newsletter validation, local staging visual regression, edge-first performance, brand/PAN.
- 원본 `wiki_revisions=3,003`, 원본 통합 지문 `f2936c3acea9a46767dd9590e55a64bc`. 기존 제안 `editorial_quality_proposals=1,752`, 제안 없는 짧은 초안 `914`, 제안 없는 짧은 beta `0`.
- 기존 저장소 `skvive/lawygototal` 브랜치 `feature/legal-wiki-lw05-09`, Neon 프로젝트 `red-dream-20992254` 개발 `br-winter-bonus-a1s7vvon/legal_wiki`와 격리 `br-bitter-tooth-a1hgy4oj/lawygo_restore_full_20261202`, Drive `ChatGPT_Library` 대기열 v8 및 이전 매니페스트 v3.1 재사용. 새 repo/branch 불필요.

## 이번 세션의 실제 변경: 신규 미승인 별도 교정 후보 160건
| 배치 | GitHub SQL | 원문 개별 ID | INSERT 개발/격리 | 검증 |
|---|---|---|---|---|
| v27 | [147](../../migrations/legal_wiki/147_draft_short_editorial_proposals_20261214.sql) | 1797–1836 | 40 / 40 | [147+148 QA](../../scripts/legal_wiki/proposals_147_148_quality_qa_20261214.sql) |
| v28 | [148](../../migrations/legal_wiki/148_draft_short_editorial_proposals_20261214.sql) | 1837–1876 | 40 / 40 | 같은 QA |
| v29 | [149](../../migrations/legal_wiki/149_draft_short_editorial_proposals_20261214.sql) | 1877–1916 | 40 / 40 | [149+150 QA](../../scripts/legal_wiki/proposals_149_150_quality_qa_20261214.sql) |
| v30 | [150](../../migrations/legal_wiki/150_draft_short_editorial_proposals_20261214.sql) | 1917–1956 | 40 / 40 | 같은 QA |

- 각 기존 원문에 명시된 쟁점·증거·반론을 개별 검토 항목으로 확장하되, 새 법적 근거·판결·일수 등 **검증되지 않은 결론은 작성하지 않음**. 이는 **법률 검토 완료가 아닌 내부 미승인 편집 제안**.
- 모든 SQL은 `tenant='demo'`, `status='draft'`, `author_id='lw06-ai-draft'`, `length(original)<500`, 사전 고정 `md5(body_markdown)` 일치, 기존 제안 없음, 제안 700자 이상, `ON CONFLICT DO NOTHING`, `review_state='pending_review'` 조건. 원래 `wiki_revisions` 수정 없음.
- 실제 DB 개발/격리 환경 모두 배치별 QA **`passed_guardrails=true`**.

## 통합 160개 정합성
- [통합 읽기전용 QA](../../scripts/legal_wiki/proposals_147_150_consolidated_160_quality_qa_20261214.sql): 양 DB에서 **`passed_consolidated_guardrails=true`**.
- 각각 `rows_added=160`, `distinct_revisions=160`, `draft_rows=160`, `beta_rows=0`, `original_hash_matches=160`, `pending_demo=160`, `old_short_new_substantial=160`, `distinct_run_keys=4`, 제안 최소 본문 길이 `1207`자.
- 신규 제안 통합 지문 **`f063db9cc124677e317e694164fd653b`** 개발·격리 동일.
- 원문 3,003건, 원문 지문 **`f2936c3acea9a46767dd9590e55a64bc`** 불변.
- 교정 제안 누계 **1,752→1,912**, 제안 없는 짧은 초안 **914→754**, 제안 없는 짧은 beta **0 유지**. `lawyer_reviews=0`, `precedent_embeddings=0`, 원래 미검수 beta `770` 그대로. **제안 등록 수는 법률적 승인 수가 아님.**

## Google Drive 증분 백업
- [매니페스트 v3.2](https://docs.google.com/document/d/1kpahLJHzAuhOmygE0rqG3isBrzR4kq44GpCZooPkEv4/edit), 기존 [v3.1](https://docs.google.com/document/d/1bUwv6RBjMa3woaGfrYB8yeE2yq8s_vQ5E1N3guRZZlU/edit) 보존.
- SQL147~150 4개, 두 배치 QA 2개, 통합 QA 1개 **총 7개** Google Docs 원문 미러를 `ChatGPT_Library`에 신규 작성, **7/7** GitHub 본문 내용 일치·Google Drive 부모 폴더 검증. 누적 SQL·QA 대응 미러 **109+7=116개**. 기존 파일 삭제나 덮어쓰기 없음.
- [SQL147](https://docs.google.com/document/d/1YxsL9AciQYf6cQ5D0MFN2NmfTNFL--PHk8iVgcv7jLo/edit), [SQL148](https://docs.google.com/document/d/14gmnYlzgv1KITDQStm01mqo36a8sNZKTAaVyLX914iI/edit), [QA147+148](https://docs.google.com/document/d/1neEHfqU1d0Wt40rffPaIWDPSTKYKYknxDSpOXEWSmIM/edit).
- [SQL149](https://docs.google.com/document/d/1r2F2XAvvjFNwA396vvlVLzgNZgCnC66HliL89nnpLr4/edit), [SQL150](https://docs.google.com/document/d/1mYS0H5QfGO-Nqz6B0Sq1AtYRQBlDFxiN1f-ujVoWV_I/edit), [QA149+150](https://docs.google.com/document/d/1ZUI9yiAEIY2uyDGgavA3_YAHQFky2JPMqc-tq_JqTIs/edit), [QA consolidated](https://docs.google.com/document/d/1CmTm0QtHYCJs6IpnucW7Kd_FXpQgo2BQGjloZmilZsw/edit).

## 미완료 및 절대 보존
1. 이번 v2.16 최신 GitHub commit에 대한 6개 Actions 완료 여부를 다음 실측에서 확인하고 실제 실패한 작업만 수정.
2. 남은 제안 없는 500자 미만 `demo draft=754`건을 원문 개별화·증거/반론 검토·해시 고정 방식으로 80~160건씩 추가. 두 DB QA 및 Drive 백업.
3. [P2 22건 변호사 검수](./P2_22_ITEM_LEGAL_REVIEW_TRIAGE_20261210_v1.md), [통상임금 337](./PRIMARY_LAW_ORDINARY_WAGE_REV337_RECHECK_20261210_v1.md): 판결 원문 적용, 변호사 결재 및 자료 권리 검증 **BLOCKED**.
4. [독립 DR 검토](./INDEPENDENT_DR_READINESS_NONPROD_20261210_v1.md): 외부 PostgreSQL `pg_dump/pg_restore`, ACL·owner·extensions·애플리케이션 복원 테스트 **BLOCKED**. Neon 같은 프로젝트 내부 격리 분기는 독립 DR 아님.
5. GitHub `master`, Neon 운영 `br-dark-bread-a1utk6yw`, 원본 `wiki_revisions`, 운영 공개 및 라이선스 `kr-law-go.enabled=false`, `redistribution_allowed=false` 보호 유지. 이번 작업에서 해당 항목을 수정·게시·병합하지 않음.
