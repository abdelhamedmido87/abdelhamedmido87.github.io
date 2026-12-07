import re,json,html

h=open('phones.html',encoding='utf-8').read()
head=h[:h.find('<main>')]
body_open=re.search(r'<body class="v8">',head).end()
header=head[body_open:]
VSSTYLE='<style>.vswrap{overflow-x:auto;margin:1rem 0}table.vs{width:100%;border-collapse:collapse;background:#fff;border:1px solid #dfe5e2;border-radius:12px;overflow:hidden;font-size:.95rem}table.vs th,table.vs td{padding:10px 12px;border-bottom:1px solid #eef1ef;text-align:start;vertical-align:top}table.vs thead th{background:#f6f8f7;font-size:.9rem;color:#3d4a44}table.vs tbody th{font-weight:600;color:#3d4a44;width:26%}.vswrap a.buy,a.buy,a.buy.q{display:inline-block;background:#fff;color:#137a3f;border:1px solid #dfe5e2;border-radius:10px;padding:9px 14px;font-weight:600;text-decoration:none;font-size:.9rem;box-shadow:none;margin:4px 0}.vswrap a.buy:hover,a.buy:hover,a.buy.q:hover{background:#f3f7f5}h1.vsh1{display:block;margin:.2rem 0 1rem}h1.vsh1 .h1a{display:block;font-size:1.6rem;line-height:1.5}h1.vsh1 .h1b{display:block;direction:ltr;text-align:right;unicode-bidi:isolate;font-size:1.12rem;font-weight:700;color:#3d4a44;margin-top:4px}@media(max-width:600px){h1.vsh1 .h1a{font-size:1.35rem}h1.vsh1 .h1b{font-size:1rem}}.hero.disc{margin:1rem 0}ul.vslist{margin:.6rem 0;padding-inline-start:1.2rem;line-height:1.9}ul.vslist li{margin:.2rem 0}table.vs td.best{background:#eaf7ef;font-weight:700}table.vs .tick{color:#137a3f}table.vs tr.samerow td{color:#7b8580;font-size:.86rem}@media(prefers-color-scheme:dark){table.vs{background:#101b17;border-color:#22322c}table.vs th,table.vs td{border-color:#22322c}table.vs thead th{background:#16241f;color:#cfd8d4}table.vs tbody th{color:#cfd8d4}table.vs td.best{background:#17352a}}</style>'
footer='<footer><p>المواصفات منقولة من صفحات الشركات المصنّعة وجداول المنتجات وقد تتغير، راجع صفحة المنتج قبل الشراء.</p><p><a href="affiliate-disclosure.html">إفصاح الروابط</a> · <a href="privacy.html">الخصوصية</a> · <a href="credits.html">مصادر الصور</a> · <a href="contact.html">تواصل معنا</a> · <a href="methodology.html">طريقتنا ومصادرنا</a></p><p>© 2026 تك بالجنيه</p></footer></body></html>'
devs=json.load(open('/tmp/devs.json',encoding='utf-8'))

def cam(d):
    m=re.search(r'(\d+(?:\.\d+)?)\s*MP',d['cam']); return float(m.group(1)) if m else 0
for d in devs: d['camp']=cam(d)

def tier(t):
    t=(t or '').lower()
    if re.search(r'snapdragon 8|dimensity 9|dimensity 8|tensor g',t): return 5
    if re.search(r'snapdragon 7|dimensity 7|exynos 1',t): return 4
    if re.search(r'snapdragon 6|helio g9|dimensity 6|unisoc t7',t): return 3
    if re.search(r'snapdragon 4|helio g8|helio g7|unisoc t6|unisoc t5',t): return 2
    return 0
for d in devs: d['tier']=tier(d['cpu'])

def slug(s):
    s=re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
    return s or 'x'

def norm(d):
    n=d['name'].lower()
    for pre in (d['brand'].lower(),'galaxy','redmi','poco'):
        if n.startswith(pre+' '): n=n[len(pre)+1:]
    return re.sub(r'[^a-z0-9]+','',n)
uniq={}
for d in devs:
    k=(d['brand'].lower(),norm(d))
    if k not in uniq: uniq[k]=d
devs=list(uniq.values())
byb={}
for d in devs: byb.setdefault(d['brand'],[]).append(d)
def dn(d):
    n=d['name']; b=d['brand']
    if b.lower() in n.lower(): return n
    return b+' '+n

def tokens(d):
    return set(re.findall(r'[a-z0-9]+',(d['brand']+' '+d['name']).lower()))
