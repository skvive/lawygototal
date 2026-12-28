"""LW-07/08 pilot routes: separate beta and verified corpus; no private NOTE content leaves server."""
import os
from fastapi import Depends, HTTPException, Query
from db_engine import USE_POSTGRES
from legal_wiki_concepts import expand, rerank
from pydantic import BaseModel, Field

class SemanticQuery(BaseModel):
    query: str = Field(min_length=2,max_length=100)
    limit: int = Field(default=20,ge=1,le=50)

class ReviewDecision(BaseModel):
    decision: str = Field(pattern="^(approve|reject|revise)$")
    expected_digest: str = Field(pattern="^[a-f0-9]{64}$")
    notes: str = Field(default="",max_length=1000)

class ReferenceMappingDecision(BaseModel):
    page: int = Field(default=1,ge=1,le=100)
    candidate_sha256: str = Field(pattern="^[a-f0-9]{64}$")
    confirmed: bool = False

class SourceReviewDecision(BaseModel):
    expected_digest: str = Field(pattern="^[a-f0-9]{64}$")
    notes: str = Field(min_length=10,max_length=2000)
    confirmed: bool = False

class CitationIn(BaseModel):
    kind: str = Field(pattern="^(article|precedent)$")
    source_id: int = Field(gt=0)
    proposition_key: str = Field(min_length=1,max_length=150)
    pinpoint: str = Field(min_length=8,max_length=1500)
    relation: str = Field(pattern="^(supports|contradicts|limits|context)$")
    candidate_id: int | None = Field(default=None,gt=0)
    confirm: bool = False

