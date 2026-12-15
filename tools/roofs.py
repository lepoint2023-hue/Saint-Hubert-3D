"""Couleur de toit de chaque bâtiment = médiane des pixels de l'orthophoto HD à l'intérieur de son emprise (légèrement rétrécie)."""
import json,numpy as np,os,sys
from PIL import Image,ImageDraw
from shapely.geometry import Polygon
from dem_rows import X0,Y0
src=sys.argv[1];d=json.load(open(src))
S=2.048;cache={}
def tile(i,j):
  k=(i,j)
  if k not in cache:
    p=f'hd/{i}_{j}.jpg';cache[k]=np.asarray(Image.open(p).convert('RGB')) if os.path.exists(p) else None
  return cache[k]
n=0;bad=0
for b in d['b']:
  c=b[0];P=Polygon(list(zip(c[0::2],c[1::2])))
  if not P.is_valid:P=P.buffer(0)
  Q=P.buffer(-0.8)
  if Q.is_empty or Q.area<4:Q=P
  if Q.geom_type!='Polygon':Q=max(Q.geoms,key=lambda g:g.area)
  cx,cy=P.centroid.x,P.centroid.y;i=int((cx-X0)//1000);j=int((cy-Y0)//1000);T=tile(i,j)
  if T is None:bad+=1;continue
  x0=X0+i*1000;y0=Y0+j*1000
  pts=[((x-x0)*S,(y0+1000-y)*S) for x,y in Q.exterior.coords]
  xs=[p[0] for p in pts];ys=[p[1] for p in pts]
  a,bx,cc,dd=max(0,int(min(xs))),min(2048,int(max(xs))+2),max(0,int(min(ys))),min(2048,int(max(ys))+2)
  if bx<=a or dd<=cc:bad+=1;continue
  m=Image.new('L',(bx-a,dd-cc),0);ImageDraw.Draw(m).polygon([(p[0]-a,p[1]-cc) for p in pts],fill=1)
  mk=np.asarray(m,bool);px=T[cc:dd,a:bx][mk]
  if len(px)<3:px=T[cc:dd,a:bx].reshape(-1,3)
  col=np.median(px,axis=0).astype(int)
  b[4]='%02x%02x%02x'%tuple(col);n+=1
json.dump(d,open(src,'w'),ensure_ascii=False,separators=(',',':'))
print(n,bad)
