-- Development-only source observations, not official XML mappings or approval.
CREATE TABLE IF NOT EXISTS legal_wiki.public_source_observations(
 tenant text NOT NULL, label text NOT NULL, kind text NOT NULL CHECK(kind IN ('statute','precedent')),
 source_url text NOT NULL CHECK(source_url ~ '^https://(www\.)?law\.go\.kr/'),
 observed_date date NOT NULL, displayed_effective_or_decision_date date NOT NULL,
 displayed_identifier text NOT NULL, observation text NOT NULL,
 suggested_job_id bigint REFERENCES legal_wiki.ingestion_jobs(id),
 review_state text NOT NULL DEFAULT 'pending_review' CHECK(review_state='pending_review'),
 PRIMARY KEY(tenant,source_url,observed_date)
);
INSERT INTO legal_wiki.public_source_observations(tenant,label,kind,source_url,displayed_effective_or_decision_date,displayed_identifier,observation,suggested_job_id,observed_date)
VALUES ('demo','민법','statute','https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1029489231','2026-03-17','21454','제839조의2 조문 직접 열람',NULL,'2026-12-01'),
('demo','형법','statute','https://www.law.go.kr/LSW/lsLawLinkInfo.do?chrClsCd=010202&lsId=001692&lsJoLnkSeq=1000320840&print=print','2026-09-13','21450','제283조 조문 직접 열람; 최신 여부 미확정',NULL,'2026-12-01'),
('demo','민사소송법','statute','https://www.law.go.kr/LSW/lsInfoP.do?lsId=001700','2025-07-12','19516','본문 페이지 표제 확인; 과거 버전 가능',NULL,'2026-12-01'),
('demo','상법','statute','https://www.law.go.kr/LSW/lsInfoP.do?ancYnChk=0&lsId=001702','2026-07-23','20991','본문 페이지 표제 확인; 최신 여부 미확정',NULL,'2026-12-01'),
('demo','형사소송법','statute','https://www.law.go.kr/LSW/lsEfInfoP.do?lsiSeq=280441','2026-06-24','21232','본문 페이지 표제 확인; 과거 버전 가능',NULL,'2026-12-01'),
('demo','민사집행법','statute','https://www.law.go.kr/LSW/lsInfoP.do?ancYnChk=0&lsiSeq=268837','2026-02-01','20733','본문 페이지 표제 확인',NULL,'2026-12-01'),
('demo','개인정보 보호법','statute','https://www.law.go.kr/lsInfoP.do?lsiSeq=283839','2026-09-11','21445','본문 페이지 표제 확인',NULL,'2026-12-01'),
('demo','국세기본법','statute','https://law.go.kr/LSW/lsInfoP.do?lsId=001586','2026-06-02','21712','본문 페이지 표제 확인; 최신 여부 미확정',NULL,'2026-12-01'),
('demo','채무자 회생 및 파산에 관한 법률','statute','https://www.law.go.kr/LSW/lsInfoP.do?ancYnChk=0&lsId=009930','2026-03-01','20577','본문 페이지 표제 확인',NULL,'2026-12-01'),
('demo','저작권법','statute','https://www.law.go.kr/LSW/lsInfoP.do?ancYnChk=0&chrClsCd=010202&efYd=20260511&lsiSeq=283335&urlMode=lsInfoP','2026-05-11','21336','본문 페이지 표제 확인',NULL,'2026-12-01'),
('demo','대법원 2020다247190','precedent','https://www.law.go.kr/LSW/precInfoP.do?mode=0&precSeq=600537','2024-12-19','2020다247190','사건번호와 판시사항 확인; 통상임금 관련 후보',112,'2026-12-01'),
('demo','대법원 2023다302838','precedent','https://www.law.go.kr/LSW/precInfoP.do?precSeq=600539','2024-12-19','2023다302838','사건번호와 판시사항 확인; 통상임금 관련 후보',112,'2026-12-01')
ON CONFLICT DO NOTHING;