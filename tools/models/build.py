"""python tools/models/build.py <group> [names...]  Builds model packs in parallel."""
import importlib, os, sys, time; sys.path.insert(0, os.path.dirname(__file__))
from concurrent.futures import ProcessPoolExecutor
def job(a):
    from kit import Model; mod, n, l, nl = a; m = Model(n, l); m.ground = mod != 'weapons'; m.aomin = .3 if mod == 'weapons' else 0; t = time.time(); print(end='') ; importlib.import_module(mod).ALL[n](m); m.parts or hasattr(m, 'o') or sys.exit(f'{n} lod {l}: no geometry'); hasattr(m, 'o') or m.bake(); m.parts = None; return n, l, m, time.time() - t
if __name__ == '__main__':
    from kit import Pack, ROOT; import pickle
    g = sys.argv[1]; mod = importlib.import_module(g); names = sys.argv[2:] or list(mod.ALL); nl = getattr(mod, 'LODS', 3); C = f'{ROOT}/.cache/models/{g}'; os.makedirs(C, exist_ok=True); res = {}
    with ProcessPoolExecutor(4) as ex:
        for n, l, m, t in ex.map(job, sorted([(g, n, l, nl) for n in names for l in range(nl)], key=lambda a: a[2])): res.setdefault(n, {})[l] = m
    for n in res: pickle.dump([res[n][l] for l in range(nl)], open(f'{C}/{n}.pkl', 'wb'))
    groups = getattr(mod, 'PACKS', {g: list(mod.ALL)})
    for pn, ns in groups.items():
        p = Pack()
        for n in ns:
            if os.path.exists(f'{C}/{n}.pkl'): L = pickle.load(open(f'{C}/{n}.pkl', 'rb')); p.add(n, L, getattr(mod, 'EXTRA', {}).get(n)); print(n, [int(x.o['idx'].size / 3) for x in L], end='  ')
        print('\n', pn, p.save(pn) // 1024, 'KB')
