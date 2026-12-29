from pathlib import Path
import csv,json,html,re
b=Path(__file__).resolve().parent;p=b/'public';src=b/'src'
def txt(name):return (b/name).read_text(encoding='utf-8')
def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
rows={f:list(csv.DictReader((p/(f+'.csv')).open(encoding='utf-8')))for f in ('areas','pairs','windows')}
features=json.loads((src/'zones.geojson').read_text())['features']
labels={'full-grid':'Full grid','eleven-zones':'All 11 zones','rest-of-grid':'Outside the 11 zones'}
labels.update({t['properties']['zone']:t['properties']['name']for t in features})
assert list(labels)==[a['area']for a in rows['areas'][:14]]
options=''.join(f'<option value="{k}">{html.escape(v)}</option>'for k,v in labels.items())
pairs=''.join(f'<option value="{i}">{r["start"]} and {r["end"]}</option>'for i,r in enumerate(rows['pairs']))
table=''
for i,r in enumerate(rows['areas'][3:14]+rows['areas'][1:3]+rows['areas'][:1]):
 cells=''.join('<td>'+f'{int(r[q]):,}'+'</td>'for q in ['sea_to_nonsea','nonsea_to_sea'])
 table+='<tr><th scope="row">'+html.escape(labels[r['area']])+'</th>'+cells+'<td>'+f'{int(r["difference"]):+,}'.replace('-','−')+'</td></tr>'
slug='dubai-coastline-balance'
url='https://taza.ae/research/satellite/'+slug+'/'
title='How 152,125 changes on Dubai’s coast add up to 41 grid cells'
desc='On Dubai’s 10 m coastal grid, 76,083 cells left the sea class between 2024 and 2026 and 76,042 entered it. Explore both maps, all 11 zones and a second grid.'
cap='152,125 cells changed class. The two non-sea totals differed by 41. This comparison cannot establish physical land gain.'
credit='Taza Research · Contains modified Copernicus Sentinel data (2017–2026). Landsat imagery courtesy of the U.S. Geological Survey.'
source='https://doi.org/10.5281/zenodo.25753247'
tables=[[f+'.csv',len(rows[f]),a] for f,a in zip(rows,['Counts by area and grid','All pairs of annual 10 m maps','Neighbourhood checks'])]
meta={'@context':'https://schema.org','@type':'Dataset','name':title,'description':desc,'creator':{'@type':'Organization','name':'Taza Research','url':'https://taza.ae/research/'},'url':url,'license':'https://creativecommons.org/licenses/by/4.0/','isBasedOn':source,'temporalCoverage':'2017/2026','datePublished':'2026-12-29','inLanguage':'en','image':url+'main.png','spatialCoverage':{'@type':'Place','name':'Dubai coast and neighbouring coastal waters'},'distribution':[{'@type':'DataDownload','name':v,'encodingFormat':'text/csv','contentUrl':url+f}for f,n,v in tables]}
from plot import scatter
params=dict(PLOT=scatter(rows['pairs']),URL=url,DESC=html.escape(desc),SCHEMA=js(meta),CSS=txt('balance.css'),OPTIONS=options,TABLE=table,PAIRS=pairs,FACTS=js(rows),MAP=txt('packed.json').strip(),SCRIPT=txt('explorer.js'))
s=re.sub('@@([A-Z]+)@@',lambda m:params[m[1]],txt('story.html'))
assert '@@' not in s
(p/'index.html').write_text(s,encoding='utf-8')
(b/'lab.json').write_text(json.dumps([slug,None,title,desc,'main.png',cap,credit,source,tables],ensure_ascii=False,indent=2)+'\n')
(p/'story.json').write_text(json.dumps(dict(id=slug,title=title,dek=desc,url=url,credit=credit,source=source,tables=tables,image='main.png',alt=cap),ensure_ascii=False,indent=2)+'\n')
