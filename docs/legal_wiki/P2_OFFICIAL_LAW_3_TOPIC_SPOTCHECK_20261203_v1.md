# LAWYGO TOTAL — P2 first three targeted official-law cross-checks (2026-12-03)

> Research-only, non-public and `pending_review`. The full P2 original/proposed texts remain unchanged. This ledger validates a **narrow selection of statutory clauses only**, and **does not** validate actual case facts, controlling court precedents, retrospective effective dates, legality of article redistribution, or attorney approval.

## Source provenance
- Before/after P2 22-section full source: [Google Drive existing preserved 22-item packet](https://docs.google.com/document/d/1hbR2HC4t3Ply2LbAEGWkUQXCbHSegcObS-aSnP0Fk_E/edit), read full text on 2026-12-03. Source: development `legal_wiki.editorial_quality_proposals` and `wiki_revisions`, originally recorded 2026-12-02. No edits to P2 packet, DB rows or status.
- Prior source-controlled MD5 QA for all 22 items remains [P2 packet provenance QA](../../scripts/legal_wiki/p2_22_review_packet_provenance_qa_20261202.sql); `passed_document_database_provenance=true` in both nonprod databases. Data hash is not legal accuracy.
- External official-law research performed using directly accessible `law.go.kr` articles, checking the *published act effective versions shown on the page*. Do not extrapolate results to an earlier case date.

## P2 section 1 — 상속 한정승인 (revision 66)
- The exact P2 packet lists original MD5 `8826be07695b2059673484792744fc30`, proposal MD5 `3f8fb7d28c4464d3353758c127eee2d2`, `wiki-deepening-20261202-v1`, original status published, proposed review pending.
- P2 proposal describes Civil Act article 1019's typical acceptance/renunciation period and separate exceptional limited acceptance. **Narrow statutory spot-check supports the existence of the ordinary period and exceptional route.**
- Primary [민법 제1019조](https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1026990709) displays **effective 2026-03-17**, Law No.21454. Article 1019(1) sets a 3-month ordinary period from the date the heir knew succession had opened; (3) has a specially conditioned limited-acceptance route; (4) separately addresses a former minor heir who reached adulthood. A practical draft must distinguish these from ordinary renunciation.
- Primary [민법 제1028조](https://www.law.go.kr/LSW/lsSideInfoP.do?docCls=jo&joBrNo=00&joNo=1028&lsiSeq=284415&urlMode=lsScJoRltInfoR) displays effective **2026-03-17** and limits the accepted responsibility through estate assets. Primary [민법 제1030조](https://www.law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1031196081) details the required estate inventory / court declaration and, for (3)/(4) scenarios, an additional listing of already-disposed estate assets where applicable.
- **Follow-up before substantive approval:** case inheritance-open and knowledge dates; history of property disposal; claimed minor exception; legally effective law version at that *case date*; official procedure and court cases. Primary-law spot-check **does not establish the correct legal result for any hypothetical/real case**. P2 paragraph mentions estate inventory, but not the distinct minor/formal-inventory conditions in sufficient detail.

## P2 section 2 — 상속포기 (revision 67)
- Original MD5 `e8802f39c8f9d85a90c602afe12d13c2`, proposal MD5 `4ac7384e54e04c885efb0613bbd51f70` in existing P2 packet, status `pending_review`.
- Proposal describes the ordinary period in Civil Act article 1019 and court filing in article 1041. **Narrow statutory match:** primary [민법 제1019조](https://www.law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1026990709) (effective 2026-03-17) and [민법 제1041조](https://law.go.kr/lsLinkCommonInfo.do?chrClsCd=010202&lsJoLnkSeq=1020826323) (same effective version) support ordinary timing and a renunciation declaration to the family court.
- **Necessary separate verification:** whether a particular claimant is an heir and when they knew it; actual family court filing/acceptance; effect on subsequent heir rank, minors/guardians and any deeming of unconditional acceptance — each depends on additional statutory provisions and cases **not inspected here**. Do not confuse exceptional *limited acceptance* rules (art 1019(3)(4)) with renunciation timing.
- No attorney signed this result; no verified interpretation of downstream family ranking or specific case.

## P2 section 3 — 주주총회 소집통지 (revision 90)
- Original MD5 `e83d4b53eaa1018777b566ab8f85b18c`, proposal MD5 `5e84da93a20cdc814d1e8f5f0762c132`, proposed pending.
- The P2 proposal describes the general 2-week shareholder meeting notice and small-company special rules. **Narrow statutory match:** primary [상법 제363조](https://law.go.kr/lsLinkCommonInfo.do?lsJoLnkSeq=1008158487), displaying **effective 2026-07-23**, Law No.20991, article (1) ordinarily 2 weeks, (3) companies with capital less than 1 billion KRW may use a 10-day notice, and (4) gives special alternatives involving unanimous shareholder agreement.
- Additional **unmodeled exceptions needing manual review:** whether shareholder's recorded address has continuously failed to receive prior notice, the meeting's stated agenda, shareholder voting rights and specific exception in (7), capital/consent proof, mode of notices, and separate remedies under Company Act or civil proceedings. It would be inaccurate to unconditionally instruct all companies to issue 2-week notices.
- **Case-specific effective date** was not provided in the P2 packet and has not been inferred. The cited 2026-effective rule must not be applied to an earlier shareholder meeting without an official historical-law comparison.

## Status and follow-ups
| Topic ID | Clauses personally opened | Limited statutory statement cross-checked | Needed | Attorney approved |
| --- | --- | --- | --- | --- |
| 66 | 민법 1019,1028,1030 | ordinary/exceptional limited acceptance general structure | earlier-law versions, estate facts, procedure, actual cases | No |
| 67 | 민법 1019,1041 | ordinary renunciation window and court filing | heirs, effective case date, family court evidence, cases | No |
| 90 | 상법 363 | general notice and capital-based alternatives | historical event date, unanimous consent, exceptions, cases | No |

**This is only a first three-section official-law *spot-check*, not approval of 3/22 P2 articles.** Remaining 19 sections not reviewed against official law here. Keep `pending_review`, existing public beta, `lawyer_reviews=0`, and `kr-law-go.enabled=false/redistribution_allowed=false` unchanged. No bulk source import or legal-content redistribution rights asserted.

Citable sources are links to official-law clauses; this document paraphrases only short targeted assertions, not bulk legal-text copying. Future work: record case-effective date and original law version for each article, cases with direct relevance, qualified attorney review identity/conclusion before any approval.
