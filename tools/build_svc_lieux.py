"""Saint-Hubert : services.json (pictos de la carte) et lieux OSM (hébergements, horeca, commerces, santé, services) à partir de sh_osm.json."""
import json,math,re
d=json.load(open('data.json'))
it=json.load(open('/tmp/shc/items.json'))  # [x,y,tags,id] dans la commune
SEC={'Saint-Hubert':(2063,-1422),'Arville':(-2026,-619),'Awenne':(-2775,4007),'Hatrival':(223,-3617),'Mirwart':(-5696,2100),'Vesqueville':(3709,-3556)}
HAM={'Lorcy':((233,-910),'Arville'),'Poix-Saint-Hubert':((-3687,-2046),'Hatrival'),'Fourneau Saint-Michel':((-291,4992),'Awenne'),'Hurtebise':((4387,-1223),'Saint-Hubert')}
def zone(x,y):
  c=[(math.hypot(x-p[0],y-p[1]),n) for n,p in SEC.items()]+[(math.hypot(x-p[0],y-p[1]),s) for n,(p,s) in HAM.items()]
  return min(c)[1]
def village(x,y):
  c=[(math.hypot(x-p[0],y-p[1]),n) for n,p in SEC.items()]+[(math.hypot(x-p[0],y-p[1]),n) for n,(p,s) in HAM.items()]
  return min(c)[1]
