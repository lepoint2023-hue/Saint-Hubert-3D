"""Importe les offres touristiques officielles (geoservices.wallonie.be, TOURISME/OFFRES_TOURISTIQUES) dans lieux.json."""
import json,math,re,unicodedata,sys
from matplotlib.path import Path
d=json.load(open('data.json'));lat0,lon0=d['origin'];kx=111320*math.cos(math.radians(lat0));ky=110574
C=d['commune'];pp=Path(list(zip(C[0::2],C[1::2])))
L=json.load(open('lieux.json'))
def norm(s):s=unicodedata.normalize('NFD',s.lower());s=''.join(c for c in s if unicodedata.category(c)!='Mn');return re.sub(r'[^a-z0-9]+',' ',s).strip()
STOP={'la','le','les','de','du','des','d','l','et','a','au','aux','saint','hubert','st','plaque','memoire','monument','eglise','chapelle','gite','restaurant','plaine','jeux','rue','aire','pique','nique','barbecue','borne','croix','memorial','notre','dame','grotte','lourdes','ferme','domaine','victimes','place','dite','son','sur'}
def toks(s):return {t for t in norm(s).split() if t not in STOP and len(t)>2}
def tel(p):
  if not p:return None
  p=re.sub(r'[^\d+]','',str(p))
  if p.startswith('+32'):p='0'+p[3:]
  elif p.startswith('+'):return p
  if p.startswith('04'):return f"{p[:4]} {p[4:6]} {p[6:8]} {p[8:]}"
  if len(p)==9:return f"{p[:3]} {p[3:5]} {p[5:7]} {p[7:]}"
  return p
SEC={'Saint-Hubert':(2063,-1422),'Arville':(-2026,-619),'Awenne':(-2775,4007),'Hatrival':(223,-3617),'Mirwart':(-5696,2100),'Vesqueville':(3709,-3556),'Arville ':(233,-910),'Hatrival ':(-3687,-2046),'Awenne ':(-291,4992)}
zone=lambda x,y:min(SEC,key=lambda k:math.hypot(x-SEC[k][0],y-SEC[k][1])).strip()
VIL={'Saint-Hubert':(2063,-1422),'Arville':(-2026,-619),'Awenne':(-2775,4007),'Hatrival':(223,-3617),'Mirwart':(-5696,2100),'Vesqueville':(3709,-3556),'Lorcy':(233,-910),'Poix-Saint-Hubert':(-3687,-2046),'Fourneau Saint-Michel':(-291,4992)}
vil=lambda x,y:min(VIL,key=lambda k:math.hypot(x-VIL[k][0],y-VIL[k][1]))
SKIP=re.compile(r"^(Les Saisons de la photo|Chasse Totemus|Les aventures de Gaspard|Sur les traces|La ville de Saint-Hubert pendant|La légende de Saint-Hubert|Locatoin|Location de|Mirwart, un des Plus Beaux|Ardenne Plaisir|Vol en montgolfi)",re.I)
LAY={3:('hebergement','Gîte'),13:('hebergement',"Chambres d'hôtes"),4:('hebergement','Meublé de tourisme'),5:('hebergement','Camping'),8:('horeca','Restaurant'),10:(None,None),11:('loisir',None)}
def kind10(n):
  if re.search(r"plaine de jeux|skatepark|piscine|trotty|haras|écurie|ecurie|ferme ô cheval|bike|e-scape|pêche|aérodrome|vol d.ini|pistes|visite de l.aérodrome|rucher|c\.e\. du|ferme du long",n,re.I):return 'loisir'
  if re.search(r"monument|plaque|stèle|mémorial|memorial|borne|croix|bombe|odyssée|poste de commandement|expo-musée",n,re.I):return 'memoire'
  return 'patrimoine'
TXT={'memoire':'Lieu de mémoire.','patrimoine':'Patrimoine.','loisir':'Loisirs.'}
new=0;upd=0
for lay,(ty,lab) in LAY.items():
  for f in json.load(open(f'/tmp/shc/off_{lay}.json')).get('features',[]):
    a=f['attributes'];g=f.get('geometry')
    if not g or not (a.get('COMMUNE') or '').lower().startswith('saint-hubert'):continue
    nm=a['NOM'].strip();x=round((g['x']-lon0)*kx);y=round((g['y']-lat0)*ky)
    if not pp.contains_point((x,y)) or SKIP.search(nm):continue
    t=ty or kind10(nm)
    tk=toks(nm);m=None
    for o in L:
      ot=toks(o['nom']);dd=math.hypot(o['x']-x,o['y']-y)
      if (tk and ot and len(tk&ot)>=max(min(2,len(tk),len(ot)),min(len(tk),len(ot))-1) and dd<600) or (dd<35 and tk&ot) or (not tk and dd<20):m=o;break
    adr=' '.join(str(v) for v in [a.get('RUE'),a.get('NUMERO')] if v and str(v)!='None').strip()
    pr=[p for p in [(adr+', '+vil(x,y)) if adr else None,tel(a.get('PHONE1')),re.sub(r'^https?://(www\.)?','',a['SITE_WEB']).rstrip('/') if a.get('SITE_WEB') else None] if p]
    if m:
      if m.get('approx') or 'approximative' in m.get('pratique','')+m.get('texte',''):
        m['x'],m['y']=x,y;m['pratique']=m.get('pratique','').replace(' (position approximative sur la carte)','');m['texte']=m['texte'].replace(' (position approximative sur la carte)','').replace(' (position approximative).','.')
      if pr and not m.get('pratique'):m['pratique']=' · '.join(pr)
      upd+=1;continue
    if t=='memoire':t='patrimoine'
    o={'id':'off_%s_%s'%(lay,a['OBJECTID']),'nom':nm[0].upper()+nm[1:],'type':t,'x':x,'y':y,'zone':zone(x,y),'texte':(lab+'.') if lab else TXT.get(ty or kind10(nm),'')}
    if pr:o['pratique']=' · '.join(pr)
    if a.get('SITE_WEB'):o['source']=a['SITE_WEB'] if a['SITE_WEB'].startswith('http') else 'https://'+a['SITE_WEB']
    L.append(o);new+=1
json.dump(L,open('lieux.json','w'),ensure_ascii=False,indent=1)
import collections;print('nouveaux',new,'retrouvés',upd,'total',len(L),collections.Counter(o['type'] for o in L))
