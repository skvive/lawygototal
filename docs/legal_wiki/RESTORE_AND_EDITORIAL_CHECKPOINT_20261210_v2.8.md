# LAWYGO TOTAL 법률위키 v2.8 — 2026-12-10 (v7 신규 40건 교정안·원본 해시 보호)

## 이전 세션 복구
- [2026-12-09 v2.7](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261209_v2.7.md) 및 247/1363 [P2 서지 수준 검토](./P2_PRIMARY_LAW_TWO_TOPIC_RECHECK_20261209_v2.md) 이후 재개.
- 직전 커밋 `db6967f50672ea8eabe231665964a063416da6e0`의 GitHub Actions: website visual regression, brand/PAN, newsletter queue, edge regression, wiki pilot QA 2회 = **6/6 완료 성공**. 직전 데이터 3,003 originals / 632 proposals / 남은 2,034 확인 후 신규 진행.
- Google Drive [queue-manager 스킬](https://docs.google.com/document/d/14CsM6XMR9QjXCMeWcN3BNTS5letac_pu/edit) 및 [ChatGPT_Library](https://drive.google.com/drive/folders/1uoHQA80zRWB89p0563VCuWIqbzX6c9vv) 위치 재사용. 원본을 덮어쓰거나 삭제하지 않음.

## 이번 세션 실제 작업
| 구분 | GitHub 기준 SQL | 대상 | 개발 Neon / 격리 Neon 적용 |
| --- | --- | --- | --- |
| 20개 미검수 베타 | [115_beta_short_editorial_proposals_20261210.sql](../../migrations/legal_wiki/115_beta_short_editorial_proposals_20261210.sql) | 279–283,290–292,296–304,306–308 (쿼리 대상은 원문 SQL의 20개 ID 참조) | 각 신규 20행 INSERT |
| 20개 짧은 초안 | [116_draft_short_editorial_proposals_20261210.sql](../../migrations/legal_wiki/116_draft_short_editorial_proposals_20261210.sql) | 1071–1086,1088–1091 (1087은 기존 검토안이 있으므로 제외) | 각 신규 20행 INSERT |
| 읽기 전용 QA | [proposals_115_116_quality_qa_20261210.sql](../../scripts/legal_wiki/proposals_115_116_quality_qa_20261210.sql) | 원문 MD5·상태·행수·후보 길이·기준 지문·남은 건수 | 양측 `passed_guardrails=true` |

각 후보는 주어진 베타/초안 쟁점에서 **사실확인·필요 증거·예상 반론·공식 법령/판례의 사후 검수 범위**를 개별 작성하고, 기존 `wiki_revisions`에 본문을 덧씌우지 않고 별도 `editorial_quality_proposals`에 `pending_review`로만 추가. SQL의 `tenant=demo`, `author`, `status`, `md5`, `length<500`, `NOT EXISTS`, `ON CONFLICT DO NOTHING` 제약 유지.

### 검증 수치 (양쪽 동일)
- Neon 프로젝트: `red-dream-20992254`.
- 개발: `br-winter-bonus-a1s7vvon` / `legal_wiki`; 동일 Neon 프로젝트 내 격리: `br-bitter-tooth-a1hgy4oj` / `lawygo_restore_full_20261202`.
- QA 신규 40건: `new_rows=40`, `distinct_revisions=40`, `beta_rows=20`, `draft_rows=20`, `matching_original_hash=40`, `pending_demo=40`, `short_originals=40`, `substantial_proposals=40`, 최소 제안 본문 **752자**.
- 새 제안 fingerprint `608d3a7aebbd2f2323fa4308c151aefb` 개발/격리 동일.
- 원문 수 **3,003**, 원문 fingerprint `f2936c3acea9a46767dd9590e55a64bc` 불변. 제안 수 **632→672**, 기존 P1 amendment 120, sidecar 40, 원래 미승인 beta 770, 변호사 검토 0, 실제 판례 embedding 0.
- **교정안 없는 단문 1,994**: draft **1,614**, beta **380**.

## Google Drive 보존 완료
- [SQL 백업 매니페스트 v2.4](https://docs.google.com/document/d/1jiDe4pK_rkqsrZrTOA2uRwXG7uGsTbQPP10otO4WQdM/edit), 이전 [v2.3](https://docs.google.com/document/d/1THaL_DpIssZZQzIdRUosp0zDoqvEy_CTwSSvLVYq1tk/edit) 원본 유지.
- [SQL 115 전체 백업](https://docs.google.com/document/d/1g1o8FMwTjTDBnsO8_DclBUj_4U6A4JvOyc0tfe3vqZA/edit) (GitHub blob `c0674aa0c5e2de36f2bff27013d84ded4f352c78`).
- [SQL 116 전체 백업](https://docs.google.com/document/d/1VVfuw9QalA4Lym2wj32X2lf772nriNLeYCIi2awS7gk/edit) (GitHub blob `476c9d29b88eb338874e2f680bdb03dc328d6b83`).
- [QA 전체 백업](https://docs.google.com/document/d/1ukxYdmJInl4vmmQ1REqNaoIaLrIpoXPIbO47ouu4HwM/edit) (GitHub blob `9a68ed9f48a3210c0b11b16d1b8e1206a2afb0cf`).
- 신규 Docs 3/3 Google Docs 표시 문자열의 CRLF/연속 빈줄/마지막 개행 정규화 후 **GitHub source와 동일**; 3/3 상위 폴더 ChatGPT_Library 확인. SQL 미러 누계 기존 55 + 3 = **58개**. 배포 기준은 GitHub SQL.

## 다음 작업 큐
1. **CI_FINAL_VERIFICATION** — 이 체크포인트 커밋의 GitHub Actions 결과를 마지막으로 판별하고, 실패 항목 있으면 원인 확인. `PENDING` (커밋 이후).
2. **SHORT_EDITORIAL_NEXT** — 현재 단문 draft 1,614 / beta 380에서 아직 교정 제안 없는 다음 40건의 고유 품질 후보를 준비. `PENDING`.
3. **P2_LEGAL_SOURCE_REVIEW** — 기존 P2 22개 및 247·1363 개선안에 대해 *사건 당시* 시행법과 판례 직접성·후속 판례 확인, 변호사 승인 동선 마련. `BLOCKED: qualified legal review pending`.
4. **FULL_INDEPENDENT_PG_RESTORE** — 별도 PostgreSQL 인스턴스 `pg_dump`/`pg_restore`와 owner/roles/ACL/public/extensions/연동 검증. `BLOCKED: independent host and database permissions not established`.
5. **PUBLIC_RELEASE_GATE** — corpus 재배포 적법성·라이선스 및 법률검수·운영 보안 승인 뒤 별도 진행; 현재 `BLOCKED`.

## 안전·완료 제한
- `master` 병합·운영 Neon 쓰기·법률위키 공개 발행 **하지 않았다**. `kr-law-go.enabled=false`와 `redistribution_allowed=false` 유지(기존 설정을 조작하지 않음).
- 동일 클러스터의 두 Neon 브랜치가 일치하는 것은 *격리 검증*이지 독립 외부 DR을 입증하지 않음.
- 편집 제안의 문장 분량/해시 합격은 법률 문장의 정확성이나 변호사 승인과 무관하다. 법령·판례의 실제 사건적합성, 독립 권리 검증은 미완료.
