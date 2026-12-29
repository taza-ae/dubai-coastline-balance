"""Encode each screen row without interpolation. A run ends before the stored column."""
from compare import *
import base64,struct
def encode(g):
 code,zone,tr=classify(g)
 values=zone*4+code
 H,W=values.shape;counts=np.bincount(values.ravel(),minlength=48).reshape(12,4)
 def box(i):
  a=np.nonzero(zone==i)
  return [int(a[1].min()),int(a[0].min()),int(a[1].max()+1),int(a[0].max()+1)]
 bounds=[[0,0,W,H]]+[box(i) for i in range(1,12)]
 raw=bytearray()
 runs=0
 for row in values:
  end=np.r_[np.flatnonzero(row[1:]!=row[:-1])+1,W]
  for x in end:
   raw.extend(struct.pack('<HB',int(x),int(row[x-1])));runs+=1
 print(g,runs,'row spans')
 return {'w':W,'h':H,'size':g,'span':base64.b64encode(raw).decode(),'extents':bounds,'counts':counts.tolist()}
if __name__=='__main__':
 data={str(g):encode(g)for g in (10,30)}
 (base/'packed.json').write_text(json.dumps(data,separators=(',',':')))
