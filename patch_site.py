import json,re,os
pages=json.load(open('/tmp/vspages.json',encoding='utf-8'))
os.chdir('/downloads/repo')

# 1. quiet amazon buttons + link block styles on vs pages
s=open('build_vs.py',encoding='utf-8').read()
if 'a.buy.q' not in s:
    s=s.replace("ul.vslist{margin:.6rem 0",".vswrap a.buy,a.buy.q{display:inline-block;background:#fff;color:#137a3f;border:1px solid #dfe5e2;border-radius:10px;padding:9px 14px;font-weight:600;text-decoration:none;font-size:.9rem;box-shadow:none;margin:4px 0}.vswrap a.buy:hover,a.buy.q:hover{background:#f3f7f5}ul.vslist{margin:.6rem 0")
    open('build_vs.py','w',encoding='utf-8').write(s)

# 2. links block on phones.html
h=open('phones.html',encoding='utf-8').read()
h=re.sub(r'<style id="vsstyle">.*?</style>','',h,flags=re.S)
h=re.sub(r'<section class="vslinks".*?</section>','',h,flags=re.S)
block='<style id="vsstyle">.vslinks{margin:2rem 0}.vslinks ul{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:8px}.vslinks a{display:block;background:#fff;border:1px solid var(--line);border-radius:10px;padding:10px 12px;color:inherit;text-decoration:none;font-size:.92rem}.vslinks a:hover{border-color:var(--acc)}@media(prefers-color-scheme:dark){.vslinks a{background:#101b17}}</style>'
block+='<section class="vslinks"><h2>الفرق بين جهازين متقاربين</h2><ul>'
for p in pages:
    block+='<li><a href="%s">الفرق بين %s و %s</a></li>'%(p['fn'],p['a'],p['b'])
block+='</ul><p class="meta">صفحات مقارنة سريعة توضح الفروق الحقيقية فقط، والمواصفات المتطابقة بتتجمّع في سطر واحد.</p></section>'
h=h.replace('<div class="cbar" id="cbar" hidden>',block+'<div class="cbar" id="cbar" hidden>',1)
open('phones.html','w',encoding='utf-8').write(h)

# 3. sitemap
sm=open('sitemap.xml',encoding='utf-8').read()
add=''
for p in pages:
    u='https://abdelhamedmido87.github.io/'+p['fn']
    if u in sm: continue
    add+='  <url><loc>%s</loc><lastmod>2026-12-07</lastmod></url>\n'%u
sm=sm.replace('</urlset>',add+'</urlset>')
open('sitemap.xml','w',encoding='utf-8').write(sm)

# 4. search index
idx=json.load(open('search-index.json',encoding='utf-8'))
have={e['u'] for e in idx}
for p in pages:
    if p['fn'] in have: continue
    idx.append({"u":p['fn'],"t":p['title'],"d":"فروق المواصفات بين %s و%s من غير أسعار."%(p['a'],p['b']),"k":"الفرق بين جهازين"})
json.dump(idx,open('search-index.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('sitemap urls',sm.count('<url>'),'index entries',len(idx),'links block',h.count('vslinks'))
