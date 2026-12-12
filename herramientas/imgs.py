import pickle, zipfile, io, os, hashlib, json
from PIL import Image
idx,need=pickle.load(open('fb.pkl','rb'))
os.makedirs('site/img',exist_ok=True)
zcache={}
out={}
for k in need:
    post=idx[k]; names=[]
    for f,ref in post['img'][:2]:
        z=zcache.get(f) or zcache.setdefault(f,zipfile.ZipFile(f))
        data=z.read('word/'+ref)
        h=hashlib.md5(data).hexdigest()[:12]; fn=f'img/{h}.jpg'
        if not os.path.exists('site/'+fn):
            im=Image.open(io.BytesIO(data)).convert('RGB'); im.thumbnail((720,720)); im.save('site/'+fn,'JPEG',quality=62,optimize=True,progressive=True)
        names.append(fn)
    out[k]=dict(url=post['url'],dia=post['dia'],texto=' '.join(post['texto'])[:600],img=names)
json.dump(out,open('posts.json','w'),ensure_ascii=False)
print(len(out), len(os.listdir('site/img')))
