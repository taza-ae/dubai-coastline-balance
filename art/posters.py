"""Taza Research. Self-contained SVG graphics from Dubai coastline masks."""
import argparse
import base64
from html import escape
from io import BytesIO
import json
from pathlib import Path
import subprocess
from xml.etree import ElementTree

import numpy as np
from PIL import Image
from scipy import ndimage

from data import sha, validate

HERE = Path(__file__).resolve().parent
URL = 'https://taza.ae/research/satellite/dubai-coastline-balance/'
CREDIT = ('Taza Research · Contains modified Copernicus Sentinel data (2024, 2026).',
          'Landsat imagery courtesy of the U.S. Geological Survey.')
INK, MUTED, PAPER, LINE = '#0E2A33', '#46616B', '#FFFFFF', '#BDCFCF'
WARM, COOL = '#FF9762', '#64ECE3'
SEA, OTHER = '#082735', '#294B5B'
MAP_TX, MAP_LABEL, RULE = '#E9F6F9', '#C0DCE2', '#6B919E'
PALETTE = [OTHER, COOL, WARM, SEA, '#36C4BF', '#EF7941']
HEIGHT = 1500
WIDTH = 1200

def number(n):
    return f'{int(n):,}'

def signed(n):
    return f'{int(n):+,}'.replace('-', '−')

def raster(code, radius):
    """Leave changed cells in their exact places. Colour a quiet halo on stable cells only."""
    data = np.ascontiguousarray(code.copy())
    if radius:
        near_a = ndimage.maximum_filter(data == 1, size=2*radius+1, mode='constant', cval=0)
        near_b = ndimage.maximum_filter(data == 2, size=2*radius+1, mode='constant', cval=0)
        stable = (code == 0) | (code == 3)
        data[stable & near_a & ~near_b] = 4
        data[stable & near_b & ~near_a] = 5
        assert not np.any((data != code) & ~stable)
    pic = Image.fromarray(data)
    pic.putpalette(bytes.fromhex(''.join(c[1:] for c in PALETTE)))
    out = BytesIO()
    pic.save(out, format='PNG', optimize=True)
    raw = out.getvalue()
    assert np.array_equal(np.asarray(Image.open(BytesIO(raw))),data)
    return raw

