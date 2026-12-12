import json, re, collections
from fbkey import key
raw=json.load(open('raw.json')); posts=json.load(open('posts.json'))
secs=raw['sec']
def sec_of(name):
    n=re.sub(r'^Sector\s+','',name); n=re.sub(r'\s*\(.*$','',n).strip().lower()
    for s in secs:
        if s['nombre'].lower()==n: return s['id']
    for s in secs:
        if s['nombre'].lower()[:12]==n[:12]: return s['id']
    return None
inds=[]
for i in raw['inds']:
    acts=[]; pend=[]
    for b in i['actividades']:
        if b['texto'] and not b['ev']:
            pend.append(b); continue
        if b['texto']: pend.append(b)
        clase=(pend[0]['clase'] if pend else b['clase'])
        textos=[p['texto'] for p in pend if p['texto']]
        fotos=[];docs=[];otros=[]
        for e in b['ev']:
            if e['tipo']=='facebook':
                p=posts.get(key(e['url']))
                fotos.append(dict(url=e['url'],fecha=e['desc'],img=p['img'] if p else []))
            elif e['tipo']=='documento': docs.append(dict(url=e['url'],desc=e['desc']))
            else: otros.append(e['desc'])
        acts.append(dict(clase=clase,textos=textos,fotos=fotos,docs=docs,otros=otros)); pend=[]
    for p in pend: acts.append(dict(clase=p['clase'],textos=[p['texto']],fotos=[],docs=[],otros=[]))
    prog=re.sub(r'^Programa\s+','',i['programa'])
    inds.append(dict(n=i['n'],nombre=i['nombre'][0].upper()+i['nombre'][1:],cod=i['cod'],producto=i['producto'],meta=i['meta'].replace('\n',' · '),unidad=i['unidad'],
        sec=sec_of(i['sector']),programa=prog,responsable=i['responsable'],act=acts))
miss=[i['n'] for i in inds if not i['sec']]
print('sin sector',miss)
est=raw['est']; tot=est[-1]; est=est[:-1]
for k,e in enumerate(est):
    e['id']=f'E{k+1}'
    ss=[s for s in secs if s['est']==k]
    e['fin']={f:[sum((s['fin'] or {}).get(f,[0,0,0])[y] for s in ss) for y in range(3)] for f in ('pf','disp','ob','pag')}
    e['sectores']=[s['id'] for s in ss]
data=dict(corte='30 de septiembre de 2026',total=tot,est=est,sec=secs,ind=inds)
json.dump(data,open('site/data.json','w'),ensure_ascii=False,separators=(',',':'))
c=collections.Counter(a['clase'] for i in inds for a in i['act'])
print(c, sum(len(f['img']) for i in inds for a in i['act'] for f in a['fotos']))
print(tot)
import os; print(os.path.getsize('site/data.json')//1024,'KB')
print(json.dumps(inds[0]['act'][:2],ensure_ascii=False)[:800])
