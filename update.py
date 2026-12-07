import json, pathlib, urllib.request, sys, datetime
root=pathlib.Path(__file__).parent
out=root/'market.json'
def load(name,url):
 if len(sys.argv)>1: return json.load(open(pathlib.Path(sys.argv[1])/name))
 with urllib.request.urlopen(url,timeout=90) as r: return json.load(r)
g=load('price_guide_6.json','https://downloads.s3.cardmarket.com/productCatalog/priceGuide/price_guide_6.json')
p={x['idProduct']:x for x in g['priceGuides']}
old=json.loads(out.read_text()) if out.exists() else {}
if old.get('cards'):
 cards=old['cards']
else:
 cat=load('products_singles_6.json','https://downloads.s3.cardmarket.com/productCatalog/productList/products_singles_6.json')['products']
 eligible=[x for x in cat if x['idProduct'] in p and (p[x['idProduct']].get('avg7') or 0)>=5 and (p[x['idProduct']].get('avg30') or 0)>0 and p[x['idProduct']].get('trend') and any(x['name'].lower().startswith(n) for n in ('charizard','pikachu','umbreon','gengar','mew','lugia','rayquaza','magikarp','articuno','giratina','eevee','dragonite','blastoise','venusaur','espeon','sylveon'))]
 recent=sorted([x for x in eligible if x['idExpansion'] in (6601,6602,6603,6604)],key=lambda x:p[x['idProduct']]['avg7'],reverse=True)[:30]
 rest=sorted(eligible,key=lambda x:p[x['idProduct']]['avg7'],reverse=True)
 selected=recent+[x for x in rest if x not in recent][:100-len(recent)]
 cards=[dict(id=x['idProduct'],name=x['name'],expansion=x['idExpansion'],history=[]) for x in selected]
alerts=[]
for c in cards:
 r=p.get(c['id'],{}); c.update({k:r.get(k) for k in ('trend','low','avg1','avg7','avg30')}); c['cm']=c['trend']; c['pc']=None
 h=c['history']; t=g['createdAt']; v=c['trend']
 if v is not None and not any(x['date']==t for x in h): h.append(dict(date=t,value=v))
 h.sort(key=lambda x:x['date']); c['history']=h[-730:]
 a,b=c['avg7'],c['avg30']; c['signal']=round((a/b-1)*100,1) if a is not None and b else None
 if c['signal'] is not None and abs(c['signal'])>=25: alerts.append(f"{c['name']} #{c['id']}: media 7d frente a 30d {c['signal']:+.1f}%")
result=dict(updated=g['createdAt'],cards=cards,alerts=alerts)
if old.get('updated','')>result['updated']: raise ValueError('Fuente anterior al histórico')
out.write_text(json.dumps(result,ensure_ascii=False,indent=2))
