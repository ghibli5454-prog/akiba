import json, re, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit
JST=timezone(timedelta(hours=9))
now=datetime.now(JST)
p=Path('index.html')
s=p.read_text(encoding='utf-8')
m=re.search(r'(<script\b[^>]*\bid=["\']news-data["\'][^>]*>)(.*?)(</script>)',s,re.S)
if not m: raise RuntimeError('news-data not found')
data=json.loads(m[2]); items={n['url']:n for n in data['items']}
# Official publisher press releases, distributed through PR TIMES RSS.
feeds=[('https://prtimes.jp/companyrdf.php?company_id=7785','イマジカインフォス発表'),('https://prtimes.jp/companyrdf.php?company_id=4702','朝日新聞出版発表')]
keywords=('漫画','マンガ','コミック','アニメ','薬屋','推し活','フィギュア')
for url,source in feeds:
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'AKIBA-News/1.0'}),timeout=30) as r: root=ET.fromstring(r.read(4000000))
        for node in root.findall('.//item')+root.findall('.//{http://purl.org/rss/1.0/}item'):
            fields={c.tag.split('}')[-1]: (c.text or '').strip() for c in node}
            title=fields.get('title',''); link=fields.get('link',''); raw=fields.get('pubDate') or fields.get('date')
            if not raw or not any(k in title for k in keywords): continue
            try: dt=parsedate_to_datetime(raw)
            except ValueError: dt=datetime.fromisoformat(raw.replace('Z','+00:00'))
            if dt.tzinfo is None: continue
            dt=dt.astimezone(JST)
            if not now-timedelta(days=30)<=dt<=now: continue
            u=urlsplit(link)
            if u.scheme!='https' or u.hostname!='prtimes.jp': continue
            if link not in items and not any(n['title']==title for n in items.values()): items[link]={'date':dt.date().isoformat(),'tag':'公式発表','title':title,'source':source,'url':link}
    except Exception as e: print(f'Feed failed: {source}: {e}')
    else: print(f'Feed parsed: {source}'); data['updated']=now.date().isoformat()
data['items']=sorted(items.values(),key=lambda n:n['date'],reverse=True)[:30]
new=s[:m.start(2)]+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+s[m.end(2):]
if new!=s: p.write_text(new,encoding='utf-8')
