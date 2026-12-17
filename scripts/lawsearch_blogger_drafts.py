"""Approved first-party RSS -> Blogger drafts, never auto-publish. Dry-run default."""
import argparse, hashlib, html, json, os, re, urllib.request, urllib.parse
from pathlib import Path
from xml.etree import ElementTree as ET
SOURCE=re.compile(r'^https://lawygo\.lexid\.site/journal/articles/[0-9a-f]{32}$')
def digest(title,summary):
    return hashlib.sha256((title+'\n'+summary).encode()).hexdigest()
def candidates(xml,registry):
    if len(xml)>2_000_000:raise ValueError('RSS too large')
    if registry.get('schema')!=1:raise ValueError('Unknown approval registry')
    root=ET.fromstring(xml); approved={}
    for x in registry.get('items',[]):
        if x.get('reviewed') is True and x.get('redistribution_allowed') is True and x.get('legal_reviewer') and x.get('reviewed_at') and SOURCE.fullmatch(x.get('url','')):
            approved[x['url']]=x
    seen=set();out=[]
    for item in root.findall('./channel/item'):
        url=(item.findtext('link') or '').strip()
        title=(item.findtext('title') or '').strip()
        summary=(item.findtext('description') or '').strip()
        a=approved.get(url)
        if url in seen or not a or not title or not summary or len(title)>180 or len(summary)>1500:continue
        if a.get('sha256')!=digest(title,summary):continue
        seen.add(url);out.append({'key':url+'#'+a['sha256'],'title':title,'content':'<p>'+html.escape(summary)+'</p><p><a href="'+html.escape(url,quote=True)+'">공식 원문 확인</a></p><p><a href="https://lawygo.lexid.site/p/lawsearch">로서치 법률 분야 탐색</a></p>'})
    return out
def save(state,path):
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf-8');os.replace(tmp,path)
def main():
    p=argparse.ArgumentParser();p.add_argument('--rss',type=Path,required=True);p.add_argument('--registry',type=Path,required=True);p.add_argument('--state',type=Path,default=Path('lawsearch-blogger-state.json'));p.add_argument('--blog-id');p.add_argument('--apply',action='store_true');a=p.parse_args()
    rows=candidates(a.rss.read_bytes(),json.loads(a.registry.read_text(encoding='utf-8')))
    if not a.apply:
        print(json.dumps({'mode':'dry-run','eligible_drafts':len(rows),'titles':[r['title'] for r in rows]},ensure_ascii=False));return
    token=os.getenv('LAWSEARCH_BLOGGER_OAUTH_TOKEN','')
    if not token or not a.blog_id or not re.fullmatch(r'[0-9]+',a.blog_id):raise SystemExit('Verified Blogger ID and OAuth required')
    # Single-writer exclusive lock. An uncertain pending request must be reconciled manually.
    lock=a.state.with_suffix(a.state.suffix+'.lock')
    fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
    try:
        state=json.loads(a.state.read_text()) if a.state.exists() else {}
        for r in rows:
            key=a.blog_id+'|'+r['key']
            if key in state:continue
            state[key]={'status':'pending'};save(state,a.state)
            endpoint='https://www.googleapis.com/blogger/v3/blogs/'+a.blog_id+'/posts?isDraft=true'
            req=urllib.request.Request(endpoint,data=json.dumps({'title':r['title'],'content':r['content']}).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'},method='POST')
            with urllib.request.urlopen(req,timeout=30) as response:posted=json.load(response)
            state[key]={'status':'draft','post_id':posted['id']};save(state,a.state)
    finally:lock.unlink(missing_ok=True)
if __name__=='__main__':main()