cands=[]
for b,lst in byb.items():
    for i in range(len(lst)):
        for j in range(i+1,len(lst)):
            a,c=lst[i],lst[j]
            if norm(a)==norm(c): continue
            sc=(abs(a['ram']-c['ram'])/4*2.0+abs(a['batt']-c['batt'])/1000*1.5+
                abs(a['hz']-c['hz'])/90*1.0+abs(a['camp']-c['camp'])/50*1.0+
                abs(a['inch']-c['inch'])/1.0*1.0+abs(a['tier']-c['tier'])*1.5+
                (0.0 if a['g5']==c['g5'] else 0.4))
            ta,tc=tokens(a),tokens(c)
            sc-=len(ta&tc)*0.6
            cands.append((sc,a,c))
cands.sort(key=lambda x:x[0])
seen=set(); use={}; chosen=[]
for sc,a,c in cands:
    if use.get(a['id'],0)>=2 or use.get(c['id'],0)>=2: continue
    k=tuple(sorted([a['id'],c['id']]))
    if k in seen: continue
    seen.add(k); chosen.append((a,c))
    use[a['id']]=use.get(a['id'],0)+1; use[c['id']]=use.get(c['id'],0)+1
    if len(chosen)>=20: break

def diff_rows(a,b):
    rows=[]
    def add(label,ta,tb,va,vb,mark=True):
        if ta==tb: return
        rows.append(dict(l=label,ta=ta,tb=tb,va=va,vb=vb,mark=mark))
    add('الشاشة',a['screen'],b['screen'],a['inch']*10+a['hz']/30,b['inch']*10+b['hz']/30)
    add('البطارية',a['battery'],b['battery'],a['batt'],b['batt'])
    add('الكاميرا',a['cam'],b['cam'],a['camp'],b['camp'])
    add('الرام/التخزين','%s جيجا'%a['ram'],'%s جيجا'%b['ram'],a['ram'],b['ram'])
    add('المعالج',a['cpu'],b['cpu'],a['tier'],b['tier'])
    add('5G','يدعم' if a['g5']=='1' else 'لا','يدعم' if b['g5']=='1' else 'لا',int(a['g5']),int(b['g5']))
    return rows

def same_rows(a,b):
    same=[]
    pairs=[('الشاشة',a['screen'],b['screen']),('البطارية',a['battery'],b['battery']),('الكاميرا',a['cam'],b['cam']),
           ('الرام/التخزين','%s جيجا'%a['ram'],'%s جيجا'%b['ram']),('المعالج',a['cpu'],b['cpu']),
           ('5G','يدعم' if a['g5']=='1' else 'لا','يدعم' if b['g5']=='1' else 'لا')]
    for label,x,y in pairs:
        if x==y: same.append('%s: %s'%(label,x))
    return same

def summary(a,b,rows):
    s=[]
    for r in rows:
        if r['l']=='البطارية' and abs(r['va']-r['vb'])>=300:
            w,o=(a,b) if r['va']>r['vb'] else (b,a)
            s.append('بطارية %s أكبر بـ %d mAh من %s.'%(dn(w),abs(r['va']-r['vb']),dn(o)))
        elif r['l']=='الكاميرا' and abs(r['va']-r['vb'])>=8:
            w,o=(a,b) if r['va']>r['vb'] else (b,a)
            s.append('كاميرا %s أعلى دقة (%gMP مقابل %gMP).'%(dn(w),max(r['va'],r['vb']),min(r['va'],r['vb'])))
        elif r['l']=='الشاشة':
            w,o=(a,b) if r['va']>r['vb'] else (b,a)
            s.append('شاشة %s أكبر/أسرع (%sHz و%g إنش).'%(dn(w),w['hz'],w['inch']))
        elif r['l']=='5G' and r['va']!=r['vb']:
            w=a if r['va']>r['vb'] else b
            s.append('%s بيدعم 5G والتاني لأ.'%dn(w))
    if not s: s.append('الفروق بينهم في التفاصيل الصغيرة، والاتنين متقاربين جدًا في الفئة.')
    return s[:3]

def amz(name):
    return 'https://www.amazon.eg/s?k=%s&amp;tag=techbelgeneh8-21'%name.replace(' ','+')

