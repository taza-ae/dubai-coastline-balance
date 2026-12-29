"""Taza Research. Compare classifications on matching grids. No network or site dependency."""
import csv, json, hashlib, itertools
from pathlib import Path
from decimal import Decimal as D
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from scipy import ndimage
base=Path(__file__).resolve().parent
src=base/'src'
out=base/'public'
out.mkdir(exist_ok=True)
water=json.loads((src/'masks.json').read_text())
zonefiles=json.loads((src/'zones.geojson').read_text())['features']
zones=[z['properties']['zone']for z in zonefiles]
def load(y,res=10):
 name=f'water-{y}-{res}m.tif'
 f=src/name
 assert hashlib.sha256(f.read_bytes()).hexdigest()==water[name]['sha256']
 with rasterio.open(f)as r:
  assert r.crs.to_epsg()==32640 and tuple(r.bounds)==(285900,2757000,341040,2806530)
  assert r.res==(res,res)and r.count==1
  a=r.read(1)
  assert a.max()==1 and a.min()==0
  assert hashlib.sha256(np.packbits(a).tobytes()).hexdigest()==water[name]['packed_bits_sha256']
  return a.view(np.bool_),r.transform
def classify(res):
 a,t=load(2024,res);b,u=load(2026,res);assert t==u
 # 0 both non-sea. 1 non-sea to sea. 2 sea to non-sea. 3 both sea.
 code=2*a.astype('u1')+b
 bounds=np.zeros(a.shape,'u1')
 for i,region in enumerate(zonefiles,1):
  shape=transform_geom('EPSG:4326','EPSG:32640',region['geometry'])
  part=rasterize([(shape,i)],out_shape=a.shape,transform=t,dtype='u1',all_touched=False)
  assert not np.any((bounds>0)&(part>0))
  bounds+=part
 return code,bounds,t
def stats(p,area):
 land,minus,plus,sea=map(int,p)
 return dict(total_cells=sum(map(int,p)),nonsea_2024=land+minus,nonsea_2026=land+plus,sea_to_nonsea=plus,nonsea_to_sea=minus,
  different=plus+minus,difference=plus-minus,different_km2=f'{D(plus+minus)*area:.4f}',difference_km2=f'{D(plus-minus)*area:.4f}')
def transitions(c,z,res):
 area=D(res**2)/D(10**6)
 cnt=np.bincount((z*4+c).ravel(),minlength=4*(1+len(zones))).reshape(-1,4)
 for label,p in [('full-grid',cnt.sum(axis=0)),('eleven-zones',cnt[1:].sum(axis=0)),*zip(['rest-of-grid',*zones],cnt)]:
  yield dict(grid_m=res,area=label,**stats(p,area))
def stability(c,res):
 for size in (1,3,5,7):
  # Outside the grid is unknown. Exclude windows that touch it.
  low=ndimage.minimum_filter(c,size=size,mode='constant',cval=0)
  high=ndimage.maximum_filter(c,size=size,mode='constant',cval=3)
  plus,minus=(int(np.count_nonzero((low==k)&(high==k)))for k in (2,1))
  yield dict(grid_m=res,window_cells=size,window_width_m=size*res,sea_to_nonsea=plus,nonsea_to_sea=minus,different=plus+minus,difference=plus-minus)
def timeseries():
 # Every unordered year pair. Moving in chronological order fixes the sign.
 ys=range(2017,2027)
 raw={k:np.packbits(load(k)[0])for k in ys}
 bits=np.array([bin(j).count('1') for j in range(256)],dtype='u1')
 pop=lambda a:int(bits[a].sum())
 for i,j in itertools.combinations(ys,2):
  plus=pop(raw[i]&~raw[j]);minus=pop(raw[j]&~raw[i])
  yield dict(start=i,end=j,sea_to_nonsea=plus,nonsea_to_sea=minus,different=plus+minus,difference=plus-minus,absolute_difference=abs(plus-minus))
def write(name,rows):
 with open(out/(name+'.csv'),'w',newline='',encoding='utf8')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':
 regions=[];screens=[]
 for res in (10,30):
  c,z,t=classify(res)
  regions.extend(transitions(c,z,res));screens.extend(stability(c,res))
 pairs=sorted(timeseries(),key=lambda k:k['absolute_difference'])
 assert len(pairs)==45 and pairs[0]['difference']==41 and pairs[1]['absolute_difference']>41
 assert regions[0]['different']==152125 and regions[14]['difference']==2803
 assert all(a['difference']==a['nonsea_2026']-a['nonsea_2024'] for a in regions)
 write('areas',regions);write('windows',screens);write('pairs',pairs)
 print('Verified 12 georeferenced grids, 28 area rows, 8 window sizes across grids, 45 time pairs')
