"""Independent checks of source grids and tables for the Taza coastline posters."""
import csv
import hashlib
import json
from pathlib import Path
from decimal import Decimal
from itertools import combinations

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from rasterio.warp import transform_geom
from scipy import ndimage

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read_csv(file):
    with file.open('r', encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))

def validate(base):
    if not __debug__:
        raise RuntimeError('Checks require an ordinary Python run, without -O.')
    src, public = base / 'src', base / 'public'
    manifest = json.loads((src / 'masks.json').read_text())
    features = json.loads((src / 'zones.geojson').read_text())['features']
    assert len(features) == 11
    areas = read_csv(public / 'areas.csv')
    pairs = read_csv(public / 'pairs.csv')
    windows = read_csv(public / 'windows.csv')
    assert len(areas) == 28 and len(pairs) == 45 and len(windows) == 8
    assert len(manifest) == 12
    geometries = [transform_geom('EPSG:4326', 'EPSG:32640', f['geometry']) for f in features]
    slugs = [f['properties']['zone'] for f in features]
    assert len(set(slugs)) == len(slugs)
    assert all(g['type'] == 'Polygon' and len(g['coordinates']) == 1 for g in geometries)
    proof = {'source_grids': {}, 'csv': {f.name: sha(f.read_bytes()) for f in
             [public / 'areas.csv', public / 'pairs.csv', public / 'windows.csv']}}
    proof['zones'] = sha((src / 'zones.geojson').read_bytes())
    proof['masks'] = sha((src / 'masks.json').read_bytes())
    tallies = {}
    for metres in [10, 30]:
        transform = from_origin(285900, 2806530, metres, metres)
        raw = {}
        for year in (range(2017, 2027) if metres == 10 else [2024, 2026]):
            filename = 'water-%d-%dm.tif' % (year, metres)
            f = src / filename
            meta = manifest[filename]
            actual = sha(f.read_bytes())
            assert actual == meta['sha256']
            with rasterio.open(f) as ds:
                assert ds.crs.to_epsg() == 32640 and ds.transform == transform
                assert tuple(ds.bounds) == (285900, 2757000, 341040, 2806530)
                assert ds.count == 1 and ds.dtypes[0] == 'uint8'
                mask = ds.read(1)
            assert (mask.min(), mask.max()) == (0, 1)
            pack = np.packbits(mask)
            assert sha(pack.tobytes()) == meta['packed_bits_sha256']
            raw[year] = pack
            proof['source_grids'][filename] = actual
            if year == 2024:
                old = mask
            elif year == 2026:
                new = mask
        if metres == 10:
            # Check every year pair via XOR and the difference of sea totals.
            pop = np.array([bin(i).count('1') for i in range(256)], dtype='u1')
            sea = {year: int(pop[x].sum()) for year, x in raw.items()}
            expected = {(int(r['start']), int(r['end'])): r for r in pairs}
            for a, b in combinations(sorted(raw), 2):
                switches = int(pop[raw[a] ^ raw[b]].sum())
                net = sea[a] - sea[b]
                row = expected[a, b]
                assert switches == int(row['different']) and abs(net) == int(row['absolute_difference'])
                assert net == int(row['difference'])
                assert (switches + net) == 2 * int(row['sea_to_nonsea'])
                assert (switches - net) == 2 * int(row['nonsea_to_sea'])
            ranking = sorted((int(r['absolute_difference']), k) for k, r in expected.items())
            assert ranking[0] == (41, (2024, 2026)) and ranking[1][0] > 41
            proof['nearest_pair'] = ranking[0]
        # One bit per date. The old sea flag contributes the high bit.
        code = old * 2 + new
        zone = rasterize([(geom, k + 1) for k, geom in enumerate(geometries)],
                         out_shape=old.shape, transform=transform, all_touched=False, dtype='uint8')
        selections = [('full-grid', None), ('eleven-zones', zone > 0), ('rest-of-grid', zone == 0)]
        table = {r['area']: r for r in areas if int(r['grid_m']) == metres}
        assert len(table) == 14
        for area, selection in selections + [(slug, zone == k + 1) for k, slug in enumerate(slugs)]:
            values = code if selection is None else code[selection]
            both, reverse, forward, _ = map(int, np.bincount(values.ravel(), minlength=4))
            counts = dict(total_cells=values.size, nonsea_2024=both+reverse, nonsea_2026=both+forward,
                          sea_to_nonsea=forward, nonsea_to_sea=reverse,
                          different=forward+reverse, difference=forward-reverse)
            for key, n in counts.items():
                assert int(table[area][key]) == n, (metres, area, key)
            for key in ['different', 'difference']:
                assert Decimal(table[area][key+'_km2']) == Decimal(counts[key]*metres**2) / Decimal(1000000)
            tallies[metres, area] = counts
        for edge in (1, 3, 5, 7):
            row, = [r for r in windows if int(r['grid_m']) == metres and int(r['window_cells']) == edge]
            assert int(row['window_width_m']) == edge*metres
            # Exact binary erosion on each direction separately. Off-grid is unknown.
            def centres(flag):
                return int(np.count_nonzero(ndimage.minimum_filter(code == flag, size=edge,
                                                                mode='constant', cval=0)))
            plus, minus = centres(2), centres(1)
            assert (plus,minus,plus+minus,plus-minus) == tuple(int(row[k]) for k in
                ['sea_to_nonsea','nonsea_to_sea','different','difference'])
        if metres == 10:
            change = code
            zones = zone
            paths = {slug: [(~transform) * tuple(coord) for coord in geom['coordinates'][0]]
                     for slug, geom in zip(slugs, geometries)}
    proof['rows_validated'] = dict(areas=len(areas), pairs=len(pairs), windows=len(windows))
    proof['grid_10m'] = {a: row for (s,a), row in tallies.items() if s == 10}
    proof['grid_30m'] = tallies[30, 'full-grid']
    return change, zones, paths, proof
