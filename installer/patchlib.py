# -*- coding: utf-8 -*-
"""Rebuilds the mod pack from the player's own game files + small differences. No game file is stored in the patch.

A "node" says how to make some bytes from the matching source bytes:
  ["same"]                      identical to the source
  ["bs", blob]                  bsdiff against the source
  ["new", blob]                 file made for this mod (no source in the game)
  ["yaz0", node, level, align]  decompress, apply, compress
  ["fix", node, blob]           bsdiff against the result of node (same files, other padding)
  ["sarc", {name: node}, [removed names], {new name: name it is based on}]
"""
import bz2, hashlib, os
import bsdiff4, oead

sha = lambda b: hashlib.sha256(b).hexdigest()
unyaz = lambda b: bytes(oead.yaz0.decompress(b))
yaz = lambda b, level=7, align=0: bytes(oead.yaz0.compress(b, align, level))


def apply(node, src, blob):
    kind = node[0]
    if kind == "same": return src
    if kind == "bs": return bsdiff4.patch(src, blob(node[1]))
    if kind == "new": return bz2.decompress(blob(node[1]))
    if kind == "fix": return bsdiff4.patch(apply(node[1], src, blob), blob(node[2]))
    if kind == "yaz0": return yaz(apply(node[1], unyaz(src), blob), *node[2:])
    if kind == "sarc":
        s = oead.Sarc(src); old = {f.name: bytes(f.data) for f in s.get_files()}
        w = oead.SarcWriter.from_sarc(s); based = node[3]
        for n in node[2]: del w.files[n]
        for n, c in node[1].items(): w.files[n] = apply(c, old.get(based.get(n, n), b""), blob)
        return bytes(w.write()[1])
    raise ValueError(kind)


ROLES = {"0005000e101c9500": "update", "00050000101c9500": "game", "0005000c101c9500": "dlc"}


def title_of(folder):
    """title id of an extracted Wii U title folder, or None"""
    for f in ("code/app.xml", "meta/meta.xml"):
        try: t = open(os.path.join(folder, f), encoding="utf-8", errors="replace").read(20000).lower()
        except OSError: continue
        i = t.find("<title_id")
        if i >= 0: return t[t.index(">", i) + 1:t.index("<", i + 1)].strip()
    return None


def find_titles(roots, depth=3):
    """{role: [content folders]} for the European game, looking a few folders deep"""
    out = {}; seen = set()
    def walk(d, k):
        key = os.path.normcase(os.path.abspath(d))
        if key in seen: return
        seen.add(key)
        try: subs = [e.path for e in os.scandir(d) if e.is_dir()]
        except OSError: return
        names = {os.path.basename(x).lower() for x in subs}
        if "content" in names:
            role = ROLES.get(title_of(d) or "")
            if role: out.setdefault(role, []).append(os.path.join(d, "content"))
            return
        if k:
            for x in subs: walk(x, k - 1)
    for r in roots: walk(r, depth)
    return out


def build(manifest, blob, titles, dst, progress=lambda i, n, name: None):
    """writes the pack into dst; returns the list of skipped DLC files; raises RuntimeError with a readable reason"""
    files = manifest["files"]; skipped = []
    for i, f in enumerate(files):
        progress(i, len(files), f["path"])
        src = b""
        if f["role"]:
            for c in titles.get(f["role"], []):
                p = os.path.join(c, *f["src"].split("/"))
                if os.path.isfile(p):
                    src = open(p, "rb").read()
                    if sha(src) == f["src_sha"]: break
                    src = b""
            if not src:
                if f["role"] == "dlc" and not titles.get("dlc"): skipped.append(f["path"]); continue
                raise RuntimeError(f"{f['role']}: {f['src']}")
        data = apply(f["node"], src, blob)
        if sha(data) != f["sha"]: raise RuntimeError("bad result: " + f["path"])
        p = os.path.join(dst, *f["path"].split("/")); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as o: o.write(data)
    return skipped