pages=[]
used=set()
for a,b in chosen:
    fn='vs-%s-vs-%s.html'%(slug(dn(a)),slug(dn(b)))
    n=2
    base=fn[:-5]
    while fn in used:
        fn='%s-%d.html'%(base,n); n+=1
    used.add(fn)
    rows=diff_rows(a,b); same=same_rows(a,b)
    title='الفرق بين %s و %s | تك بالجنيه'%(dn(a),dn(b))
    desc='فروق المواصفات بين %s و%s من غير أسعار: الشاشة والبطارية والكاميرا والمعالج.'%(dn(a),dn(b))
    body='<main>\n'
    body+='<h1 class="vsh1"><span class="h1a">الفرق بين</span><span class="h1b" dir="ltr">%s</span><span class="h1b" dir="ltr">%s</span></h1>\n'%(html.escape(dn(a)),html.escape(dn(b)))
    body+='<p class="lead">مقارنة بين %s و%s من كتالوجنا. الفروق الحقيقية بينهم تحت، من غير أسعار.</p>\n'%(
        html.escape(dn(a)),html.escape(dn(b)))
    DISC='<div class="hero disc"><p><strong>إفصاح:</strong> أزرار «دوّر على Amazon.eg» في الصفحة دي روابط شراكة (Amazon.eg Associates). لو اشتريت من خلالها ممكن نكسب عمولة من أمازون من غير ما السعر عندك يزيد. بصفتنا شركاء في برنامج أمازون أسوشيتس، بنكسب عمولة من المشتريات المؤهلة.</p><p class="meta" dir="ltr">As an Amazon Associate we earn from qualifying purchases.</p></div>\n'
    body+='<h2>الخلاصة</h2>\n<ul class="vslist">'+''.join('<li>%s</li>'%html.escape(x) for x in summary(a,b,rows))+'</ul>\n'
    body+='<h2>الفروق</h2>\n<div class="vswrap"><table class="vs"><thead><tr><th>المواصفة</th><th>%s</th><th>%s</th></tr></thead><tbody>\n'%(html.escape(dn(a)),html.escape(dn(b)))
    if not rows:
        body+='<tr><td colspan="3">المواصفات الأساسية متطابقة.</td></tr>\n'
    for r in rows:
        ba=r['mark'] and r['va']>r['vb']
        bb=r['mark'] and r['vb']>r['va']
        ta=html.escape(r['ta'])+(' <span class="tick">✔</span>' if ba else '')
        tb=html.escape(r['tb'])+(' <span class="tick">✔</span>' if bb else '')
        body+='<tr><th scope="row">%s</th><td%s>%s</td><td%s>%s</td></tr>\n'%(r['l'],' class="best"' if ba else '',ta,' class="best"' if bb else '',tb)
    if same:
        body+='<tr class="samerow"><th scope="row">متطابق</th><td colspan="2">%s</td></tr>\n'%html.escape(' · '.join(same))
    body+='</tbody></table></div>\n'
    body+='<p class="meta">مصدر المواصفات: صفحات الشركات المصنّعة وجداول المنتجات · آخر تحديث 7 ديسمبر 2026</p>\n'
    body+='<div class="row">'
    body+='<a class="buy" rel="sponsored nofollow noopener" target="_blank" href="%s">%s على أمازون</a><span class="discnote">رابط عمولة</span>'%(amz(a['name']),html.escape(dn(a)))
    body+='<a class="buy" rel="sponsored nofollow noopener" target="_blank" href="%s">%s على أمازون</a><span class="discnote">رابط عمولة</span>'%(amz(b['name']),html.escape(dn(b)))
    body+='</div>\n'
    body+='<p><a href="phones.html#%s">كارت %s في الكتالوج</a> · <a href="phones.html#%s">كارت %s</a> · <a href="phones.html">المقارنة الكاملة لكل الموبايلات</a></p>\n'%(
        a['id'],html.escape(dn(a)),b['id'],html.escape(dn(b)))
    body+=DISC+'\n'
    body+='</main>\n'
    for nm in (dn(a),dn(b)):
        e=html.escape(nm)
        body=body.replace(e,'<bdi>'+e+'</bdi>')
    page=head.replace('<title>كتالوج الموبايلات في مصر | تك بالجنيه</title>','<title>%s</title>'%html.escape(title))
    page=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="%s">'%html.escape(desc),page,count=1)
    page=re.sub(r'<meta property="og:title" content="[^"]*">','<meta property="og:title" content="%s">'%html.escape(title),page,count=1)
    page=re.sub(r'<meta property="og:description" content="[^"]*">','<meta property="og:description" content="%s">'%html.escape(desc),page,count=1)
    page=re.sub(r'<meta property="og:url" content="[^"]*">','<meta property="og:url" content="https://abdelhamedmido87.github.io/%s">'%fn,page,count=1)
    page=page.replace(' aria-current="page"','')
    page=page.replace('<link rel="stylesheet" href="style.css?v=9">','<link rel="stylesheet" href="style.css?v=9"><link rel="canonical" href="https://abdelhamedmido87.github.io/%s">%s'%(fn,VSSTYLE))
    page+=body+footer
    open(fn,'w',encoding='utf-8').write(page)
    pages.append(dict(fn=fn,title=title,a=dn(a),b=dn(b),ida=a['id'],idb=b['id']))
json.dump(pages,open('/tmp/vspages.json','w'),ensure_ascii=False,indent=1)
print(len(pages))
for p in pages: print(p['fn'],'|',p['a'],'vs',p['b'])
