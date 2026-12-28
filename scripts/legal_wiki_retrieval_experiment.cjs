// Offline beta-only retrieval experiment. Not E5, not legal advice, not production RAG.
// node scripts/legal_wiki_retrieval_experiment.cjs published.json queries.json
function benchmark(rows,qs){
 const norm=s=>String(s??"").normalize("NFKC").toLowerCase().replace(/제삼자/g,"제3자").replace(/[^가-힣a-z0-9]+/g," ").trim();
 const gram=s=>{const m=new Map();for(const w of norm(s).split(" ")){if(w.length<2)continue;const f=[`w:${w}`];for(let i=0;i<w.length-1;i++){f.push(`b:${w.slice(i,i+2)}`);if(i+2<w.length)f.push(`t:${w.slice(i,i+3)}`)}for(const g of f)m.set(g,(m.get(g)||0)+1)}return m};
 const doc=rows.map(r=>{const m=new Map();for(const [s,w] of [[r.title,4],[r.summary,2],[r.body.split("\n").filter(l=>l.trim()&&!/^>|^##|공식 판례|공식 원문|사후 검수|https?:\/\//.test(l.trim())).join(" "),1]])for(const [g,f] of gram(s))m.set(g,(m.get(g)||0)+w*f);return m});
 const df=new Map();for(const d of doc)for(const k of d.keys())df.set(k,(df.get(k)||0)+1);
 const vector=m=>{const x=new Map();let z=0;for(const [g,f] of m){const count=df.get(g)||0;if(!count||count>rows.length*.6)continue;const w=(1+Math.log(f))*Math.log(1+rows.length/count);x.set(g,w);z+=w*w}z=Math.sqrt(z)||1;for(const [g,w] of x)x.set(g,w/z);return x};
 const vectors=doc.map(vector);
 return qs.map(q=>{const v=vector(gram(q.query_text));const ranked=rows.map((r,i)=>{let s=0;for(const [g,w] of v)s+=w*(vectors[i].get(g)||0);return {id:Number(r.id),score:s}}).filter(x=>x.score>0).sort((a,b)=>b.score-a.score||a.id-b.id).slice(0,5);return {case_key:q.case_key,query_type:q.query_type,query_text:q.query_text,expected_revision_id:Number(q.expected_revision_id),ids:ranked.map(x=>x.id),rank:ranked.findIndex(x=>x.id===Number(q.expected_revision_id))+1}});
}
if(require.main===module){const fs=require('node:fs');console.log(JSON.stringify(benchmark(JSON.parse(fs.readFileSync(process.argv[2],'utf8')),JSON.parse(fs.readFileSync(process.argv[3],'utf8'))),null,2));}
module.exports={benchmark};
