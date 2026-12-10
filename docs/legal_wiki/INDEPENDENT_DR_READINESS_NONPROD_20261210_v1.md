# LAWYGO 법률위키 — PostgreSQL 독립 재해복구 준비상태 읽기전용 감사 (2026-12-10)

> **결론: 외부 독립 DR 미완료/차단.** 이 문서는 실제 `pg_dump`/`pg_restore` 실행, 타 프로젝트 DB 생성, 스냅샷 생성·복원, 접속정보 취득이나 운영 변경을 했다는 뜻이 아니다.

## 현재 연결 프로젝트·분기 토폴로지
Neon 프로젝트 `red-dream-20992254` 조회 결과:
- 운영(default) `br-dark-bread-a1utk6yw` (`main`) — 이번 작업 중 **쓰기·배포 없음**.
- 개발 `br-winter-bonus-a1s7vvon` (`legal-wiki-lw04-dev-20261126`) — 운영 분기 자식.
- 격리 검증 `br-bitter-tooth-a1hgy4oj` (`lawygo-wiki-jsonl-restore-test-20261202`) — **개발 분기 자식이며 독립 사업자/클러스터가 아님**.
- 다른 개발 기원 복원 시험 분기 3개 `br-polished-frost-a1pg4b09`, `br-young-river-a108y4rh`, `br-round-grass-a1gpa0vr`은 존재 확인만 했고 **변경·삭제 없음**.

## 읽기전용 실제 점검
- `list_snapshots`: 프로젝트 스냅샷 **0개**.
- 개발과 격리의 `get_snapshot_schedule`: 둘 다 `schedule=[]`; **자동 스냅샷 예약 없음**으로 보고됨.
- 개발/격리에서 `current_database()=neondb`, `current_user=neondb_owner`; 버전 **PostgreSQL 18.7**.
- 공통 설치 확장: `pg_stat_statements 1.12`, `plpgsql 1.0`, `vector 0.8.7`.
- 개발 `legal_wiki` 스키마: tables **37**, views **6**, sequences **19**; `information_schema.table_privileges` 엔트리 **304**. 이는 **ACL 복원 성공과 다름**; 정밀 role·grant diff는 미수행.
- 개발의 비시스템 스키마 **3**, 격리 **5**. 격리에서 추가된 검증 스키마는 완전히 독립된 PostgreSQL 서버 복원이 아님.
- [통합 320건 QA](../../scripts/legal_wiki/proposals_121_128_consolidated_320_quality_qa_20261210.sql): 원문 3,003 및 지문 `f2936c3acea9a46767dd9590e55a64bc` 양측 일치; 검토 제안 1,072; **사업 연속성·비밀 정보 복구를 보증하지 않음**.

## 필요한 순차 작업 (실제 완료 전까지 BLOCKED)
1. 운영/개발 데이터 범위, 개인정보·법률문서 이용권, 복원 환경 접근권한 및 승인 확인. 보안 관리자 승인 없는 외부 복제 금지.
2. 독립 PostgreSQL 인스턴스(별도 프로젝트 또는 공급자)를 확정. **이용요금 및 권한 범위가 생길 수 있으므로 이 보고서에서는 생성하지 않음**.
3. 소스 데이터베이스 전체에 대해 역할/소유자/권한/확장/스키마/함수/시퀀스를 포함하는 검증된 `pg_dump` 와 선택적 민감정보 보호·분리 절차 마련.
4. 대상 인스턴스에서 비파괴적으로 `pg_restore` 실제 실행. owner·roles·ACL·`public` schema·`vector` extension·함수·트리거·배치 작업을 실제 확인.
5. 접근이 제한된 테스트 앱에서 법률위키 원문·검토·권리상태를 읽고 롤백/재가동/지연 목표 RTO·RPO 검증. 소스 원본 MD5 및 검토제안 지문 비교.
6. 별도 서버가 실패 없이 복원되고 원본+권한+서비스 회귀까지 증명된 경우에만 독립 DR `PASS`로 표기한다.

## 금지사항·변경 내역
- Neon `main` 또는 기존 분기 삭제, 프로젝트 생성, 유료 스냅샷 예약, 운영 접근 권한 수정, 운영 배포·공개발행, 법령 콘텐츠 권한 플래그 변경 **없음**.
- 현재의 같은 클러스터 개발/격리 동일 지문은 좋은 내부 정합성 근거이지만 독립 보관·복구 인증을 대신할 수 없다.
