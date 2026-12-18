#!/usr/bin/env python3
"""OSM (.pbf/.osm) -> grafo vial JSON para el ruteo offline de ERT.
Uso: python build_graph.py region.osm.pbf grafo.json [minlon,minlat,maxlon,maxlat]
  El bbox opcional recorta la zona (recomendado: una ciudad/region, no todo el pais).
Dependencia: pip install osmium. Pensado para regiones/ciudades (el JSON se carga en memoria)."""
import sys, json, math, osmium
SPD={'motorway':100,'trunk':90,'primary':60,'secondary':50,'tertiary':40,'unclassified':35,'residential':30,'living_street':15,'service':20,
     'motorway_link':60,'trunk_link':50,'primary_link':40,'secondary_link':35,'tertiary_link':30}
def hv(a,b):
    r=math.pi/180; x=math.sin((b[0]-a[0])*r/2)**2+math.cos(a[0]*r)*math.cos(b[0]*r)*math.sin((b[1]-a[1])*r/2)**2
    return 12742000*math.asin(math.sqrt(x))
BB=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
ins=lambda p:BB is None or (BB[0]<=p[2]<=BB[2] and BB[1]<=p[1]<=BB[3])
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.ways=[]
    def way(s,w):
        t=w.tags; hw=t.get('highway')
        if hw not in SPD or t.get('access') in ('no','private'): return
        try: pts=[(n.ref,round(n.lat,6),round(n.lon,6)) for n in w.nodes]
        except osmium.InvalidLocationError: return
        if len(pts)<2 or not any(ins(p) for p in pts): return
        ms=t.get('maxspeed','').split()[0] if t.get('maxspeed') else ''
        spd=int(ms) if ms.isdigit() else SPD[hw]
        ow=t.get('oneway','')
        o=1 if ow in('yes','true','1') or t.get('junction')=='roundabout' or (hw=='motorway' and ow!='no') else (-1 if ow=='-1' else 0)
        s.ways.append((pts,min(spd,120),o,t.get('name') or t.get('ref') or ''))
src,dst=sys.argv[1],sys.argv[2]
h=H(); h.apply_file(src,locations=True,idx='sparse_file_array,/tmp/ert_nodes.idx')
use={}
for pts,*_ in h.ways:
    for i,p in enumerate(pts): use[p[0]]=use.get(p[0],0)+(2 if i in(0,len(pts)-1) else 1)
idx,N,E,names,ni={},[],[],[''],{'':0}
def nid(p):
    if p[0] not in idx: idx[p[0]]=len(N); N.append([p[1],p[2]])
    return idx[p[0]]
for pts,spd,o,name in h.ways:
    if name not in ni: ni[name]=len(names); names.append(name)
    seg=[pts[0]]
    for p in pts[1:]:
        seg.append(p)
        if use[p[0]]>1:
            g=[[q[1],q[2]] for q in seg]; ln=sum(hv(g[i],g[i+1]) for i in range(len(g)-1))
            E.append([nid(seg[0]),nid(p),round(ln),spd,o,ni[name],g]); seg=[p]
json.dump({'n':N,'e':E,'names':names},open(dst,'w'),separators=(',',':'),ensure_ascii=False)
import os
print(len(N),'nodos',len(E),'tramos',round(os.path.getsize(dst)/1048576,1),'MB')
if len(E)>600000: print('AVISO: grafo muy grande para el celular/radio; recorta con bbox.')
