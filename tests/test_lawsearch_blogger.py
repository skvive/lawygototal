import xml.etree.ElementTree as ET
from pathlib import Path
from scripts.lawsearch_blogger_drafts import candidates,digest
ROOT=Path(__file__).resolve().parents[1]
def test_xml_and_empty_registry():
    ET.parse(ROOT/'templates/lawsearch/blogger-theme.xml')
    assert candidates(b'<rss><channel/></rss>',{'schema':1,'items':[]})==[]
def test_only_exact_approved_first_party_item():
    url='https://lawygo.lexid.site/journal/articles/'+'a'*32
    xml=('<rss><channel><item><link>'+url+'</link><title>Guide</title><description>Summary &amp; notes</description></item><item><link>https://example.com/fake</link><title>Fake</title><description>External</description></item></channel></rss>').encode()
    entry={'url':url,'reviewed':True,'redistribution_allowed':True,'legal_reviewer':'reviewer','reviewed_at':'2026-12-10','sha256':digest('Guide','Summary & notes')}
    result=candidates(xml,{'schema':1,'items':[entry]})
    assert len(result)==1 and 'Summary &amp; notes' in result[0]['content']
    assert candidates(xml,{'schema':1,'items':[{**entry,'redistribution_allowed':False}]})==[]
    assert candidates(xml,{'schema':1,'items':[{**entry,'sha256':'wrong'}]})==[]
