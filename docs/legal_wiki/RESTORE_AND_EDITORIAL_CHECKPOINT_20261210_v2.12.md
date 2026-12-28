# LAWYGO TOTAL 법률위키 v2.12 — 2026-12-10, 신규 160건 교정 후보·양 환경 QA·Google Drive 검증

## 출발점 및 CI
- 이전 [v2.11](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261210_v2.11.md) commit `ce96c2fe02e47eb8ec76f1363e6cd182a27acdad`: GitHub Actions **6/6 completed/success**, 법률위키 파일럿 QA 2회, 시각 회귀·edge-first·brand/PAN·newsletter.
- DB 원문 3,003; 기존 `editorial_quality_proposals=1,072`, 남은 미제안 500자 미만 `beta=180`, `draft=1,414` (1,594). Neon 프로젝트 `red-dream-20992254` 개발 `br-winter-bonus-a1s7vvon` 및 동일 클러스터 격리 `br-bitter-tooth-a1hgy4oj`의 원문 MD5 지문 일치 확인.
- Google Drive ChatGPT_Library 기존 소스·백업·작업 대기열 재사용. 원본 수정·삭제, `master` 병합, 운영 Neon 쓰기, 공개 발행 없음.

## 실제 실행: 2개 배치, 새 미승인 교정 후보 160건
| 배치 | 개별화된 베타 미승인 40건 | 개별화된 초안 미승인 40건 | 검증 |
| --- | --- | --- | --- |
| v14 | [SQL129](../../migrations/legal_wiki/129_beta_short_editorial_proposals_20261210.sql) | [SQL130](../../migrations/legal_wiki/130_draft_short_editorial_proposals_20261210.sql) | [QA](../../scripts/legal_wiki/proposals_129_130_quality_qa_20261210.sql) |
| v15 | [SQL131](../../migrations/legal_wiki/131_beta_short_editorial_proposals_20261210.sql) | [SQL132](../../migrations/legal_wiki/132_draft_short_editorial_proposals_20261210.sql) | [QA](../../scripts/legal_wiki/proposals_131_132_quality_qa_20261210.sql) |

- 각 문서 주제에 맞춰 주장할 사실·증빙·반론·후속 법령/판례의 직접 적용 시점에 관한 **검토 질문**을 개별 작성. 법률 해석·판례 적용이 전문적으로 승인되었다는 뜻이 아니다.
- 각 SQL은 `tenant=demo`, 원래 작성자·상태, 500자 미만, source `md5(body_markdown)` 일치, 기존 `editorial_quality_proposals` 부재, `ON CONFLICT DO NOTHING`, 제안 700자 이상 및 `pending_review` 조건을 확인. `wiki_revisions` 원문 UPDATE 없음.
- Neon 양쪽 DB에서 SQL129·130·131·132 **각 40건씩 실제 INSERT**, 총 **160건**, 두 환경 모두 해당 실행에서 동일 수량/ID.
- 각 80건 배치에 대한 QA **개발/격리 모두 `passed_guardrails=true`**.
- [통합 160건 읽기전용 QA](../../scripts/legal_wiki/proposals_129_132_consolidated_160_quality_qa_20261210.sql) 개발/격리 모두 `passed_consolidated_guardrails=true`:
  - `rows_added=160`, `distinct_revisions=160`, `beta_rows=80`, `draft_rows=80`, `original_hash_matches=160`, `pending_demo=160`, `old_short_new_substantial=160`, `distinct_run_keys=4`, 최소 보완 후보 길이 `943`.
  - 신규 제안 통합 지문 **`63a4060ef77f05ab5ab9ca97a16f825d`** 양 DB 동일.
  - 원문 `source_count=3003` 및 원문 지문 **`f2936c3acea9a46767dd9590e55a64bc`** 그대로.
  - 전체 제안 `1072→1232`; 제안 없는 단문 `draft=1334`, `beta=100`, 합계 **1434**. 등록된 `lawyer_reviews=0`, 실제 `precedent_embeddings=0`, 원래 미검수 `beta_published_revisions=770`.

