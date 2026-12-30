# -*- coding: utf-8 -*-
"""Makes installer/patch.zip (differences only) from a finished pack and your own game files.
Usage: python installer/make_patch.py PACK_DIR GAMES_DIR"""
import bz2, json, os, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bsdiff4, oead
from patchlib import apply, find_titles, sha, unyaz, yaz

SKIP = {"text_changes.txt"}
BASED = {"content/Actor/Pack/TwnObj_BonfireSword_A_01.sbactorpack": "Actor/Pack/TwnObj_Village_SheikerChair_A_01.sbactorpack"}


def encode(t, s, blobs, log, name):
    if t == s: return ["same"]
    def put(kind, b): blobs.append(b); return [kind, len(blobs) - 1]
    if s and t[:4] == s[:4] == b"Yaz0":
        d = unyaz(t); al = int.from_bytes(t[8:12], "big")
        lv = next((n for n in (7, 9, 8, 6, 5, 4, 3, 2, 1) if yaz(d, n, al) == t), 7)
        return ["yaz0", encode(d, unyaz(s), blobs, log, name), lv, al]
    if s and t[:4] == s[:4] == b"SARC":
        S, T = ({f.name: bytes(f.data) for f in oead.Sarc(x).get_files()} for x in (s, t))
        kids = {}; based = {}
        for n, d in T.items():
            if S.get(n) == d: continue
            b = n
            if n not in S:      # renamed copy: same extension, closest size
                c = [k for k in S if os.path.splitext(k)[1] == os.path.splitext(n)[1] and os.path.dirname(k) == os.path.dirname(n)]
                if c: b = min(c, key=lambda k: (S[k] != d, abs(len(S[k]) - len(d)))); based[n] = b
            kids[n] = encode(d, S.get(b, b""), blobs, log, name + "//" + n)
        node = ["sarc", kids, [n for n in S if n not in T], based]
        got = apply(node, s, blobs.__getitem__)
        if got != t:        # another padding or order: a small diff makes it exact; a big one only means another compressor
            b = bsdiff4.diff(got, t); print("  layout", name, len(got), len(t), "diff", len(b))
            if len(b) < 60000: blobs.append(b); return ["fix", node, len(blobs) - 1]
        return node
    if s:
        b = bsdiff4.diff(s, t); log.append((len(b), len(t), name)); return put("bs", b)
    b = bz2.compress(t); log.append((len(b), len(t), "NEW " + name)); return put("new", b)


def deep(x):
    if x[:4] == b"Yaz0": return deep(unyaz(x))
    if x[:4] == b"SARC": return sorted((f.name, deep(bytes(f.data))) for f in oead.Sarc(x).get_files())
    return sha(x)


def job(a):
    path, full, role, srcrel, src = a
    t = open(full, "rb").read(); s = open(src, "rb").read() if src else b""
    blobs, log = [], []; node = encode(t, s, blobs, log, path); r = apply(node, s, blobs.__getitem__)
    assert r == t or deep(r) == deep(t), path
    return dict(path=path, role=role, src=srcrel, src_sha=sha(s) if src else None, sha=sha(r), node=node), blobs, log, r == t


def main(pack, games):
    T = find_titles([games]); jobs = []
    for d, _, fs in os.walk(pack):
        for f in fs:
            full = os.path.join(d, f); path = os.path.relpath(full, pack).replace("\\", "/")
            if path in SKIP: continue
            top, _, rel = path.partition("/"); rel = BASED.get(path, rel)
            for role in {"content": ("update", "game"), "aoc": ("dlc",)}.get(top, ()):
                hit = next((os.path.join(c, rel) for c in T.get(role, []) if os.path.isfile(os.path.join(c, rel))), None)
                if hit: jobs.append((path, full, role, rel, hit)); break
            else: jobs.append((path, full, None, None, None))
    jobs.sort(key=lambda j: -os.path.getsize(j[1]))
    files, log, exact = [], [], 0
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch.zip")
    with ProcessPoolExecutor(6) as X, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as Z:
        n = 0
        for f, blobs, lg, ok in X.map(job, jobs):
            def move(x):      # local blob numbers -> global
                if x[0] in ("bs", "new"): x[1] += n
                elif x[0] == "yaz0": move(x[1])
                elif x[0] == "fix": move(x[1]); x[2] += n
                elif x[0] == "sarc":
                    for c in x[1].values(): move(c)
            move(f["node"])
            for i, b in enumerate(blobs): Z.writestr(str(n + i), b)
            n += len(blobs); files.append(f); log += lg; exact += ok
        files.sort(key=lambda f: f["path"]); Z.writestr("manifest.json", json.dumps({"files": files}, ensure_ascii=False))
    print("files", len(files), "byte-identical", exact, "blobs", n, "patch size", os.path.getsize(out))
    for x in sorted(log, reverse=True)[:22]: print("  diff %d of %d  %s" % x)
    for x in log:
        if x[2].startswith("NEW"): print("  no source: %d  %s" % (x[1], x[2]))


if __name__ == "__main__": main(*sys.argv[1:3])
