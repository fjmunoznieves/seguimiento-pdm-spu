import openpyxl, json, sys
from openpyxl.utils import column_index_from_string as C
SRC=sys.argv[1]
wb=openpyxl.load_workbook(SRC,read_only=True,data_only=True)
f=lambda v: float(v) if v not in (None,'') else 0.0
site=json.load(open('site/data.json'))
progs={p['cod']:p for p in site['prog']}
# A.4 / A.6 por programa
def rows(name,start,end):
    for r in wb[name].iter_rows(min_row=start,max_row=end,values_only=True):
        if r[6] not in (None,''): yield str(int(r[6])) if isinstance(r[6],(int,float)) else str(r[6]).strip(), r
seen=set()
for cod,r in rows('A.4',5,60):
    if cod in progs:
        p=progs[cod]; p['fpct']=[r[8] if isinstance(r[8],(int,float)) else None for _ in [0]][:0]+[ (r[i] if isinstance(r[i],(int,float)) else None) for i in (8,9,10)]
        p['inc']=[f(r[13]),f(r[14]),f(r[15])]; p['a26']=f(r[17]); p['a24']=p['inc'][0]; p['a25']=p['inc'][0]+p['inc'][1]; seen.add(cod)
for cod,r in rows('A.6',4,60):
    if cod in progs:
        progs[cod]['fin']=dict(pf=[f(r[8]),f(r[13]),f(r[18])],comp=[f(r[9]),f(r[14]),f(r[19])],ob=[f(r[10]),f(r[15]),f(r[20])],pag=[f(r[11]),f(r[16]),f(r[21])])
print('programas actualizados',len(seen),'de',len(progs))
# A.22 por indicador: regalías y recursos que no ingresan
ws=wb['A.22']; I=lambda c:C(c)-1
for p in progs.values(): p['reg']=dict(pf=[0.0]*3,comp=[0.0]*3); p['ni']=[0.0]*4; p['ant']=[0.0]*3
avg={}
for i,r in enumerate(ws.iter_rows(min_row=3,max_row=307,values_only=True),3):
    if r[I('O')] in (None,''): continue
    cod=str(r[I('G')]).split('.')[0]
    if cod in progs:
        p=progs[cod]
        p['reg']['pf'][0]+=f(r[I('JY')]); p['reg']['comp'][0]+=f(r[I('JZ')])
        p['reg']['pf'][2]+=f(r[I('JN')]); p['reg']['comp'][2]+=f(r[I('JO')])
        p['reg']['pf'][1]+=f(r[I('KC')]); p['reg']['comp'][1]+=f(r[I('KD')])
        for k,c in enumerate(['KG','KH','KI']): p['ant'][k]+=f(r[I(c)])
        for k,c in enumerate(['JR','JS','JT','JU']): p['ni'][k]+=f(r[I(c)])
    if i<=284:  # mismo rango de las fórmulas de A.2 y A.3
        avg.setdefault(('sec',str(r[I('D')]).split('.')[0]),[]).append(r); avg.setdefault(('est',str(r[I('C')]).strip()[:12]),[]).append(r); avg.setdefault(('tot',''),[]).append(r)
def av(rs,col):
    v=[float(x[I(col)]) for x in rs if isinstance(x[I(col)],(int,float)) or (isinstance(x[I(col)],str) and x[I(col)].strip().replace('.','',1).isdigit())]
    return round(sum(v)/len(v),2) if v else 0.0
def agg(ps):
    F={k:[sum(p['fin'][k][y] for p in ps) for y in range(3)] for k in ('pf','comp','ob','pag')}
    F['reg']={k:[sum(p['reg'][k][y] for p in ps) for y in range(3)] for k in ('pf','comp')}
    F['ni']=[sum(p['ni'][y] for p in ps) for y in range(4)]
    return F
for p in progs.values():
    p['fin']['reg']=p.pop('reg'); p['fin']['ni']=p.pop('ni'); p['fin']['ant']=p.pop('ant')
def agg2(ps):
    F={k:[sum(p['fin'][k][y] for p in ps) for y in range(3)] for k in ('pf','comp','ob','pag')}
    F['reg']={k:[sum(p['fin']['reg'][k][y] for p in ps) for y in range(3)] for k in ('pf','comp')}
    F['ni']=[sum(p['fin']['ni'][y] for p in ps) for y in range(4)]
    F['ant']=[sum(p['fin']['ant'][y] for p in ps) for y in range(3)]
    return F
for s in site['sec']:
    rs=[x for c in [c.strip().lstrip('0') for c in str(s['cod']).split(',')] for x in avg.get(('sec',c),[])]; s['a24']=av(rs,'Z'); s['a25']=av(rs,'AA'); s['a26']=av(rs,'AB')
    s['fin']=agg2([progs[c] for c in s['progs']])
for e in site['est']:
    rs=avg[('est',e['nombre'][:12])]; e['a24']=av(rs,'Z'); e['a25']=av(rs,'AA'); e['a26']=av(rs,'AB')
    e['fin']=agg2([progs[c] for s in site['sec'] if s['id'] in e['sectores'] for c in s['progs']])
t=site['total']; rs=avg[('tot','')]; t['a24']=av(rs,'Z'); t['a25']=av(rs,'AA'); t['a26']=av(rs,'AB')
t['fin']=agg2(list(progs.values()))
site['corte']='18 de diciembre de 2026'
site['prog']=list(progs.values())
json.dump(site,open('data3.json','w'),ensure_ascii=False,separators=(',',':'))
for e in site['est']: print(e['id'],e['a24'],e['a25'],e['a26'])
print('total',t['a24'],t['a25'],t['a26'])
F=t['fin']; print({k:round(sum(v)/1e9,3) for k,v in F.items() if k not in('reg','ni')}, 'reg',[round(x/1e9,3) for x in F['reg']['comp']],'ni',[round(x/1e9,3) for x in F['ni']])
for s in site['sec']: print(s['id'],s['a24'],s['a25'],s['a26'])