class Poster:
    def __init__(self, name, title, desc, height=HEIGHT, mast_detail=None):
        self.name = name
        self.maps = []
        mast = (HERE / 'mast.inc').read_text().strip()
        if mast_detail:
            mast = mast.replace('Satellite maps of the coastline · 2024 and 2026', escape(mast_detail))
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'lang="en" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
            'role="img" aria-labelledby="title description" '
            'style="font-family:&quot;Helvetica Neue&quot;,Arial,sans-serif;font-variant-numeric:tabular-nums">',
            f'<title id="title">{escape(title)}</title>',
            f'<desc id="description">{escape(desc)}</desc>',
            f'<metadata>{URL} · {" ".join(CREDIT)}</metadata>',
            f'<rect width="{WIDTH}" height="{height}" fill="{PAPER}"/>',
            mast
        ]

    def add(self, element):
        self.parts.append(element)

    def text(self, x, y, text, size, weight=450, fill=INK, align='start', spacing=0, **kw):
        effect = kw.get('effect','')
        self.add(f'<text x="{x:g}" y="{y:g}" fill="{fill}" font-size="{size:g}" font-weight="{weight}" '
                 f'text-anchor="{align}" letter-spacing="{spacing:g}" {effect}>{escape(text)}</text>')

    def line(self, points, color=RULE, width=1.5, style=''):
        coords = ' '.join(f'{x:.3f},{y:.3f}' for x,y in points)
        self.add(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width:g}" '
                 f'stroke-linejoin="round" {style}/>')

    def box(self,x,y,w,h,color):
        self.add(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{color}"/>')

    def label(self,x,y,words,points,align='start',color=MAP_TX):
        self.line(points, '#C4DCE4',1.4)
        self.text(x,y,words,24,500,color,align,-0.15)

    def image(self,code,left,top,width,extent,radius):
        x0,y0,x1,y1 = extent
        src = code[y0:y1,x0:x1]
        assert src.shape==(y1-y0,x1-x0)
        data = raster(src,radius)
        scale = width/(x1-x0)
        height = (y1-y0)*scale
        pixels = base64.b64encode(data).decode('ascii')
        self.add(f'<image x="{left:g}" y="{top:g}" width="{width:g}" height="{height:.8f}" '
                 f'preserveAspectRatio="none" xlink:href="data:image/png;base64,{pixels}"/>')
        self.maps.append(dict(utm='EPSG:32640', resolution_m=10, extent_cells=list(extent),
                              png_sha256=sha(data), halo_cells=radius, scale=scale,
                              svg_x=left,svg_y=top,svg_width=width,svg_height=height))
        return scale

    def scalebar(self,x,y,km,unit,north_x=None):
        end = x + 100*km*unit
        self.line([(x,y-8),(x,y),(end,y),(end,y-8)],PAPER,2.5)
        self.text((x+end)/2,y-12,f'{km:g} km',21,550,MAP_TX,'middle')
        nx = x-52 if north_x is None else north_x
        self.text(nx,y-38,'N',19,700,MAP_TX,'middle')
        self.add(f'<path fill="{MAP_TX}" d="M{nx} {y-31}l10 32 -10 -7 -10 7Z"/>')

    def footer(self,lines):
        for k, (words, size, weight, fill) in enumerate(lines):
            self.text(50,1274+37*k,words,size,weight,fill,spacing=-.2)
        self.line([(50,1374),(1150,1374)],LINE)
        self.text(50,1409,CREDIT[0],22,500,MUTED)
        self.text(50,1439,CREDIT[1],22,500,MUTED)
        self.text(50,1477,URL[8:],22,650,INK)
        self.text(1150,1477,'Grid north · UTM 40N',22,600,MUTED,'end')

    def save(self, out):
        raw = '\n'.join(self.parts+['</svg>'])+'\n'
        doc = ElementTree.fromstring(raw)
        images = doc.findall('.//{http://www.w3.org/2000/svg}image')
        assert len(images) == len(self.maps)
        for info, part in zip(self.maps,images):
            attr = part.attrib['{http://www.w3.org/1999/xlink}href']
            assert attr.startswith('data:image/png;base64,') and sha(base64.b64decode(attr.split(',')[1])) == info['png_sha256']
        filename = out / (self.name+'.svg')
        filename.write_text(raw, encoding='utf-8')
        return dict(sha256=sha(filename.read_bytes()),maps=self.maps)

def overview(code, rows):
    r = rows['full-grid']
    headline = number(r['different'])+' cells changed class.'
    deck = 'The two totals were just '+number(r['difference'])+' cells apart.'
    p = Poster('main',headline+' '+deck,
        'Dubai coast. Between the 2024 and 2026 maps, 76,083 cells switched from sea to non-sea '
        'and 76,042 switched from non-sea to sea. The number outside the sea mask rose from '
        '13,030,748 to 13,030,789. The colours trace class changes on a 10 m grid. '
        'The map widens fine edges by up to three cells for visibility. This is not a measure of reclamation.')
    p.text(50,155,headline,65,750,INK,spacing=-1.9)
    p.text(50,209,deck,43,500,MUTED,spacing=-.75)
    scale = p.image(code,50,239,1100,(0,0,code.shape[1],code.shape[0]),3)
    p.text(87,295,'2024 TO 2026  ·  10 m GRID',23,700,MAP_LABEL,spacing=1.25)
    p.line([(87,315),(456,315)])
    for y,color,words,n in [(365,WARM,'Sea to non-sea',r['sea_to_nonsea']),
                            (535,COOL,'Non-sea to sea',r['nonsea_to_sea'])]:
        p.box(88,y-21,21,21,color)
        p.text(126,y,words,30,550,MAP_TX,spacing=-.2)
        p.text(84,y+83,number(n),76,725,color,spacing=-2)
        p.text(330,y+82,'cells',25,500,MAP_LABEL)
    p.label(833,331,'Dubai Islands',[(845,324),(865,324),(890,305)],'end')
    p.label(502,563,'The World',[(515,556),(531,556),(550,548)],'end')
    p.label(459,786,'Palm Jumeirah',[(475,779),(495,779),(517,786)],'end')
    p.label(130,879,'Palm Jebel Ali',[(220,896),(220,932),(237,955)])
    p.label(816,717,'Dubai Water Canal',[(804,710),(780,710),(793,639)])
    p.label(666,819,'Dubai Harbour',[(654,813),(633,813),(603,827)])
    p.label(521,1033,'Jebel Ali port',[(508,1026),(484,1026),(443,1020)])
    p.text(715,900,'NON-SEA CELLS',22,700,MAP_LABEL,spacing=2)
    p.line([(715,919),(1112,919)])
    for y,year in [(976,2024),(1041,2026)]:
        p.text(715,y,f'{year}',29,600,MAP_LABEL)
        p.text(1112,y,number(r[f'nonsea_{year}']),47,700,PAPER,'end',-1.1)
    p.line([(715,1063),(1112,1063)])
    p.text(715,1117,'Difference',28,600,MAP_TX)
    p.text(1112,1117,signed(r['difference']),44,700,WARM,'end',-.6)
    p.scalebar(1011,1194,5,scale)
    for x,fill,words in [(421,SEA,'Sea both years'),(656,OTHER,'Non-sea both years')]:
        p.box(x,1171,21,21,MAP_TX)
        p.box(x+2,1173,17,17,fill)
        p.text(x+32,1189,words,22,500,MAP_TX)
    p.footer([
      ('Sea means water mapped as connected to the Gulf. Everything else counts as non-sea.',25,500,INK),
      ('A change in class alone cannot tell us how much land was reclaimed.',25,500,INK),
      ('Colour extends up to three cells past fine edges for visibility. Counts use the 10 m grid.',24,450,MUTED)
    ])
    return p


def focus_map(p, code, zones, paths, name, x, y, size, extent, km):
    idx = list(paths).index(name)+1
    x0,y0,x1,y1 = extent
    assert x1-x0 == y1-y0
    # Context outside the selected area depicts the 2024 classes without highlighting.
    assert (zones == idx).sum() == np.count_nonzero(zones[y0:y1,x0:x1] == idx)
    local = code[y0:y1,x0:x1]
    selected = zones[y0:y1,x0:x1] == idx
    img = np.where(selected, local, 3*(local//2)).astype('uint8')
    scale = p.image(img,x,y,size,(0,0,x1-x0,y1-y0),0)
    p.maps[-1].update(extent_cells=list(extent),selection=name,context='2024 classes')
    vertices = [(x+(xx-x0)*scale,y+(yy-y0)*scale) for xx,yy in paths[name]]
    assert all(x<xx<x+size and y<yy<y+size for xx,yy in vertices)
    p.line(vertices,'#061F2A',3,'stroke-dasharray="8 5"')
    p.line(vertices,MAP_TX,1.8,'stroke-dasharray="8 5"')
    p.scalebar(x+size-84-100*km*scale,y+size-28,km,scale,north_x=x+size-34)

def detail(code,zones,paths,rows):
    title = 'The boundary changes the answer.'
    deck = 'Change in non-sea cells on Dubai’s 10 m grid, 2024 to 2026'
    p = Poster('detail',title,
        'The 11 study zones together had 33,807 more non-sea cells in 2026 than in 2024. '
        'The remaining grid had 33,766 fewer, leaving a net difference of 41 cells. '
        'Both close-ups are inside the 11 study zones. The largest increase was at Palm Jebel Ali '
        'and the largest decrease was in the Creek extension and Dubai Water Canal zone. '
        'Satellite classes do not establish physical changes on the ground.')
    p.text(50,155,title,64,750,INK,spacing=-1.9)
    p.text(50,209,deck,38,500,MUTED,spacing=-.6)
    p.line([(50,240),(1150,240)],LINE)
    p.line([(50,402),(1150,402)],LINE)
    for x in (430,850):
        p.line([(x,268),(x,374)],LINE)
    inc,dec = '#B84018', '#05776F'
    for x,region,words,colour in [(50,'eleven-zones','11 study zones',inc),
                                   (485,'rest-of-grid','Rest of the grid',dec),
                                   (905,'full-grid','Entire grid',INK)]:
        n = rows[region]['difference']
        p.text(x,290,words,30,550,INK)
        p.text(x-2,370,signed(n),75,750,colour,spacing=-2)
    p.text(50,460,'The largest shifts within the 11 zones',39,700,INK,spacing=-.7)
    left,right = 'palm-jebel-ali','creek-extension-and-canal'
    assert max(paths,key=lambda k:rows[k]['difference']) == left
    assert min(paths,key=lambda k:rows[k]['difference']) == right
    for x,name,slug,extent in [(50,'Palm Jebel Ali',left,(495,3280,1745,4530)),
                                (615,'Creek extension and canal',right,(3395,1245,4645,2495))]:
        r = rows[slug]
        p.text(x,514,name,31,550,MUTED,spacing=-.4)
        focus_map(p,code,zones,paths,slug,x,536,535,extent,2)
        for yy,colour,words,k in [(1120,'#E4572E','Sea to non-sea','sea_to_nonsea'),
                                  (1163,'#05776F','Non-sea to sea','nonsea_to_sea')]:
            p.box(x,yy-21,21,21,colour)
            p.text(x+36,yy,words,27,500)
            p.text(x+535,yy,number(r[k]),30,650,INK,'end')
        p.line([(x,1185),(x+535,1185)],LINE)
        p.text(x,1230,'Net change',29,650,INK)
        p.text(x+535,1230,signed(r['difference']),38,750,inc if r['difference']>0 else dec,'end',-.8)
    p.footer([
      ('Dashed lines mark the two study zones. Outside each zone, the map shows 2024.',25,500,MUTED),
      ('Sea means water mapped as connected to the Gulf. Everything else counts as non-sea.',25,500,INK),
      ('These are satellite classifications. They cannot establish how much land was reclaimed.',25,500,INK)
    ])
    return p


def cover(code, rows):
    r = rows['full-grid']
    p = Poster('cover', 'Dubai coast, 2024 and 2026',
        'Across the full 10 m grid, 152,125 cells changed class. The two non-sea totals were '
        '41 cells apart. Orange marks sea to non-sea and cyan the reverse. Palm Jebel Ali is shown '
        'in close-up, with up to two cells of colour added along fine edges for visibility.',
        height=630, mast_detail='Taza Research · 10 m coastal grid · 2024 and 2026')
    p.box(0,81,1200,500,SEA)
    scale = p.image(code,340,158,520,(491,3404,1741,4422),2)
    # Fade only the left and right edges of this editorial crop. All counts refer to the full grid.
    p.add('<defs><linearGradient id="fade">'
          f'<stop offset="0" stop-color="{SEA}"/><stop offset=".13" stop-color="{SEA}" stop-opacity="0"/>'
          f'<stop offset=".75" stop-color="{SEA}" stop-opacity="0"/><stop offset="1" stop-color="{SEA}"/>'
          '</linearGradient></defs>')
    p.box(338,157,524,426,'url(#fade)')
    p.text(600,148,number(r['different'])+' cells switched',53,750,PAPER,'middle',-1.4)
    p.text(600,193,'The two non-sea totals differ by '+number(r['difference'])+'.',30,500,MAP_LABEL,'middle',-.2)
    for x,n,color,words in [(153,r['sea_to_nonsea'],WARM,'Sea to non-sea'),
                            (1047,r['nonsea_to_sea'],COOL,'Non-sea to sea')]:
        p.text(x,340,number(n),69,750,color,'middle',-1.5)
        p.text(x,390,words,31,500,MAP_TX,'middle',-.3)
    p.text(51,517,'Map detail',21,500,MAP_LABEL)
    p.text(51,547,'Palm Jebel Ali',24,650,MAP_TX)
    p.scalebar(1046,543,2,scale)
    p.box(0,581,1200,49,INK)
    for j,line in enumerate(CREDIT):
        p.text(600,600+20*j,line,15,500,MAP_LABEL,'middle')
    return p

def build():
    cmd = argparse.ArgumentParser(description=__doc__)
    adjacent = HERE.parent
    cmd.add_argument('--source',type=Path,default=adjacent,help='Directory with src/ and public/')
    cmd.add_argument('--output',type=Path,default=HERE)
    cmd.add_argument('--svg-only',action='store_true')
    args = cmd.parse_args()
    out = args.output.resolve()
    out.mkdir(exist_ok=True, parents=True)
    code, zones, paths, proof = validate(args.source)
    rows = proof['grid_10m']
    posters = [overview(code,rows),detail(code,zones,paths,rows),cover(code,rows)]
    proof['graphics'] = {p.name: p.save(out) for p in posters}
    if not args.svg_only:
        subprocess.run(['node',str(HERE/'export.cjs'),str(out)]+[p.name for p in posters], check=True)
        for p in posters:
            f = out/(p.name+'.png')
            with Image.open(f) as img:
                assert img.size == ((WIDTH,630) if p.name == 'cover' else (2*WIDTH,2*HEIGHT))
            proof['graphics'][p.name]['png_sha256'] = sha(f.read_bytes())
    (out/'checks.json').write_text(json.dumps(proof,indent=2)+'\n',encoding='utf-8')
    print('Checked',len(proof['source_grids']),'GeoTIFFs and',proof['rows_validated'])

if __name__ == '__main__':
    build()
