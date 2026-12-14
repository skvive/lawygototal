"""Actual model smoke on synthetic Korean phrases only. No legal corpus or private notes."""
import os, math
from sentence_transformers import SentenceTransformer
from legal_wiki_embeddings import DIM, MODEL, encode_long
def main():
    model=SentenceTransformer(MODEL,revision="5c31b33181f6c6bfbbce758a5900f9407bbcff42",trust_remote_code=False,device="cpu")
    q="query: 임대차 종료 후 보증금을 돌려받는 방법"
    passages=["passage: 임차인이 계약 종료 이후 임대차보증금 반환을 청구하는 분쟁","passage: 회사 이사회 결의와 이사의 책임"]
    vectors=model.encode([q,*passages],normalize_embeddings=True)
    assert vectors.shape==(3,DIM)
    assert all(math.isfinite(float(x)) for row in vectors for x in row)
    scores=[float(vectors[0]@v) for v in vectors[1:]]
    assert scores[0]>scores[1],scores
    # additional retrieval checks: public-domain synthetic descriptions, no actual case citations.
    checks=[
        ("개인회생 중 부양가족이 늘어 생계비를 다시 계산하고 싶다",
         "개인회생 변제계획의 부양가족 증가와 실제 생활비 증빙을 검토하는 연구 주제",
         "건설 현장의 철골 용접 검사와 강재 품질"),
        ("개인정보 열람 요청에 어떻게 대응할지 조사",
         "정보주체의 개인정보 열람 신청, 본인 확인과 제공 범위를 검토하는 연구 주제",
         "운송차량의 냉동장치 유지보수와 운송비"),
        ("주주총회 소집통지 절차와 결의 하자 검토",
         "주주총회의 소집 대상, 통지 시기 및 의사록을 비교하는 연구 주제",
         "상속재산 중 임대차보증금 정산"),
    ]
    for query, relevant, unrelated in checks:
        z=model.encode(["query: "+query,"passage: "+relevant,"passage: "+unrelated],normalize_embeddings=True)
        assert z.shape==(3,DIM)
        assert all(math.isfinite(float(v)) for row in z for v in row)
        assert all(abs(float(row@row)-1)<1e-4 for row in z)
        positive,negative=float(z[0]@z[1]),float(z[0]@z[2])
        assert positive>negative,(query,positive,negative)
        print({"synthetic_query":query,"relevant":positive,"unrelated":negative})
    long_vector,chunks=encode_long(model,('임대차 계약 및 보증금 반환에 관한 합성 문장입니다. '*160)+'후반부 증거자료 확인')
    assert chunks>1 and len(long_vector[1:-1].split(','))==DIM
    print({"model":MODEL,"dimension":DIM,"related":scores[0],"unrelated":scores[1],"synthetic_only":True,"long_passage_chunks":chunks})
if __name__=="__main__":main()
