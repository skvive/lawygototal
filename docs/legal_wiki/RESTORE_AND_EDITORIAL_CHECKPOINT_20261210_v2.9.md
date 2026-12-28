# LAWYGO TOTAL 법률위키 v2.9 — 2026-12-10, 40건 pending 교정 및 이중 Neon 검증

## 복구·선행 상태
- [v2.8 체크포인트](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261210_v2.8.md)부터 계속 진행. 선행 커밋 `cc3c1c45ee8496ef6b489c1f568b07bf3de631b7`에 대한 GitHub Actions 6개(법률 위키 QA 2회, visual, edge, brand/PAN, newsletter) 모두 `completed/success`.
- 이 배치 시작 전: 원문 3,003개, 교정안 672개, 교정안 없는 500자 미만 초안 1,594개와 베타 360개. 기존 Drive queue-manager 스킬 및 [ChatGPT_Library](https://drive.google.com/drive/folders/1uoHQA80zRWB89p0563VCuWIqbzX6c9vv) 확인, 기존 원본 파일 변경/삭제 없음.

## 실행 파일과 건별 교정 범위
| 파일 | 번호 | 수정 성격 |
| --- | --- | --- |
| [117_beta_short_editorial_proposals_20261210.sql](../../migrations/legal_wiki/117_beta_short_editorial_proposals_20261210.sql) | 309–327 및 330 (기존 후보 있는 번호 제외, 실제 20개) | 행정소송·국세·가사/상속·산재 등 각 기사별 사실관계·증빙 및 반론 보완 |
| [118_draft_short_editorial_proposals_20261210.sql](../../migrations/legal_wiki/118_draft_short_editorial_proposals_20261210.sql) | 1092–1101, 1103–1112 (1102 기존 검토 후보라 제외, 실제 20개) | 체류지변경·학점인정·계약변경·압류·청구·채무·보관 등 각 문서별 검토 후보 |
| [proposals_117_118_quality_qa_20261210.sql](../../scripts/legal_wiki/proposals_117_118_quality_qa_20261210.sql) | 신규 40개와 전체 참조 지문 | 읽기 전용 원문 해시·상태·본문 길이·중복·전체원본 검증 |

- 작업은 [feature/legal-wiki-lw05-09](https://github.com/skvive/lawygototal/tree/feature/legal-wiki-lw05-09)에 소스 SQL로 커밋. SQL은 `tenant=demo`, `status`, `author_id`, 기존 `md5(body_markdown)`, 단문 길이, `NOT EXISTS` 및 `ON CONFLICT DO NOTHING` 안전조건과 `pending_review` 기록을 사용한다. 법률 본문 `wiki_revisions`은 업데이트하지 않았다.

## Neon 실제 반영
- 프로젝트 `red-dream-20992254`, 개발 `br-winter-bonus-a1s7vvon/legal_wiki`: SQL117 20행, SQL118 20행 실삽입.
- 같은 클러스터 격리 복원 `br-bitter-tooth-a1hgy4oj/lawygo_restore_full_20261202`: 동일 SQL117 20행, SQL118 20행 실삽입.
- 두 DB에서 `passed_guardrails=true`:
  - `new_rows=40, distinct_revisions=40, beta_rows=20, draft_rows=20, matching_original_hash=40, pending_demo=40, short_originals=40, substantial_proposals=40`.
  - 최소 제안문 **796자**, 새로운 지문 `4a6519ca73fffa05b5818170df04f04f`로 두 스키마가 일치.
  - 원문 수 **3,003**, 원문 지문 `f2936c3acea9a46767dd9590e55a64bc` 불변. 교정안 누계 **672→712**, 원래 미검수 베타770, P1 amendments120 / sidecar40, 변호사 검토0 / 실제 판례 임베딩0.
  - 남은 단문 중 미교정 원문 **1,954** = 초안 **1,594** + 베타 **360**.
- 이 QA는 분량·해시·상태 확인일 뿐 정확한 법률 해석, 법률 시점, 후속 판례·변호사 승인을 입증하지 않는다.

## Google Drive 백업 및 전체 대조
- [SQL 백업 매니페스트 v2.5](https://docs.google.com/document/d/1-ZQe6oJlB17gOp1CIcolGAU94IC2FTvkOdwUmmD6TNA/edit); 이전 [v2.4](https://docs.google.com/document/d/1jiDe4pK_rkqsrZrTOA2uRwXG7uGsTbQPP10otO4WQdM/edit) 원본 유지.
- [SQL117 전체](https://docs.google.com/document/d/1cq2Rg04CalyoZRV7OFg92RCSoDxREawDxPRo-JDxdus/edit) GitHub blob `2898eefffbd397bb371d6129a88d0c04b7a0bb31`.
- [SQL118 전체](https://docs.google.com/document/d/1CxvhVnoKbRXLUhTH4gKewbmzYwoVxR2pPptD0na5sUA/edit) GitHub blob `b4a44c3c6847c766948feb69ee68f93d29fe8103`.
- [QA 전체](https://docs.google.com/document/d/1IkM7j2BFr-dyd_Is75DZRyzuWNSWiI2EPzmQEjko2z0/edit) GitHub blob `6fa9a8d6148e2e0ed4b2e1b3c0ae7f47d73d48f1`.
- 신규 Drive 문서 3/3 원문 텍스트 정규화 후 GitHub 기준 소스와 동일, 모두 ChatGPT_Library 상위폴더에 저장됐음을 메타데이터로 확인. 이전 SQL 미러58+이번 3=**61개**. 실행·복원 기준은 언제나 GitHub SQL.

## 작업 큐
1. 최신 체크포인트 커밋 GitHub Actions 결과 최종 확인 및 실패 시 보완 (다음 턴에서 작업).
2. 기존 제안 없는 다음 40개 초안·베타를 문서별 고유 내용을 갖춘 별도 미승인 교정안으로 작성하고 두 스키마 QA + Drive 백업.
3. P2 사안 중 247/1363 및 남은 22개 공식 법령 시행 시점·판례 사안 직접성 및 변호사 검토: 전문가 승인 전까지 운영상 `BLOCKED`.
4. 별도 PostgreSQL 인스턴스의 `pg_dump/pg_restore`, roles/ACL/public/extensions 및 애플리케이션 복구: 독립 호스트·권한 검증 전 `BLOCKED`.
5. 원문 저작권·라이선스 및 실제 법률 검수·보안 승인 전 프로덕션 배포 금지.

## 변경 금지·주의
- `master` 병합·운영 Neon 쓰기·공개 발행 없음. `kr-law-go.enabled=false`, `redistribution_allowed=false` 유지(설정 자체 변경하지 않음).
- 동일 Neon 프로젝트에서 분기된 두 스키마의 데이터 일치 검사는 **외부 독립 DR 검증이 아니다**. 원문과 기존 버전, 검토 및 승인 이력, 이전 모든 Google Drive 파일 보존.
