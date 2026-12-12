# 로서치 Blogger 연동 설계 (발행 전 검수)
기존 https://lawygo.lexid.site/rss.xml 의 승인된 자체 저널 콘텐츠만 재사용. 외부 RSS 원문, 미검수 법률위키, 개인 상담 내용은 발행 금지. 블로그 승인 대상과 OAuth 연결 전 실제 게시하지 않음.
1. 콘텐츠 관리: 원문 URL, immutable revision, reviewer, reviewed_at, effective_date, redistribution_allowed, publish consent.
2. 신규 원고: 경찰조사 준비, 이혼 준비, 보증금 분쟁, 상담비용 확인. 현재 로서치 guides 화면은 일반 자료 준비 경로만 제공하고 법적 판단 미제공.
3. Blogger API v3 posts.insert(isDraft=true) only; canonical source link, author and review date; dedup by source id + revision; approval separate from sync. OAuth scopes and target blog ID required; no credentials in repo.
4. Approval review: factual sources and dates, rights, no outcome guarantees, no fake testimonials or specialist labels. Do not enable index or syndication before approval.
5. Booking and payment: verified profile with explicit consent; availability holds and idempotency; transaction fee and refund policy legal review under attorney act; licensed PSP, not internally held escrow; no card data storage.
