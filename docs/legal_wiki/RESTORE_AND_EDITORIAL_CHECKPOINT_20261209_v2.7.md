# LAWYGO TOTAL 법률위키 v2.7 — 2026-12-09 후속 40건 소스 해시 보존 교정 및 이중 스키마 검증

## 이전 작업 복구와 CI
- 선행 체크포인트 [v2.6](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261209_v2.6.md), 커밋 `8b66ad3166a4d00677f8778ad6c9721bbca1d0ac`의 GitHub Actions 6개(5종 워크플로 + wiki QA 별도 실행)는 모두 **completed/success**로 확인했다.
- 기존 `feature/legal-wiki-lw05-09`에 이어서 적용했으며 `master` 또는 운영 Neon 브랜치에는 쓰지 않았다. 법률 원문·게시 상태·승인 상태 변경 없음.
- Google Drive `렉시드개발자료/공통개발스킬/queue-manager/SKILL.md` 및 기존 [ChatGPT_Library](https://drive.google.com/drive/folders/1uoHQA80zRWB89p0563VCuWIqbzX6c9vv) 보관 위치 확인. 기존 파일 덮어쓰기·삭제 금지 유지.

## 신규 파일 / 증분 작업
| 목적 | GitHub 기준 파일 | 대상과 작성 내용 | 실제 입력 |
| --- | --- | --- | --- |
| 베타 20개 | [113_beta_short_editorial_proposals_20261209.sql](../../migrations/legal_wiki/113_beta_short_editorial_proposals_20261209.sql) | 248,249,251–259,261–265,268–270,278 (실제 목록은 SQL 참고). 각 사안별 사실·증거·반론·법령 검수 체크리스트 | 개발 20 / 격리 20 |
| 초안 20개 | [114_draft_short_editorial_proposals_20261209.sql](../../migrations/legal_wiki/114_draft_short_editorial_proposals_20261209.sql) | 1051–1070. 소송절차·증거·근로·저작권·개인정보 등 개별 쟁점에 맞춘 검토 후보 | 개발 20 / 격리 20 |
| 읽기 전용 검증 | [proposals_113_114_quality_qa_20261209.sql](../../scripts/legal_wiki/proposals_113_114_quality_qa_20261209.sql) | 원문 MD5/상태/중복/교정 분량/본문 digest 검증 | 양쪽 모두 `passed_guardrails=true` |

### 실제 Neon 재현 검증
- 프로젝트 `red-dream-20992254`; 개발 `br-winter-bonus-a1s7vvon` schema `legal_wiki`, 동일 Neon 클러스터 격리 브랜치 `br-bitter-tooth-a1hgy4oj` schema `lawygo_restore_full_20261202`.
- 각 스키마에서 GitHub 원본 SQL 113과 114를 각각 20행 INSERT. 존재하는 교정 후보가 있는 247·250·260·266·267 등 번호는 쿼리로 제외; 원문 hash·author·status·tenant·길이·`NOT EXISTS` 조건과 `ON CONFLICT DO NOTHING`으로 신규 교정만 등록했다.
- QA 반환: `new_rows=40, distinct_revisions=40, beta_rows=20, draft_rows=20, matching_original_hash=40, pending_demo=40, short_originals=40, substantial_proposals=40, minimum_proposed_chars=736`. 개발·격리 동일 `new_proposal_fingerprint=83220e9756a7ee2c14b1562a02b4e7f6`.
- `wiki_revisions=3003` 및 원문 지문 `f2936c3acea9a46767dd9590e55a64bc` 유지. 제안 건수 `592 → 632`, P1 amendments `120`, audit sidecar `40`, 검증되지 않은 원래 베타 `770`, 변호사 검토 `0`, 실제 판례 임베딩 `0`.
- 단문 원문(500자 미만) 중 교정 제안 없는 자료: 초안 **1,634**, 베타 **400** = **2,034**. 새 제안은 원문을 직접 수정하지 않고 `pending_review` 테이블에 따로 입력됐다.

## Google Drive 변경사항
- 기존 52종 SQL 원문 미러 보존 후 신규 3종 추가, 55개. 최신 [SQL 증분 매니페스트 v2.3](https://docs.google.com/document/d/1THaL_DpIssZZQzIdRUosp0zDoqvEy_CTwSSvLVYq1tk/edit) (부모 ChatGPT_Library 확인).
- [SQL 113 전체 백업](https://docs.google.com/document/d/1ZS1uDK_P6FcqDuRC74GvV7jSIhBsHw45J5p00RY3JkQ/edit) / Git blob `74fa4be7cf1388ff65fc819651470b4db8bb844b`.
- [SQL 114 전체 백업](https://docs.google.com/document/d/1npYR_9Xt-iNo6gqo8VZ8RotQ5XiYXCKGvtdEdX6_m_Q/edit) / Git blob `1ec8d03a6e0f644a98bf4dbd9f43bb5b957c53a2`.
- [QA 전체 백업](https://docs.google.com/document/d/1XH_a12kOga1Wg93TZ7MRqDrHitOW7gOk75moEZlXrBI/edit) / Git blob `81faf021c29907cff23b94a796b3685b1f8b5744`.
- 3종 모두 원문을 fetch하고 Google Docs 표시 서식(CRLF·연속 빈줄·최종 개행) 정규화 후 GitHub 기준본과 3/3 동일; 3/3 올바른 부모 폴더 확인. 실행 기준은 GitHub 소스 SQL.

## 미완료 작업 / 다음 우선순위
1. GitHub CI에서 이번 113/114/QA 및 체크포인트 커밋의 결과 확인; 실패 원인 시 코드 수정. 자동 테스트는 실제 법령 검수·변호사 승인 증거가 아님.
2. 다음 베타 및 초안에서 기존 검토 후보가 없는 자료만 선택해 개별 사실·증거·반론 교정 확대. 원본 3,003행과 승인 상태 불변 유지.
3. P2 22개의 실제 공식 법령 적용시점·법원 판결 원문·반대 판례 점검, 247/1363 보완안 검토와 변호사 승인 절차 구축. 미승인 제안의 자동 발행 금지.
4. `kr-law-go.enabled=false`, `redistribution_allowed=false` 유지: 법령/판례 대량 복제·재배포·실제 임베딩 권리 검증 전 운영 반영 금지.
5. 독립 서버 PostgreSQL `pg_dump/pg_restore` role/owner/ACL/public/extension/연동 동작의 완전 복원 검증은 아직 미실행. 동일 Neon 클러스터 브랜치 비교를 독립 DR로 표시하면 안 됨.