A=[]
for b in d['b']:
  t=b[1] or {}
  if t.get('addr:street'):
    p=b[0];A.append((sum(p[0::2])/(len(p)//2),sum(p[1::2])/(len(p)//2),t['addr:street'],t.get('addr:housenumber','')))
def adr(x,y,t=None):
  if t and t.get('addr:street'):return (t['addr:street']+' '+t.get('addr:housenumber','')).strip()+', '+(t.get('addr:city') or village(x,y))
  a=min(A,key=lambda q:math.hypot(q[0]-x,q[1]-y));da=math.hypot(a[0]-x,a[1]-y);v=village(x,y)
  if da<60:return f"{a[2]} {a[3]}".strip()+f", {v}"
  if da<250:return (f"{a[2]}, près du n° {a[3]}, {v}" if a[3] else f"{a[2]}, {v}")
  return f"à {str(round(math.hypot(SEC.get(v,HAM.get(v,((0,0),))[0])[0]-x if v in SEC else HAM[v][0][0]-x, (SEC[v][1] if v in SEC else HAM[v][0][1])-y)/100)/10).replace('.',',')} km de {v} (hors agglomération)"
# ---------- services ----------
S=[]
for x,y,t,i in it:
  a=t.get('amenity');k=None
  if a=='bench':k='banc'
  elif a=='shelter':k='abri'
  elif t.get('leisure')=='picnic_table' or t.get('tourism')=='picnic_site' or a=='bbq':k='pique'
  elif a=='parking':k='park'
  elif t.get('tourism')=='information' and t.get('information') in('board','map'):k='info'
  elif a=='recycling':k='tri'
  elif a in('pharmacy','doctors','dentist') or t.get('healthcare'):k='sante'
  elif a in('townhall','police','library'):k='public'
  elif a=='charging_station':k='borne'
  elif t.get('leisure')=='playground':k='jeux'
  elif a in('atm','bank','post_office'):k='argent'
  elif a=='bicycle_parking':k='velo'
  if not k:continue
  o={}
  if t.get('name'):o['name']=t['name']
  if k not in('banc','tri'):o['adr']=adr(x,y,t)
  S.append([k,x,y,o])
# compléments (adresses vérifiées)
S+= [['argent',1720,-1318,{'name':'Bureau de poste bpost','adr':'Avenue Nestor-Martin 10A, Saint-Hubert'}],
     ['tri',-360,457,{'name':'Recyparc','adr':'Lieu-dit Les Fermes, route de Grupont, Arville'}]]
json.dump(S,open('services.json','w'),ensure_ascii=False,separators=(',',':'))
import collections;print(collections.Counter(s[0] for s in S))
# ---------- lieux ----------
L=json.load(open('lieux.json'))
for o in L:o.setdefault('zone',zone(o['x'],o['y']))
have={o['nom'].lower() for o in L}
SKIP={'Réception','Restaurant & Bar','Magasin éphémère','Par à Gibier','Toilets','Toilettes','Château de Mirwart'}
def tel(p):
  p=re.sub(r'[^\d+]','',p)
  if p.startswith('+32'):p='0'+p[3:]
  if p.startswith('04'):return f"{p[:4]} {p[4:6]} {p[6:8]} {p[8:]}"
  if len(p)==9:return f"{p[:3]} {p[3:5]} {p[5:7]} {p[7:]}"
  return p
DAYS={'Mo':'lun.','Tu':'mar.','We':'mer.','Th':'jeu.','Fr':'ven.','Sa':'sam.','Su':'dim.','PH':'fériés'}
def hours(s):
  s=re.sub(r'\b(Mo|Tu|We|Th|Fr|Sa|Su|PH)\b',lambda m:DAYS[m.group(1)],s).replace('off','fermé')
  return re.sub(r'(\d\d):(\d\d)',lambda m:f"{int(m.group(1))} h {m.group(2)}".replace(' h 00',' h'),s)
TT={'hotel':('hebergement','Hôtel.'),'guest_house':('hebergement',"Chambres d'hôtes."),'chalet':('hebergement','Gîte ou chalet de vacances.'),'hostel':('hebergement',"Hébergement de groupe ou auberge."),'apartment':('hebergement','Appartement de vacances.'),'camp_site':('hebergement','Camping.'),
    'restaurant':('horeca','Restaurant.'),'fast_food':('horeca','Petite restauration, friterie ou snack.'),'bar':('horeca','Bar.'),'pub':('horeca','Café, bistrot.'),'cafe':('horeca','Café, salon de thé.'),
    'pharmacy':('sante','Pharmacie.'),'doctors':('sante','Cabinet médical.'),'dentist':('sante','Dentiste.'),'bank':('commerce','Banque.'),'fuel':('commerce','Station-service.'),
    'police':('info','Poste de police.'),'library':('info','Bibliothèque publique.')}
SHOP={'bakery':'Boulangerie.','supermarket':'Supermarché.','convenience':'Épicerie, supérette.','butcher':'Boucherie.','florist':'Fleuriste.','clothes':'Vêtements.','doityourself':'Bricolage.','car':'Garage automobile.','hairdresser':'Coiffeur.','general':'Commerce.','bicycle':'Vélos.','garden_centre':'Jardinerie.','fishing':'Articles de pêche.','beauty':'Institut de beauté.','dry_cleaning':'Pressing.','interior_decoration':'Décoration.','car_repair':'Garage.'}
n=0
for x,y,t,i in it:
  nm=t.get('name')
  if not nm or nm in SKIP or nm.lower() in have:continue
  k=t.get('tourism') if t.get('tourism') in TT else t.get('amenity') if t.get('amenity') in TT else None
  if k:ty,tx=TT[k]
  elif 'shop' in t:ty,tx='commerce',SHOP.get(t['shop'],'Commerce.')
  elif t.get('office')=='coworking':ty,tx='commerce','Espace de coworking.'
  else:continue
  pr=[]
  if t.get('addr:street'):pr.append(adr(x,y,t))
  ph=t.get('phone') or t.get('contact:phone')
  if ph:pr.append(tel(ph))
  w=t.get('website') or t.get('contact:website')
  if w:pr.append(re.sub(r'^https?://(www\.)?','',w).rstrip('/'))
  if t.get('opening_hours'):pr.append(hours(t['opening_hours'])+' (selon OpenStreetMap, à vérifier)')
  o={'id':'osm_'+i,'nom':nm,'type':ty,'x':x,'y':y,'texte':tx,'zone':zone(x,y)}
  if pr:o['pratique']=' · '.join(pr)
  if w:o['source']=w if w.startswith('http') else 'https://'+w
  L.append(o);have.add(nm.lower());n+=1
json.dump(L,open('lieux.json','w'),ensure_ascii=False,indent=1)
print('lieux ajoutés',n,'total',len(L))
