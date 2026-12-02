import os, sys, gzip, brotli, json
from multiprocessing import Pool
SRC, OUT = sys.argv[1], sys.argv[2]
files = [os.path.relpath(os.path.join(d, f), SRC) for d, _, fs in os.walk(SRC) if '/.' not in d.replace(SRC, '') for f in fs if f.endswith('.glb')]
def job(rel):
    raw = open(os.path.join(SRC, rel), 'rb').read()
    res = {'f': rel, 'raw': len(raw)}
    for ext, data in (('br', brotli.compress(raw, quality=11, lgwin=24)), ('gz', gzip.compress(raw, 9, mtime=0))):
        res[ext] = len(data)
        if len(data) <= 0.97 * len(raw):
            p = os.path.join(OUT, rel + '.' + ext); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(data)
    return res
with Pool(10) as p: rs = p.map(job, files, chunksize=4)
raw = sum(r['raw'] for r in rs); br = sum(min(r['br'], r['raw']) if r['br'] <= .97*r['raw'] else r['raw'] for r in rs); gz = sum(min(r['gz'], r['raw']) if r['gz'] <= .97*r['raw'] else r['raw'] for r in rs)
json.dump(rs, open(os.path.join(OUT, '_precomp.json'), 'w'))
print(f"GLB {len(rs)} · raw {raw/1e6:.0f} MB · br {br/1e6:.0f} MB ({100*br/raw:.1f}%) · gz {gz/1e6:.0f} MB ({100*gz/raw:.1f}%) · с .br: {sum(r['br']<=.97*r['raw'] for r in rs)} · с .gz: {sum(r['gz']<=.97*r['raw'] for r in rs)}")
