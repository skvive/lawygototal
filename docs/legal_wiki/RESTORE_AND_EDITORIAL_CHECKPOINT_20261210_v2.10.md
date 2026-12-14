# LAWYGO TOTAL 법률위키 v2.10 — 2026-12-10, 40건 검토후보와 통상임금 원문 판례 연구

## 선행 체크포인트 검증
- [v2.9](./RESTORE_AND_EDITORIAL_CHECKPOINT_20261210_v2.9.md) SHA `c5a094258e04b0cb749b818d2452f037acda993c`의 GitHub Actions **6/6 completed/success** 확인: Legal wiki pilot 2회, edge-first, newsletter, brand/PAN, staging visual regression.
- 작업 전 개발 DB 수치: `wiki_revisions=3003`, `editorial_quality_proposals=712`, 짧은 미제안 `draft=1574`, `beta=340`, 합계 `1914`. [Google Drive queue-manager 스킬](https://docs.google.com/document/d/14CsM6XMR9QjXCMeWcN3BNTS5letac_pu/edit) 및 기존 저장 경로 [ChatGPT_Library](https://drive.google.com/drive/folders/1uoHQA80zRWB89p0563VCuWIqbzX6c9vv) 확인 후 이어서 진행했다.

## 실제 적용
| 목적 | GitHub 소스 | 대상 20개 |
| --- | --- | --- |
| 원래 미검수 베타 단문 개별 개선안 | [119_beta_short_editorial_proposals_20261210.sql](../../migrations/legal_wiki/119_beta_short_editorial_proposals_20261210.sql) | 331,333–351 (332는 이미 제안이 존재하여 제외) |
| 미승인 AI 초안 단문 개별 개선안 | [120_draft_short_editorial_proposals_20261210.sql](../../migrations/legal_wiki/120_draft_short_editorial_proposals_20261210.sql) | 1113,1114,1116–1133 (1115 기존 후보 제외) |
| DB 읽기 전용 일관성 QA | [proposals_119_120_quality_qa_20261210.sql](../../scripts/legal_wiki/proposals_119_120_quality_qa_20261210.sql) | 신규 40 및 전체 원문/제안 해시·상태·통계 |

- 개별 문서 원문의 법률 쟁점에 맞춰 사건 사실·입증 자료·상대방 반론과 법령/판례 적용시점 검수 대상을 따로 기록했다.
- 소스 해시·`tenant='demo'`·author·원래 상태·원문 500자 미만·기존 후보 없는 ID 조건을 충족하는 것만 신규 `pending_review` 제안으로 등록. `ON CONFLICT DO NOTHING`으로 중복 방지. 원래 `wiki_revisions`는 수정하지 않았다.

### Neon 개발/격리 실제 실행
- 프로젝트 `red-dream-20992254`; 개발 `br-winter-bonus-a1s7vvon`, schema `legal_wiki`: SQL119 20행, SQL120 20행 INSERT.
- 같은 Neon 프로젝트 내 격리 `br-bitter-tooth-a1hgy4oj`, schema `lawygo_restore_full_20261202`: SQL119 20행, SQL120 20행 INSERT.
- 두 환경 SQL QA 모두 `passed_guardrails=true`. `new_rows=40, distinct_revisions=40, beta_rows=20, draft_rows=20, matching_original_hash=40, pending_demo=40, short_originals=40, substantial_proposals=40, minimum_proposed_chars=799`.
- 새 제안 지문 `088ad8a075d450a48b76ce79f7809521` 개발/격리 동일.
- 원문 3,003건 및 원문 지문 `f2936c3acea9a46767dd9590e55a64bc` 불변. 제안 수 `712→752`. P1 canonical amendments 120, P1 sidecar 40, 기존 미검수 베타770, 변호사 승인0, 실 판례 embedding0.
- 잔여 단문 중 신규 제안 없는 자료: `draft=1574`, `beta=340`, 총 **1914**.

## 공식 1차 출처 연구 — 337번 통상임금
- 신규 [대법원 통상임금 판례 연구](./PRIMARY_LAW_ORDINARY_WAGE_REV337_RECHECK_20261210_v1.md)는 `wiki_revision=337`, 원문 MD5 `343373a3dcf0c0eefcd0962a60f1b086`, v9 pending 제안 MD5 `faf722ba8b6b0341dd4e3140bf3f6a7e` 대상으로 공식 판례 서지를 확인했다.
- **2024-12-19 대법원 전원합의체 2020다247190·2023다302838**: '고정성'을 통상임금의 개념적 징표에서 제외; 새로운 법리 적용은 일반적으로 판결 후, 당해 사건 및 해당 시점 법원 계속 병행사건에는 별도 소급효 검토. 공식 보도자료: https://jifi.scourt.go.kr/portal/news/NewsViewAction.work?gubun=6&pageIndex=1&seqnum=2743; 공식 판결: https://www.law.go.kr/precInfoP.do?precSeq=600537
- **2025-08-14 대법원 2023다216777**: 순수 실적 성과급과 성과 무관 최소보장분의 구분·기간 판단. 공식 판례: https://www.law.go.kr/precInfoP.do?precSeq=608505
- 연구 문서는 [Google Drive 원문 미러](https://docs.google.com/document/d/1SDIz8nCA_BjzkJnQ1PaNnbKrvKnhs7AQALkhamgn5Ic/edit)에도 내용 동일하게 보존. 판례 서지/요지의 공식 출처 연구로만 기재, **변호사 검수와 기존 DB 후보 변경·승인·발행 0건**.

## Google Drive 백업
- 기존 [SQL 매니페스트 v2.5](https://docs.google.com/document/d/1-ZQe6oJlB17gOp1CIcolGAU94IC2FTvkOdwUmmD6TNA/edit) 보존 후 신규 [v2.6](https://docs.google.com/document/d/1F15gGLkMIqBDFvF1-lBYLdRxd-BioPOQZ_VHCXj0TC4/edit) 생성.
- [SQL119 전체 미러](https://docs.google.com/document/d/1S-R53fcgMcLjj1Goj6oU0aIXrXfAhcwDF79mWTJy_rI/edit), blob `1bb2448bdaa0873f51fad7a168e7f05bdb92fe32`.
- [SQL120 전체 미러](https://docs.google.com/document/d/1iCcP3ErpONfMuIEZduLhbE8p0qWs_Yg3JuFPs5MDXFI/edit), blob `4e2fa824dd7ee27ac11ffa8547110ca3e40ff213`.
- [QA 전체 미러](https://docs.google.com/document/d/1we4LyGwaDSghlDMz7AEv2Duc8tREjCiT0y87sbddWhQ/edit), blob `9917eb421606a5bc72800f4ba4bab4808b5d2aba`.
- 신규 SQL 3개 및 법률 연구 문서 1개 모두 **표시 개행 정규화 후 GitHub 원본과 동일**. 4개 모두 부모 폴더가 ChatGPT_Library임을 메타데이터 확인. 종전 SQL 미러61 + 3 = 64개, 기존/새로운 문서는 삭제·교체 없음.

## 다음 우선 작업
1. 최신 체크포인트 후 GitHub Actions 성공·실패 여부 조회하여 실패 시 원인 수정.
2. 다음 40개 신규 원문을 기존 후보 `NOT EXISTS`로 검색해 개별 교정안 작성, 개발/격리 QA 및 Google Drive 백업.
3. 실제 사건별 공식 시행법·후속 판결 및 P2 22건의 적용 타당성, 변호사 검수 업무. `BLOCKED` (변호사 승인 없음).
4. 독립 PostgreSQL 인스턴스 `pg_dump/pg_restore`의 owner/roles/ACL/public/extensions 및 앱 동작 테스트. `BLOCKED` (독립 테스트 호스트·권한 미확보).
5. 법령·판례 재배포 권리 검증 전 운영발행 금지. `kr-law-go.enabled=false`, `redistribution_allowed=false` 유지.

## 안전 및 한계
- 신규 후보는 **편집 품질/데이터 정합성 검증**, 법률정확성·변호사 승인 보증이 아니다. 정확한 시점의 법령·소송상 권리와 후속 판례는 전문 법률검토가 남아 있다.
- `master` 병합, 운영 Neon DB write, 원문 삭제/수정, 실제 게시·공개 발행 **없음**. 같은 Neon 클러스터 분기 검증은 독립 외부 DR을 입증하지 않는다.
