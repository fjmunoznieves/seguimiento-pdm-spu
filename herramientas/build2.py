import openpyxl, json, re, collections
wb=openpyxl.load_workbook('/tmp/claude-0/w/rc/out/B2.xlsx',read_only=True,data_only=True)
f=lambda v: float(v) if v not in (None,'') else None
def rows(name,start,end):
    out=[];E=S=P=None
    for r in wb[name].iter_rows(min_row=start,max_row=end,values_only=True):
        if r[1]: E=str(r[1]).strip()
        if r[2]: S=str(r[2]).strip()
        if r[5]: P=str(r[5]).strip()
        if not r[6]: continue
        out.append((E,S,P,str(r[6]).strip(),str(r[7]).strip(),r))
    return out
progs={}
for E,S,P,cod,nom,r in rows('A.4',5,60):
    # I..K = idx 8..10 ; N..P idx 13..15 ; R idx 17
    progs[cod]=dict(cod=cod,p=P,nombre=nom.strip(),sec=S,fpct=[f(r[8]),f(r[9]),f(r[10])],inc=[f(r[13]) or 0,f(r[14]) or 0,f(r[15]) or 0],a26=f(r[17]))
for E,S,P,cod,nom,r in rows('A.6',4,60):
    if cod in progs:
        g=lambda i: f(r[i]) or 0
        progs[cod]['fin']=dict(pf=[g(8),g(13),g(18)],comp=[g(9),g(14),g(19)],ob=[g(10),g(15),g(20)],pag=[g(11),g(16),g(21)])
for p in progs.values():
    i=p['inc']; p['a24']=i[0]; p['a25']=i[0]+i[1]
    p.setdefault('fin',dict(pf=[0]*3,comp=[0]*3,ob=[0]*3,pag=[0]*3))
print(len(progs), sum(1 for p in progs.values() if 'fin' in p))
site=json.load(open('site/data.json'))
# indicators -> program code
for i in site['ind']:
    m=re.search(r'\((\d+)\)\s*$',i['programa']); i['pcod']=m.group(1) if m else None
pc=collections.Counter(i['pcod'] for i in site['ind'])
missing=[c for c in pc if c not in progs]; print('prog no en matriz',missing, [ (c,pc[c]) for c in missing])
print('progs sin ind',[c for c in progs if c not in pc])
def agg(ps):
    F={k:[sum(p['fin'][k][y] for p in ps) for y in range(3)] for k in ('pf','comp','ob','pag')}
    return F
for s in site['sec']:
    ps=[p for p in progs.values() if p['sec']==s['id']]
    s['fin']=agg(ps); s['progs']=[p['cod'] for p in ps]
for k,e in enumerate(site['est']):
    e['fin']=agg([p for p in progs.values() if p['sec'] in e['sectores']])
tot=agg(list(progs.values()))
print({k:round(sum(v)/1e9,1) for k,v in tot.items()})
site['total']['fin']=tot
site['prog']=list(progs.values())
json.dump(site,open('data2.json','w'),ensure_ascii=False)
