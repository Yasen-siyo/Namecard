#!/usr/bin/env python3
"""Run: python sync-main-cast.py [path/to/index.html]. No network required."""
import base64, csv, hashlib, json, re, sys
from pathlib import Path
base=Path(__file__).resolve().parent
page=Path(sys.argv[1]) if len(sys.argv)>1 else base/'index.html'
catalog=json.loads((base/'oshi-main-cast.json').read_text(encoding='utf-8'))
ids=set(); members=catalog['members']
for e in catalog['events']:
    if e['event_id'] in ids: raise ValueError('Duplicate event ID: '+e['event_id'])
    ids.add(e['event_id'])
    for m in e['main_performers'] + e.get('guest_performers',[]):
        if m not in members: raise ValueError('Unknown member: '+m)
html=page.read_text(encoding='utf-8')
page_ids=set(re.findall(r'class="archive-event"[^>]*data-id="([^"]+)"',html))
if page_ids != ids: raise ValueError('Timeline/catalog event IDs differ: '+str(page_ids ^ ids))
payload=json.dumps(catalog,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
block='<script id="oshi-main-cast-data" type="application/json">'+payload+'</script>'
html=re.sub(r'<script id="oshi-main-cast-data"[^>]*>[\s\S]*?</script>','',html)
code='''<script id="oshi-event-emphasis">
(()=>{
 const catalog=JSON.parse(document.getElementById('oshi-main-cast-data').textContent);
 const cast=new Map(catalog.events.map(e=>[e.event_id,new Set([...e.main_performers,...(e.guest_performers||[])])]));
 const events=[...document.querySelectorAll('.archive-event')];
 function update(key){
   for(const el of events){
     const match=cast.get(el.dataset.id)?.has(key)===true;
     el.classList.toggle('is-oshi-event',match);
     if(match) el.dataset.highlightMember=key;
     else delete el.dataset.highlightMember;
   }
 }
 window.addEventListener('oshi-theme-change',e=>update(e.detail.key));
 update(keys[active]);
})();
</script>'''
html,n=re.subn(r'<script id="oshi-event-emphasis">[\s\S]*?</script>',lambda _:block+code,html)
if n!=1: raise ValueError('Expected one highlight script')
# Refresh hashes after editing the page's executable scripts.
scripts = re.findall(r'<script(?: id="oshi-event-emphasis")?>(.*?)</script>', html, re.S)
if len(scripts) != 3:
    raise ValueError('Review executable scripts before updating CSP')
hashes = []
for script in scripts:
    digest = hashlib.sha256(script.encode('utf-8')).digest()
    hashes.append("'sha256-" + base64.b64encode(digest).decode('ascii') + "'")
html, count = re.subn(r'(<meta http-equiv="Content-Security-Policy" content="[^"]*?script-src )[^;"]+',
                      lambda match: match[1] + ' '.join(hashes), html)
if count != 1:
    raise ValueError('Expected one script-src directive in the CSP')
page.write_text(html,encoding='utf-8')
with (base/'oshi-main-cast.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f)
    out.writerow(['event_id','날짜','행사명(원어)','참가 범위','메인 출연진','main_member_keys','게스트 출연진','guest_member_keys','게스트 확인 상태','근거 구분','출처 URL','비고'])
    for e in catalog['events']:
        out.writerow([e['event_id'],e['date'],e['title'],e['attended_scope'],' / '.join(members[m] for m in e['main_performers']),' '.join(e['main_performers']),' / '.join(members[m] for m in e.get('guest_performers',[])),' '.join(e.get('guest_performers',[])),e.get('guest_status','not_reviewed'),e['basis'],' | '.join(e['source_urls']),e['notes']])
print(f'Synced {len(ids)} events; {len(members)} member IDs. HTML + CSV updated.')
