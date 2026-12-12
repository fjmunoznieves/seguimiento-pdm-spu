import docx, json, re
from docx.oxml.ns import qn
SRC='/mnt/user-data/outputs/Informe_Cum_PDM_SPU_Corte_Sep_26_v3.docx'
d=docx.Document(SRC); rels=d.part.rels
def money(s):
    s=s.replace('$','').replace('.','').strip(); return int(s) if s.isdigit() else 0
def pct(s):
    s=s.replace('%','').replace(',','.').strip()
    try: return float(s)
    except: return None
T=d.tables
est=[]
for r in T[2].rows[1:]:
    c=[x.text for x in r.cells]; est.append(dict(nombre=c[0],ind=int(c[1]),a24=pct(c[2]),a25=pct(c[3]),a26=pct(c[4]),nivel=c[5]))
sec=[]
EMAP={**{f'S{i}':0 for i in range(1,8)},**{f'S{i}':1 for i in (8,9,10)},**{f'S{i}':2 for i in (11,12,13)},'S14':3}
for r in T[3].rows[1:]:
    c=[x.text for x in r.cells]; sec.append(dict(id=c[0],cod=c[1],nombre=c[2],ind=int(c[3]),a24=pct(c[4]),a25=pct(c[5]),a26=pct(c[6]),nivel=c[7],est=EMAP[c[0]]))
fin={}
for r in T[5].rows[1:]:
    c=[x.text for x in r.cells]; sid=c[0].split()[0]
    fin[sid]=dict(pf=[money(c[1]),money(c[4]),money(c[7])],disp=[money(c[2]),money(c[5]),money(c[8])],ob=[money(c[3]),money(c[6]),money(c[9])])
for r in T[6].rows[1:]:
    c=[x.text for x in r.cells]; sid=c[0].split()[0]
    if sid in fin: fin[sid]['pag']=[money(c[1]),money(c[2]),money(c[3])]
for s in sec: s['fin']=fin.get(s['id'])
def segs(p):
    out=[]
    for ch in p._p:
        if ch.tag==qn('w:hyperlink'):
            rid=ch.get(qn('r:id')); url=rels[rid].target_ref if rid in rels else None
            out.append(('L',''.join(t.text or '' for t in ch.iter(qn('w:t'))),url))
        elif ch.tag==qn('w:r'):
            out.append(('T',''.join(t.text or '' for t in ch.iter(qn('w:t'))),None))
    return out
def evidencias(p):
    s=segs(p); ev=[]; cur=None; kind=None
    full=''.join(x[1] for x in s)
    for typ,txt,url in s:
        if typ=='L' and 'evidencia' in txt.lower():
            cur=dict(n=re.sub(r'\D','',txt),url=url,desc=''); ev.append(cur)
        elif cur is not None:
            cur['desc']+=txt
    for e in ev:
        e['desc']=re.split(r'[;·]',e['desc'])[0].strip(' :;,')
        e['tipo']='facebook' if e['url'] and 'facebook.com' in e['url'] else ('documento' if e['url'] else 'otro')
    for m in re.finditer(r'\(Evidencia (\d+): sin enlace\)\s*([^;·]*)',full):
        ev.append(dict(n=m.group(1),url=None,desc=m.group(2).strip(),tipo='sin enlace'))
    return ev
EVSTART=re.compile(r'^(Informes? de gestión|Publicaciones|Actas|Documentos|Soportes|Contratos|SECOP|Evidencias?|Registro|Informe)',re.I)
inds=[]
for t in T:
    if t.rows[0].cells[0].text!='Indicador': continue
    rows={}
    for r in t.rows:
        k=r.cells[0].text; rows.setdefault(k,[]).append(r)
    g=lambda k: rows[k][0].cells[-1].text.strip()
    tit=g('Indicador'); m=re.match(r'(\d+)\.\s*(.*?)\s*—\s*código\s*(\d+)',tit)
    esp=g('Estrategia, sector y programa').split('\n')
    cell=rows['Logros y evidencias'][0].cells[-1]
    blocks=[]; cls=None; item=None; resumen=[]
    for p in cell.paragraphs:
        tx=p.text.strip()
        if not tx: continue
        low=tx.lower().rstrip(':')
        if low in ('logro','logros','homologado con','acción relacionada','acciones relacionadas','logro 2026','logros 2026'):
            cls={'logro':'Logro','logros':'Logro','logro 2026':'Logro','logros 2026':'Logro','homologado con':'Homologado','acción relacionada':'Acción relacionada','acciones relacionadas':'Acción relacionada'}[low]; item=None; continue
        ev=evidencias(p)
        if ev or EVSTART.match(tx):
            if item is None: item=dict(clase=cls or 'Sin clasificar',texto='',ev=[]); blocks.append(item)
            item['ev']+=ev
        else:
            item=dict(clase=cls or 'Sin clasificar',texto=tx,ev=[]); blocks.append(item)
    inds.append(dict(n=int(m.group(1)),nombre=m.group(2),cod=m.group(3),producto=g('Producto'),meta=g('Meta'),unidad=g('Unidad de medida'),
        estrategia=esp[0] if esp else '',sector=esp[1] if len(esp)>1 else '',programa=esp[2] if len(esp)>2 else '',
        responsable=g('Responsable'),actividades=blocks))
json.dump(dict(est=est,sec=sec,inds=inds,total=None),open('raw.json','w'),ensure_ascii=False,indent=1)
import collections
print(len(inds), collections.Counter(b['clase'] for i in inds for b in i['actividades']))
ev=[e for i in inds for b in i['actividades'] for e in b['ev']]
print(len(ev), collections.Counter(e['tipo'] for e in ev))
print(sum(1 for i in inds if not i['actividades']))
print(json.dumps(inds[0],ensure_ascii=False)[:1500])
