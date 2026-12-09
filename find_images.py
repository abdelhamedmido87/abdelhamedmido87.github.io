import json,subprocess,urllib.parse,re,sys

devs=json.load(open('/tmp/devs.json',encoding='utf-8'))
def dn(d):
    n=d['name']; b=d['brand']
    return n if b.lower() in n.lower() else b+' '+n
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())

prio=['Apple','Samsung','Xiaomi','Honor','Realme','Vivo','Oppo','Tecno','Infinix','OnePlus','Nothing','Google','Motorola','Nokia','Huawei']
devs.sort(key=lambda d:(prio.index(d['brand']) if d['brand'] in prio else 99, -d['ram']))
top=[d for d in devs if d['brand'] in prio][:50]

def api(q):
    u=('https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search'
       '&gsrsearch='+urllib.parse.quote('filetype:bitmap '+q)+'&gsrnamespace=6&gsrlimit=6'
       '&prop=imageinfo&iiprop=url|extmetadata|size')
    out=subprocess.run(['curl','-s','-A','techbelgeneh/1.0 (contact: site owner)','--max-time','25',u],capture_output=True,text=True).stdout
    try: return json.loads(out).get('query',{}).get('pages',{})
    except Exception: return {}

res=[]
for d in top:
    name=dn(d)
    pages=api(name)
    best=None
    key=norm(name)
    for p in pages.values():
        t=p.get('title','')
        if key not in norm(t): continue
        ii=p.get('imageinfo',[{}])[0]
        md=ii.get('extmetadata',{})
        lic=md.get('LicenseShortName',{}).get('value','')
        if not lic: continue
        best=dict(model=name,id=d['id'],file=t,url=ii.get('url'),w=ii.get('width'),h=ii.get('height'),lic=lic,
                  page='https://commons.wikimedia.org/wiki/'+urllib.parse.quote(t.replace(' ','_')),
                  artist=re.sub('<[^>]+>','',md.get('Artist',{}).get('value',''))[:80])
        break
    res.append(best or dict(model=name,id=d['id'],file=None))
    print(('OK  ' if best else 'MISS'),name,'|',(best['file'] if best else ''),'|',(best['lic'] if best else ''))
json.dump(res,open('/tmp/commons.json','w'),ensure_ascii=False,indent=1)
print('hits',sum(1 for r in res if r['file']),'of',len(res))