## Google Drive 증분 백업 v2.8
- [v2.8 백업 매니페스트](https://docs.google.com/document/d/1-RTpC7JTsGCG76E1q-Yg0UYsDxat-bD8gnHZ4CvKaIw/edit), 이전 [v2.7](https://docs.google.com/document/d/1T9TpBrI148jH040CDS1jxwPIiuFzEIcjQD7RilaoCNo/edit) 보존.
- 이번 새 GitHub 소스와 일치하는 Google Docs 백업 **7개**: SQL129~132 4개, 각 배치 QA 2개, 통합 QA 1개.
- [SQL129](https://docs.google.com/document/d/13Ua4d_Cwxg4lno1ZD_jLZ2A_ymEc1uh2q0zfAzD2rAw/edit) / [SQL130](https://docs.google.com/document/d/1wWAK98GXNgaVXI5xGWmdN3Q0wTE3XmM0DFwlGyIOJP8/edit) / [QA129-130](https://docs.google.com/document/d/1OzjPkUABeoNMTl_04O7nl8AbMi1yiLNphc2k3aqJAnY/edit).
- [SQL131](https://docs.google.com/document/d/1cpRJzl4vkDZjEj-3yRL0k08Bv5zbQwnIeHVI8xZ8tcc/edit) / [SQL132](https://docs.google.com/document/d/1BxnswWN4m7lackGkz4SsLQmnv-m0fLNpcSXUZesdKII/edit) / [QA131-132](https://docs.google.com/document/d/1wRNIcLK0oDp9BgQeTIJnlQ55kSbwNOsspmpUS4C-YmQ/edit).
- [통합 QA 전체](https://docs.google.com/document/d/1FohbmCunT2QwnVj9uSngJ_paPtoPjeh2lly9w_MvXfA/edit).
- **7/7** Drive Google Doc 본문과 GitHub 정본을 개행 정규화한 텍스트로 비교해 동일 확인, **7/7** 메타데이터의 부모 폴더가 ChatGPT_Library `1uoHQA80zRWB89p0563VCuWIqbzX6c9vv`임을 확인. SQL 소스 미러 누계 `78+7=85`개. 기존 백업 변경·삭제 없음.

## 남은 리스크와 작업 큐
1. 이 v2.12 GitHub checkpoint 최신 CI 6개 완료 여부 후속 확인 및 실패시 원인분석.
2. 다음 베타 100 및 초안 1,334의 기존 후보 없는 500자 미만 글을 대상으로 건별 교정 후보 확장, 이중 DB QA·Drive 백업.
3. [P2 22건 법률검수 대기열](./P2_22_ITEM_LEGAL_REVIEW_TRIAGE_20261210_v1.md): 원본·미승인 22/22 일치, 14건은 현재 제안 700자 미만; 247·1363 조문/판결 적용과 나머지 사례 공식 근거·변호사 승인 **BLOCKED**. 길이/해시는 법률 정확성 판단이 아님.
4. [독립 PostgreSQL DR 검토](./INDEPENDENT_DR_READINESS_NONPROD_20261210_v1.md): 같은 Neon 프로젝트 개발·격리 분기 정합성 외 별도 DB `pg_dump/pg_restore`, roles·ACL·extensions·애플리케이션 복원 검증 **BLOCKED**.
5. 저작권·법령/판결 재배포권·변호사 승인·독립 DR 및 보안 검증 전 `master` 승격·운영 공개 금지.

## 보호정책
- `kr-law-go.enabled=false`, `redistribution_allowed=false` 현재 차단상태 변경 없음.
- **이번 검증은 비공개 편집제안의 데이터 정합성과 원문 보존만 입증**한다. 사건별 법률 검수·독립 DR·콘텐츠 공개 권리는 미완료.
