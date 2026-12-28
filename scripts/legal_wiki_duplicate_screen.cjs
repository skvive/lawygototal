// Development-only candidate screening. Requires current active revision snapshot as JSON array. No automatic merges.
// node scripts/legal_wiki_duplicate_screen.cjs snapshot.json > candidates.json
function screen(rows){
const n=rows.length, K=32;
const norm=s=>String(s??"").normalize("NFKC").toLowerCase().replace(/제삼자/g,"제3자").replace(/휴대폰/g,"휴대전화").replace(/전자우편/g,"이메일").replace(/근로시간표/g,"근무표").replace(/성명/g,"이름").replace(/로마자/g,"영문").replace(/[^가-힣a-z0-9]+/g," ").trim();
const useful=r=>r.body.split(/\r?\n/).filter(s=>s.trim()&&!/^>|^##|검증 전|공식 원문|공식 판결문|법률 효과를 단정|법적 책임이나 권리|법률 결론이나 인용|https?:\/\//.test(s.trim())).flatMap(s=>s.split(/(?<=[.!?。])\s+|[;\n]/)).map(norm).filter(Boolean);
const lines=rows.map(useful),freq=new Map();for(const ls of lines)for(const s of new Set(ls))freq.set(s,(freq.get(s)||0)+1);
const gram=s=>{const a=[];for(const w of norm(s).split(" ")){if(w.length<2)continue;a.push("w:"+w);for(let j=0;j<w.length-1;j++){a.push("2:"+w.slice(j,j+2));if(j+2<w.length)a.push("3:"+w.slice(j,j+3));}}return a;};
const docs=rows.map((r,i)=>{const m=new Map();const add=(s,weight)=>{for(const g of gram(s))m.set(g,(m.get(g)||0)+weight)};add(r.title,4);add(r.summary,2);for(const l of lines[i])if((freq.get(l)||0)<=Math.max(3,n*.025))add(l,1);return m});
const df=new Map();for(const m of docs)for(const g of m.keys())df.set(g,(df.get(g)||0)+1);
const vocab=new Map();for(const [g,f] of df)if(f>=2&&f<=n*.25)vocab.set(g,vocab.size);
const vec=docs.map(m=>{let z=0;const ix=[],val=[];for(const [g,f] of m){const j=vocab.get(g);if(j===undefined)continue;const w=(1+Math.log(f))*Math.log(1+n/df.get(g));ix.push(j);val.push(w);z+=w*w;}z=Math.sqrt(z)||1;return {ix,val:val.map(w=>w/z)}});
const m=vocab.size;let state=20261201;function rand(){state^=state<<13;state^=state>>>17;state^=state<<5;return (state>>>0)/4294967296-.5}
const omega=new Float64Array(m*K);for(let i=0;i<omega.length;i++)omega[i]=rand();
function orth(a,r){for(let k=0;k<K;k++){for(let h=0;h<k;h++){let d=0;for(let i=0;i<r;i++)d+=a[i*K+k]*a[i*K+h];for(let i=0;i<r;i++)a[i*K+k]-=d*a[i*K+h]}let z=0;for(let i=0;i<r;i++)z+=a[i*K+k]**2;z=Math.sqrt(z)||1;for(let i=0;i<r;i++)a[i*K+k]/=z;}return a}
function mulA(B){const Y=new Float64Array(n*K);for(let i=0;i<n;i++){const v=vec[i];for(let t=0;t<v.ix.length;t++){const off=v.ix[t]*K,w=v.val[t];for(let k=0;k<K;k++)Y[i*K+k]+=w*B[off+k]}}return Y}
const Q=orth(mulA(omega),n),B=new Float64Array(m*K);
for(let i=0;i<n;i++){const v=vec[i];for(let t=0;t<v.ix.length;t++){const off=v.ix[t]*K,w=v.val[t];for(let k=0;k<K;k++)B[off+k]+=w*Q[i*K+k]}}
const L=mulA(orth(B,m));for(let i=0;i<n;i++){let z=0;for(let k=0;k<K;k++)z+=L[i*K+k]**2;z=Math.sqrt(z)||1;for(let k=0;k<K;k++)L[i*K+k]/=z}
const post=Array.from({length:m},()=>[]);for(let i=0;i<n;i++)for(let t=0;t<vec[i].ix.length;t++)post[vec[i].ix[t]].push([i,vec[i].val[t]]);
const pairs=[];let evaluated=0;const lex=new Float64Array(n);
for(let i=0;i<n;i++){lex.fill(0);for(let t=0;t<vec[i].ix.length;t++)for(const [j,w] of post[vec[i].ix[t]])if(j>i)lex[j]+=vec[i].val[t]*w;
for(let j=i+1;j<n;j++){evaluated++;let latent=0;for(let k=0;k<K;k++)latent+=L[i*K+k]*L[j*K+k];const l=lex[j],exact=rows[i].body_hash===rows[j].body_hash;let reason=exact?"exact_body":l>=.68?"lexical_high":l>=.30&&latent>=.88?"latent_candidate":null;if(reason)pairs.push({a:rows[i].id,b:rows[j].id,ra:rows[i].revision_id,rb:rows[j].revision_id,ha:rows[i].body_hash,hb:rows[j].body_hash,lex:+l.toFixed(6),latent:+latent.toFixed(6),reason,ta:rows[i].title,tb:rows[j].title,ca:rows[i].category,cb:rows[j].category})}}
return {n,evaluated,features:m,dim:K,empty:vec.filter(v=>!v.ix.length).length,pairs:pairs.sort((a,b)=>Math.max(b.lex,b.latent)-Math.max(a.lex,a.latent)||Number(a.a)-Number(b.a)||Number(a.b)-Number(b.b))}
}
if(require.main===module){const rows=JSON.parse(require('node:fs').readFileSync(process.argv[2],'utf8'));console.log(JSON.stringify(screen(rows),null,2))}
module.exports={screen};
