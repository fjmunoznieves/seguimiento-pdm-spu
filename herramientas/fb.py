import docx, glob, re, json, os, collections
from docx.oxml.ns import qn
A='/mnt/user-data/attachments/165dc0fc-5163-5df5-b323-58a7240060ad/'
files=sorted(glob.glob(A+'*Facebook_Alcaldia_SanPedroUraba_*.docx'))
def key(u):
    if not u: return None
    m=re.search(r'(pfbid\w+)',u) or re.search(r'/(?:videos|reel|photos?|posts)/(?:[^/]*/)?(\d{6,})',u) or re.search(r'fbid=(\d+)',u) or re.search(r'v=(\d+)',u)
    return m.group(1) if m else u.split('?')[0].rstrip('/')
# prefer corrected versions: process non-corrected first, corrected override
files.sort(key=lambda f:('corregido' in f or 'con_enlaces' in f, f))
idx={}
for f in files:
    d=docx.Document(f); rels=d.part.rels
    month=re.search(r'SanPedroUraba_(\d{4}-\d{2})',f).group(1)
    cur=None; day=None
    from docx.text.paragraph import Paragraph
    for el in d.element.body:
        if el.tag==qn('w:tbl'):
            if cur is not None:
                for b in el.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip'):
                    cur['img'].append((f,rels[b.get(qn('r:embed'))].target_ref))
            continue
        if el.tag!=qn('w:p'): continue
        p=Paragraph(el,d._body); st=p.style.name; tx=p.text
        if st=='Heading 1' and re.search(r'\d{4}',tx): day=tx.split('(')[0].strip(); continue
        if tx.startswith('Enlace:'):
            url=tx.split('Enlace:',1)[1].strip()
            cur=dict(url=url,dia=day,mes=month,texto=[],img=[],src=os.path.basename(f)); idx[key(url)]=cur; continue
        if cur is None: continue
        if st.startswith('Heading'): cur=None; continue
        bl=p._p.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip')
        for b in bl:
            rid=b.get(qn('r:embed')); cur['img'].append((f,rels[rid].target_ref))
        if tx.strip() and not tx.startswith('La publicación contiene'): cur['texto'].append(tx.strip())
print(len(files),len(idx))
raw=json.load(open('raw.json'))
need=collections.Counter()
miss=[]
for i in raw['inds']:
    for b in i['actividades']:
        for e in b['ev']:
            if e['tipo']=='facebook':
                k=key(e['url']); 
                if k in idx: need[k]+=1
                else: miss.append(e['url'])
print('matched uniq',len(need),'miss',len(miss),len(set(miss)))
print(sum(min(4,len(idx[k]['img'])) for k in need))
print(collections.Counter(len(idx[k]['img']) for k in need).most_common(8))
print(list(set(miss))[:5])
import pickle; pickle.dump((idx,need),open('fb.pkl','wb'))