def register(app, database, current_user, csrf):
    def guard(user, db):
        if not USE_POSTGRES or os.getenv("LAWYGO_LEGAL_WIKI_ENABLED") != "1":
            raise HTTPException(503, "전문 법률위키 준비 중")
        # Until professional-verification integration is tested, only staff may preview.
        if user["role"] not in ("admin", "editor"):
            raise HTTPException(403, "내부 검수 전용")
        if not db.execute("SELECT to_regclass('legal_wiki.qualified_verified_revisions') IS NOT NULL AS ready").fetchone()["ready"]:
            raise HTTPException(503, "법률 DB 준비 중")
        db.execute("SELECT set_config('app.tenant',?,true)", (user["tenant"],))
    @app.get("/api/wiki/v2/index")
    def internal_index(category:str|None=None, sub:str|None=None, page:int=Query(1,ge=1), user=Depends(current_user), db=Depends(database)):
        from legal_wiki_index import TOPICS, classify
        guard(user,db)
        if category and category not in {t[0] for t in TOPICS}: raise HTTPException(404)
        if sub and not any(k==category and any(s[0]==sub for s in subs) for k,_,subs in TOPICS): raise HTTPException(404)
        rows=db.execute("""SELECT r.id,r.title,r.status,EXISTS(SELECT 1 FROM legal_wiki.editorial_quality_proposals p
            WHERE p.revision_id=r.id AND p.review_state='pending_review') AS has_proposal
            FROM legal_wiki.wiki_revisions r WHERE r.tenant=? ORDER BY r.id""",(user["tenant"],)).fetchall()
        items=[]; counts={}
        for row in rows:
            r=dict(row); cat,sk=classify(r["title"]); counts[cat]=counts.get(cat,0)+1
            if (not category or cat==category) and (not sub or sk==sub):
                items.append({**r,"category":cat,"sub":sk})
        total=len(items); size=50
        if page>max(1,(total+size-1)//size): raise HTTPException(404)
        return {"items":items[(page-1)*size:page*size],"total":total,"page":page,"page_size":size,
            "topics":[{"id":k,"label":label,"count":counts.get(k,0),"subs":[{"id":sk,"label":sl} for sk,sl,_ in subs]} for k,label,subs in TOPICS]}
    @app.get("/api/wiki/v2/index/{revision_id}")
    def internal_index_article(revision_id:int, user=Depends(current_user), db=Depends(database)):
        guard(user,db)
        r=db.execute("""SELECT id,title,status,body_markdown FROM legal_wiki.wiki_revisions
            WHERE tenant=? AND id=?""",(user["tenant"],revision_id)).fetchone()
        if not r: raise HTTPException(404)
        p=db.execute("""SELECT proposed_body,review_state FROM legal_wiki.editorial_quality_proposals
            WHERE revision_id=? AND review_state='pending_review' ORDER BY created_at DESC LIMIT 1""",(revision_id,)).fetchone()
        return {"item":dict(r),"proposal":dict(p) if p else None}
    def verified(db, tenant, q, limit):
        return [dict(r) for r in db.execute("""SELECT id,title,summary,legal_as_of
          FROM legal_wiki.qualified_verified_revisions WHERE tenant=? AND
          (strpos(lower(title),lower(?))>0 OR strpos(lower(summary),lower(?))>0)
          ORDER BY CASE WHEN lower(title)=lower(?) THEN 0 ELSE 1 END,id LIMIT ?""",
          (tenant,q,q,q,limit)).fetchall()]
    @app.get("/api/wiki/v2/search")
    def search(q: str=Query(min_length=2,max_length=100), limit: int=Query(20,ge=1,le=50), beta: bool=False, user=Depends(current_user), db=Depends(database)):
        guard(user,db)
        q=q.strip()
        if len(q)<2: raise HTTPException(400,"검색어 2자 이상")
        rows=[dict(r) for r in db.execute("SELECT * FROM legal_wiki.search_beta_topics(?,?,?)",(user["tenant"],q,limit)).fetchall()] if beta else verified(db,user["tenant"],q,limit)
        return {"items":rows,"verified":not beta,"notice":"미검수 베타 자료" if beta else "원문과 적용일을 재확인하세요"}
    @app.get("/api/wiki/v2/precedents")
    def precedents(q: str=Query(min_length=2,max_length=100), limit: int=Query(20,ge=1,le=50), user=Depends(current_user), db=Depends(database)):
        guard(user,db)
        q=q.strip()
        if len(q)<2: raise HTTPException(400,"검색어 2자 이상")
        rows=db.execute("""SELECT p.id,p.court,p.case_number,p.decided_on,p.holding,p.source_url,
          ts_rank(to_tsvector('simple',coalesce(p.holding,'')||' '||p.case_number),plainto_tsquery('simple',?)) AS score
          FROM legal_wiki.precedents p JOIN legal_wiki.legal_sources s ON s.id=p.source_id
          WHERE p.verified_at IS NOT NULL AND s.verified_at IS NOT NULL AND s.enabled AND s.redistribution_allowed
          AND (strpos(lower(p.case_number),lower(?))>0 OR strpos(lower(coalesce(p.holding,'')),lower(?))>0
          OR to_tsvector('simple',coalesce(p.holding,'')||' '||p.case_number) @@ plainto_tsquery('simple',?))
          ORDER BY score DESC,p.decided_on DESC,p.id LIMIT ?""",(q,q,q,q,limit)).fetchall()
        return {"items":[dict(r) for r in rows],"method":"keyword-ranked; not semantic similarity"}
    @app.get("/api/wiki/v2/precedents/concepts")
    def concept_precedents(q:str=Query(min_length=2,max_length=100),limit:int=Query(20,ge=1,le=50),user=Depends(current_user),db=Depends(database)):
        guard(user,db)
        terms=expand(q)
        if not terms: raise HTTPException(400,"검색어를 확인하세요")
        predicates=" OR ".join(["strpos(lower(coalesce(p.holding,'')||' '||p.case_number),lower(?))>0"]*len(terms))
        rows=db.execute("""SELECT p.id,p.court,p.case_number,p.decided_on,p.holding,p.source_url FROM legal_wiki.precedents p
            JOIN legal_wiki.legal_sources s ON s.id=p.source_id
            WHERE p.verified_at IS NOT NULL AND s.verified_at IS NOT NULL AND s.enabled AND s.redistribution_allowed
            AND ("""+predicates+") ORDER BY p.decided_on DESC,p.id LIMIT 500",tuple(terms)).fetchall()
        return {"items":rerank(q,[dict(r) for r in rows],limit),"method":"local legal concept expansion; not neural embedding","candidate_cap":500}
    @app.post("/api/wiki/v2/precedents/semantic")
    def semantic_precedents(data:SemanticQuery,user=Depends(csrf),db=Depends(database)):
        guard(user,db)
        q=data.query.strip()
        if not 2<=len(q)<=100: raise HTTPException(400,"검색어를 확인하세요")
        if os.getenv("LAWYGO_E5_ENABLED")!="1": raise HTTPException(503,"의미 기반 판례검색 모델 준비 중")
        if not db.execute("SELECT to_regclass('legal_wiki.searchable_precedent_embeddings') IS NOT NULL AS ready").fetchone()["ready"]: raise HTTPException(503,"벡터 DB 준비 중")
        if not db.execute("SELECT 1 FROM legal_wiki.searchable_precedent_embeddings LIMIT 1").fetchone(): raise HTTPException(503,"검증된 판례 벡터 준비 중")
        from legal_wiki_embeddings import cached_model,search
        try:
            model=cached_model()
            items=search(db,model,q,data.limit)
        except (ImportError,OSError,RuntimeError,ValueError):
            raise HTTPException(503,"의미 기반 판례검색 모델을 사용할 수 없습니다") from None
        return {"items":items,"method":"multilingual-e5-base cosine distance","notice":"유사도는 법률적 동일성이나 선례 적용 여부를 보장하지 않습니다"}

    @app.get("/api/wiki/v2/note/{note_id}/evidence")
    def note_evidence(note_id:str,q:str=Query(min_length=2,max_length=100),user=Depends(current_user),db=Depends(database)):
        guard(user,db)
        own=db.execute("SELECT id FROM posts WHERE id=? AND tenant=? AND author_id=? AND product='note' AND deleted_at IS NULL",(note_id,user["tenant"],user["id"])).fetchone()
        if not own: raise HTTPException(404,"본인의 노트를 찾을 수 없습니다")
        # Only the explicit search query is used; never read or forward NOTE body.
        items=verified(db,user["tenant"],q.strip(),10) if len(q.strip())>=2 else []
        return {"items":items,"ai_generated":False,"notice":"검증 자료 검색 결과; AI 법률 의견 아님"}

    def source_reviewer(user,db,lock=False):
        guard(user,db)
        if user["role"]!="admin":raise HTTPException(403,"공통 원문 검증은 승인된 관리자 변호사 전용입니다")
        operator=os.getenv("LAWYGO_SOURCE_REVIEW_TENANT","").strip()
        if not operator:raise HTTPException(503,"공통 원문 검수 운영 테넌트 설정 필요")
        if user["tenant"]!=operator:raise HTTPException(403,"공통 원문 검수 운영 조직 전용입니다")
        if not db.execute("SELECT 1 FROM lawyer_verifications WHERE tenant=? AND user_id=? AND status='approved' AND checked_at IS NOT NULL AND NULLIF(btrim(checked_by),'') IS NOT NULL"+(" FOR SHARE" if lock else ""),(user["tenant"],user["id"])).fetchone():raise HTTPException(403,"검증된 변호사 자격이 필요합니다")
        if not db.execute("SELECT to_regclass('legal_wiki.source_text_reviews') IS NOT NULL AS ready").fetchone()["ready"]:raise HTTPException(503,"원문 검수 DB 준비 중")

    @app.get("/api/wiki/v2/reference-mapping-queue")
    def reference_mapping_queue(limit:int=Query(100,ge=1,le=100),offset:int=Query(0,ge=0,le=10000),user=Depends(current_user),db=Depends(database)):
        source_reviewer(user,db)
        from legal_wiki_mapping import queue
        return {"items":queue(db,limit,offset)}

    @app.post("/api/wiki/v2/reference-mappings/{job_id}/candidates")
    def reference_mapping_candidates(job_id:int,page:int=Query(1,ge=1,le=100),user=Depends(csrf),db=Depends(database)):
        source_reviewer(user,db)
        from legal_wiki_mapping import candidates
        from legal_wiki_ingest import IntakeError
        try:return candidates(db,job_id,page)
        except PermissionError:raise HTTPException(503,"법제처 승인 및 API 인증이 필요합니다") from None
        except LookupError:raise HTTPException(404,"대기 중인 참조 항목 없음") from None
        except IntakeError:raise HTTPException(502,"공식 검색 응답 확인 실패") from None
        except (ValueError,KeyError,TypeError):raise HTTPException(409,"수동 검토 또는 공식 검색 결과 재확인 필요") from None

    @app.post("/api/wiki/v2/reference-mappings/{job_id}/confirm")
    def reference_mapping_confirm(job_id:int,data:ReferenceMappingDecision,user=Depends(csrf),db=Depends(database)):
        source_reviewer(user,db,True)
        from legal_wiki_mapping import confirm
        from legal_wiki_ingest import IntakeError
        if not data.confirmed:raise HTTPException(400,"시행일과 공식 식별자를 직접 확인해야 합니다")
        try:return confirm(db,job_id,data.page,data.candidate_sha256,user,data.confirmed)
        except PermissionError:raise HTTPException(503,"법제처 승인 및 API 인증이 필요합니다") from None
        except LookupError:raise HTTPException(404,"대기 중인 참조 항목 없음") from None
        except IntakeError:raise HTTPException(502,"공식 검색 응답 확인 실패") from None
        except (ValueError,KeyError,TypeError):raise HTTPException(409,"공식 검색 결과가 변경되었거나 이미 매핑되었습니다") from None

    @app.get("/api/wiki/v2/source-review-queue")
    def source_review_queue(limit:int=Query(30,ge=1,le=100),user=Depends(current_user),db=Depends(database)):
        source_reviewer(user,db)
        rows=db.execute("""SELECT c.payload_id,n.kind,p.external_id,p.source_url,p.fetched_at FROM legal_wiki.canonical_imports c
            JOIN legal_wiki.normalized_payloads n ON n.payload_id=c.payload_id JOIN legal_wiki.raw_ingestion_payloads p ON p.id=c.payload_id
            JOIN legal_wiki.ingestion_jobs j ON j.id=p.job_id JOIN legal_wiki.legal_sources s ON s.id=j.source_id
            LEFT JOIN legal_wiki.statute_versions v ON v.id=c.statute_version_id LEFT JOIN legal_wiki.precedents t ON t.id=c.precedent_id
            WHERE s.code='kr-law-go' AND s.enabled AND s.redistribution_allowed AND s.verified_at IS NOT NULL AND COALESCE(v.verified_at,t.verified_at) IS NULL ORDER BY c.payload_id LIMIT ?""",(limit,)).fetchall()
        return {"items":[dict(r) for r in rows]}

    @app.get("/api/wiki/v2/source-reviews/{payload_id}")
    def source_review_packet(payload_id:int,user=Depends(current_user),db=Depends(database)):
        source_reviewer(user,db)
        from legal_wiki_source_review import packet
        try:return packet(db,payload_id)
        except LookupError:raise HTTPException(404,"승인된 수집 원문 없음") from None
        except (ValueError,KeyError,TypeError):raise HTTPException(409,"원문 및 정규화 데이터 불일치") from None

    @app.post("/api/wiki/v2/source-reviews/{payload_id}")
    def source_review_confirm(payload_id:int,data:SourceReviewDecision,user=Depends(csrf),db=Depends(database)):
        source_reviewer(user,db,True)
        if not data.confirmed:raise HTTPException(400,"실제 원문 대조 확인이 필요합니다")
        from legal_wiki_source_review import approve
        try:return approve(db,payload_id,user,data.expected_digest,data.notes,data.confirmed)
        except LookupError:raise HTTPException(404,"승인된 수집 원문 없음") from None
        except (ValueError,KeyError,TypeError):raise HTTPException(409,"원문 검증 요건 또는 검수 버전 불일치") from None

    @app.get("/api/wiki/v2/review-queue")
    def review_queue(limit:int=Query(30,ge=1,le=100),user=Depends(current_user),db=Depends(database)):
        guard(user,db)
        if not db.execute("SELECT 1 FROM lawyer_verifications WHERE tenant=? AND user_id=? AND status='approved' AND checked_at IS NOT NULL AND NULLIF(btrim(checked_by),'') IS NOT NULL",(user["tenant"],user["id"])).fetchone(): raise HTTPException(403,"검증된 변호사만 검수할 수 있습니다")
        rows=db.execute("""SELECT r.id,r.title,r.status,r.legal_as_of FROM legal_wiki.wiki_revisions r WHERE r.tenant=? AND r.author_id<>? AND (r.status IN ('draft','pending') OR EXISTS(SELECT 1 FROM legal_wiki.review_queue q WHERE q.tenant=r.tenant AND q.revision_id=r.id AND q.status='queued')) ORDER BY r.id LIMIT ?""",(user["tenant"],user["id"],limit)).fetchall()
        return {"items":[dict(r) for r in rows]}

    @app.get("/api/wiki/v2/official-sources")
    def official_sources(q:str=Query(min_length=2,max_length=100),user=Depends(current_user),db=Depends(database)):
        guard(user,db)
        q=q.strip()
        if len(q)<2: raise HTTPException(400,"검색어를 확인하세요")
        laws=db.execute("""SELECT a.id,a.article_key,a.heading,a.body,a.effective_from,a.effective_to,a.source_url,s.title FROM legal_wiki.article_versions a JOIN legal_wiki.statute_versions v ON v.id=a.statute_version_id JOIN legal_wiki.statutes s ON s.id=v.statute_id JOIN legal_wiki.legal_sources src ON src.id=s.source_id WHERE v.verified_at IS NOT NULL AND src.enabled AND src.redistribution_allowed AND src.verified_at IS NOT NULL AND (strpos(s.title,?)>0 OR strpos(coalesce(a.heading,''),?)>0) ORDER BY s.title,a.id LIMIT 30""",(q,q)).fetchall()
        cases=db.execute("""SELECT p.id,p.case_number,p.court,p.decided_on,p.holding,p.original_text,p.source_url FROM legal_wiki.precedents p JOIN legal_wiki.legal_sources s ON s.id=p.source_id WHERE p.verified_at IS NOT NULL AND s.enabled AND s.redistribution_allowed AND s.verified_at IS NOT NULL AND (strpos(p.case_number,?)>0 OR strpos(coalesce(p.holding,''),?)>0) ORDER BY p.decided_on DESC,p.id LIMIT 30""",(q,q)).fetchall()
        return {"articles":[dict(r) for r in laws],"precedents":[dict(r) for r in cases]}

    @app.get("/api/wiki/v2/revisions/{revision_id}/review")
    def review_document(revision_id:int,user=Depends(current_user),db=Depends(database)):
        guard(user,db)
        lawyer=db.execute("SELECT user_id FROM lawyer_verifications WHERE tenant=? AND user_id=? AND status='approved' AND checked_at IS NOT NULL AND NULLIF(btrim(checked_by),'') IS NOT NULL",(user["tenant"],user["id"])).fetchone()
        if not lawyer: raise HTTPException(403,"검증된 변호사만 검수할 수 있습니다")
        row=db.execute("""SELECT id,title,summary,body_markdown,legal_as_of,status,author_id,
          legal_wiki.review_digest(tenant,id) AS digest
          FROM legal_wiki.wiki_revisions WHERE tenant=? AND id=?""",(user["tenant"],revision_id)).fetchone()
        if not row: raise HTTPException(404,"문서 없음")
        citations=db.execute("SELECT proposition_key,pinpoint,relation,article_version_id,precedent_id,verified_at FROM legal_wiki.citations WHERE tenant=? AND revision_id=? ORDER BY id",(user["tenant"],revision_id)).fetchall()
        candidates=db.execute("SELECT id,reference_label,source_url,verification_status FROM legal_wiki.legal_reference_candidates WHERE tenant=? AND revision_id=? ORDER BY id",(user["tenant"],revision_id)).fetchall()
        return {"revision":dict(row),"citations":[dict(x) for x in citations],"candidates":[dict(x) for x in candidates],"self_review_blocked":row["author_id"]==user["id"]}

    @app.post("/api/wiki/v2/revisions/{revision_id}/citations")
    def add_citation(revision_id:int,data:CitationIn,user=Depends(csrf),db=Depends(database)):
        guard(user,db)
        if not data.confirm or len(data.pinpoint.strip())<8 or not data.proposition_key.strip(): raise HTTPException(400,"공식 원문과 인용의 관련성 확인이 필요합니다")
        if not db.execute("SELECT 1 FROM lawyer_verifications WHERE tenant=? AND user_id=? AND status='approved' AND checked_at IS NOT NULL AND NULLIF(btrim(checked_by),'') IS NOT NULL FOR SHARE",(user["tenant"],user["id"])).fetchone(): raise HTTPException(403,"검증된 변호사만 인용을 검수할 수 있습니다")
        r=db.execute("SELECT id,author_id,status,legal_as_of FROM legal_wiki.wiki_revisions WHERE tenant=? AND id=? FOR UPDATE",(user["tenant"],revision_id)).fetchone()
        if not r: raise HTTPException(404,"문서 없음")
        if r["author_id"]==user["id"] or r["status"] not in ("draft","pending","published"): raise HTTPException(403,"검수 불가")
        if db.execute("SELECT 1 FROM legal_wiki.qualified_verified_revisions WHERE tenant=? AND id=?",(user["tenant"],revision_id)).fetchone(): raise HTTPException(409,"검증 발행본 인용 수정은 신규 리비전에서 진행하세요")
        if data.kind=="article":
            source=db.execute("""SELECT a.body AS original,a.source_url FROM legal_wiki.article_versions a JOIN legal_wiki.statute_versions v ON v.id=a.statute_version_id JOIN legal_wiki.statutes s ON s.id=v.statute_id JOIN legal_wiki.legal_sources src ON src.id=s.source_id WHERE a.id=? AND v.verified_at IS NOT NULL AND src.enabled AND src.redistribution_allowed AND src.verified_at IS NOT NULL AND a.effective_from<=? AND (a.effective_to IS NULL OR a.effective_to>?) AND v.effective_from<=? AND (v.effective_to IS NULL OR v.effective_to>?) FOR SHARE OF a,v,src""",(data.source_id,r["legal_as_of"],r["legal_as_of"],r["legal_as_of"],r["legal_as_of"])).fetchone()
        else:
            source=db.execute("""SELECT p.original_text AS original,p.source_url FROM legal_wiki.precedents p JOIN legal_wiki.legal_sources s ON s.id=p.source_id WHERE p.id=? AND p.verified_at IS NOT NULL AND s.enabled AND s.redistribution_allowed AND s.verified_at IS NOT NULL AND p.decided_on<=? FOR SHARE OF p,s""",(data.source_id,r["legal_as_of"])).fetchone()
        if not source or not source["original"] or data.pinpoint.strip() not in source["original"]: raise HTTPException(409,"적용일 또는 원문 인용문 불일치")
        if data.candidate_id:
            candidate=db.execute("SELECT id FROM legal_wiki.legal_reference_candidates WHERE tenant=? AND revision_id=? AND id=? AND source_url=? FOR UPDATE",(user["tenant"],revision_id,data.candidate_id,source["source_url"])).fetchone()
            if not candidate: raise HTTPException(409,"출처 후보의 공식 URL과 일치하지 않습니다")
        a=data.source_id if data.kind=="article" else None
        p=data.source_id if data.kind=="precedent" else None
        citation=db.execute("""INSERT INTO legal_wiki.citations(tenant,revision_id,proposition_key,article_version_id,precedent_id,pinpoint,relation,verified_by,verified_at) VALUES(?,?,?,?,?,?,?,?,now()) RETURNING id""",(user["tenant"],revision_id,data.proposition_key,a,p,data.pinpoint.strip(),data.relation,user["id"])).fetchone()
        if data.candidate_id:
            db.execute("UPDATE legal_wiki.legal_reference_candidates SET verification_status='verified',verified_at=now(),verified_by=? WHERE tenant=? AND revision_id=? AND id=?",(user["id"],user["tenant"],revision_id,data.candidate_id))
        return {"id":citation["id"],"verified":True}

    @app.post("/api/wiki/v2/revisions/{revision_id}/review")
    def review(revision_id:int, data:ReviewDecision|None=None, decision:str|None=Query(None,pattern="^(approve|reject|revise)$"), expected_digest:str|None=Query(None,pattern="^[a-f0-9]{64}$"), user=Depends(csrf), db=Depends(database)):
        guard(user,db)
        notes=""
        if data is not None:
            if decision is not None or expected_digest is not None:raise HTTPException(400,"검수 요청 형식이 중복되었습니다")
            decision,expected_digest,notes=data.decision,data.expected_digest,data.notes.strip()
        if decision is None:raise HTTPException(400,"검수 결정이 필요합니다")
        lawyer=db.execute("SELECT user_id FROM lawyer_verifications WHERE tenant=? AND user_id=? AND status='approved' AND checked_at IS NOT NULL AND NULLIF(btrim(checked_by),'') IS NOT NULL FOR SHARE",(user["tenant"],user["id"])).fetchone()
        if not lawyer: raise HTTPException(403,"검증된 변호사만 검수할 수 있습니다")
        row=db.execute("""SELECT id,author_id,status,legal_wiki.review_digest(tenant,id) AS digest
            FROM legal_wiki.wiki_revisions WHERE tenant=? AND id=? FOR UPDATE""",(user["tenant"],revision_id)).fetchone()
        if not row: raise HTTPException(404,"문서 없음")
        if row["author_id"]==user["id"]: raise HTTPException(403,"자기 작성 문서는 검수할 수 없습니다")
        if expected_digest is None or expected_digest!=row["digest"]: raise HTTPException(409,"검토한 문서 버전을 다시 확인하세요")
        if decision=="approve":
            try:
                db.execute("SELECT legal_wiki.approve_and_publish(?,?,?,?,?)",(user["tenant"],revision_id,user["id"],expected_digest,notes)).fetchone()
            except Exception as exc:
                if getattr(exc,"sqlstate",None) in ("23514","23505","42501"):
                    raise HTTPException(409,"승인 요건 또는 공식 원문·인용 검증이 충족되지 않았습니다") from None
                raise
            return {"revision_id":revision_id,"decision":decision,"published":True}
        db.execute("INSERT INTO legal_wiki.lawyer_reviews(tenant,revision_id,reviewer_id,credential_ref,decision,notes,approval_digest) VALUES(?,?,?,?,?,?,?)",(user["tenant"],revision_id,user["id"],"lawyer-verification:"+user["id"],decision,notes,row["digest"]))
        return {"revision_id":revision_id,"decision":decision,"published":False}
