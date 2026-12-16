"""Promenades de Saint-Hubert : garde les itinéraires utiles, numérote les promenades communales et ajoute les tracés absents d'OpenStreetMap (Cirkwi, Maison du Tourisme)."""
import json,math,re
from matplotlib.path import Path
d=json.load(open('data.json'));lat0,lon0=d['origin'];kx=111320*math.cos(math.radians(lat0));ky=110574
C=d['commune'];pp=Path(list(zip(C[0::2],C[1::2])))
def frac(segs):
  n=t=0
  for s in segs:
    for i in range(0,len(s),2):t+=1;n+=pp.contains_point((s[i],s[i+1]))
  return n/max(1,t)
def L(segs):return sum(math.hypot(s[k]-s[k-2],s[k+1]-s[k-1]) for s in segs for k in range(2,len(s),2))
src=json.load(open('tools/routes_osm.json'))
out=[]
for r in src:
  t=dict(r[0]);segs=r[1];f=frac(segs);net=t.get('network','')
  if net in('rcn','ncn','icn') or (t.get('route')=='bicycle'):continue
  nm=t.get('name','')
  if not nm:continue
  m=re.match(r'^(\d+)\.\s*(.*)$',nm)
  if net=='lwn' and m and f>0.45 and not re.match(r'^(NG|TL|SOD|LI|GTA)',t.get('ref','') or ''):
    t['shn']=int(m.group(1));t['grp']='commune';t['name']=m.group(2)
  elif not net and re.match(r'^SH\d',t.get('ref','')):
    t['grp']='vtt';t['name']=re.sub(r'^\d+\.\s*','',nm)
  elif nm=='Promenade de la Masblette' or (f>0.9 and net=='lwn'):t['grp']='commune'
  elif net in('nwn','rwn','iwn') and f>0.03:t['grp']='grand'
  elif f>0.3 and not re.match(r'^(NG|TL|SOD|LI)',t.get('ref','') or ''):t['grp']='commune'
  else:continue
  out.append([t,segs])
# tracés Cirkwi absents d'OSM
CK=json.load(open('/mnt/user-data/uploads/Downloads/sh_cirkwi.json'))
ADD={302540:(1,'Étang du Prieur','yellow:white:yellow_diamond','commune'),302543:(2,'Les Gottes','','commune'),302546:(3,'Les Abanages','green:green:green_rectangle','commune'),415955:(8,'Chenêt','red:white:red_diamond','commune'),
     302565:(None,'Arville – Lorcy','blue:white:blue_diamond','commune'),302580:(None,'Au Gîvre','blue:blue:blue_rectangle','commune'),302582:(None,'Cheni du Mont','blue:white:blue_cross','commune'),
     415953:(None,'Balade du Sonneur','','ville'),450987:(None,'Circuit Redouté','','ville'),451557:(None,'Circuit du Souvenir','','ville')}
have={t.get('shn') for t,_ in out}
for c in CK:
  if c['id'] not in ADD:continue
  n,nm,sym,g=ADD[c['id']]
  if n and n in have:continue
  pts=[]
  for la,lo in c['pts']:pts+= [round((lo-lon0)*kx,1),round((la-lat0)*ky,1)]
  segs=[pts];t={'name':nm,'network':'lwn','route':'hiking','grp':g,'src':'cirkwi','cirkwi':c['id'],'len':round(L(segs))}
  if sym:t['osmc:symbol']=sym
  if n:t['shn']=n
  out.append([t,segs])
def key(r):t=r[0];return ({'commune':0,'ville':1,'vtt':2,'grand':3}[t['grp']],t.get('shn',99),t.get('name',''))
out.sort(key=key)
d['routes']=out
json.dump(d,open('data.json','w'),ensure_ascii=False,separators=(',',':'))
for t,s in out:print(t['grp'],t.get('shn',''),t['name'],round((t.get('len') or L(s))/1000,1),t.get('osmc:symbol',''),t.get('src',''))
