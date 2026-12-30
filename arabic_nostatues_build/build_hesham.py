import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
"""Build a Wii U (EU) Bootup_EUen.pack from Hesham's Switch translation.

Text: Hesham (Switch, little-endian, plain Arabic) -> shaped presentation forms like the Wii U patch.
Control tags: taken from the Wii U message with the same label when the tag sequence matches,
otherwise byte-swapped from the Switch tag. Messages Hesham lacks keep the old Wii U patch text.
Then the same idol / prayer / wish word rules and overrides as the first build.
"""
import os, re, sys, struct, json
import oead
sys.path.insert(0, os.path.dirname(__file__))
from msbt import Msbt, plain
from shape import shape, unshape
from rules import RULES, FORBIDDEN, OVERRIDES
from rules_hesham import HESHAM_RULES, NOT_FORBIDDEN, EXTRA_FORBIDDEN
from rules_round4 import ROUND4, ROUND4_FORBIDDEN
from rules_workshop import WORKSHOP, WORKSHOP_DEFAULT
FORBIDDEN = [w for w in FORBIDDEN if w not in NOT_FORBIDDEN] + EXTRA_FORBIDDEN

HESHAM_PACK, OLD_PACK, NOST_PACK, OUT_PACK, REPORT = sys.argv[1:6]
PL = "ء-يٱ-ۓ"


def load(pack):
    outer = oead.Sarc(open(pack, "rb").read())
    name = [f.name for f in outer.get_files() if f.name.startswith("Message/")][0]
    return outer, name, oead.Sarc(oead.yaz0.decompress(outer.get_file(name).data))


def le_labels(d):
    """label -> raw text (UTF-16LE) for a little-endian MSBT."""
    e = "<"
    nsec = struct.unpack(e + "H", d[0xE:0x10])[0]; off = 0x20; secs = {}
    for _ in range(nsec):
        m = d[off:off + 4]; sz = struct.unpack(e + "I", d[off + 4:off + 8])[0]
        secs[m] = d[off + 16:off + 16 + sz]; off = (off + 16 + sz + 15) & ~15
    b = secs[b"TXT2"]; n = struct.unpack(e + "I", b[:4])[0]
    offs = [struct.unpack(e + "I", b[4 + i * 4:8 + i * 4])[0] for i in range(n)] + [len(b)]
    tx = [b[offs[i]:offs[i + 1]] for i in range(n)]
    lb = secs[b"LBL1"]; out = {}
    for i in range(struct.unpack(e + "I", lb[:4])[0]):
        cnt, p = struct.unpack(e + "II", lb[4 + i * 8:12 + i * 8])
        for _ in range(cnt):
            l = lb[p]; nm = lb[p + 1:p + 1 + l].decode(); idx = struct.unpack(e + "I", lb[p + 1 + l:p + 5 + l])[0]
            out[nm] = tx[idx]; p += 5 + l
    return out


def segs(raw, e):
    """[('t', str) | ('g', (group, type), bytes)] ; tag bytes are in the file's endianness."""
    out, i, cur = [], 0, bytearray()
    enc = "utf-16-le" if e == "<" else "utf-16-be"
    while i + 1 < len(raw):
        c = struct.unpack(e + "H", raw[i:i + 2])[0]
        if c in (0x0E, 0x0F, 0):
            if cur:
                out.append(("t", bytes(cur).decode(enc))); cur = bytearray()
            if c == 0:
                break
            if c == 0x0E:
                g, t, sz = struct.unpack(e + "HHH", raw[i + 2:i + 8]); n = 8 + sz; key = (g, t)
            else:
                n = 6; key = ("end",)
            out.append(("g", key, raw[i:i + n])); i += n
            continue
        cur += raw[i:i + 2]; i += 2
    if cur:
        out.append(("t", bytes(cur).decode(enc)))
    return out


U32_TAGS = {(1, 0), (1, 1), (1, 3)}  # wait frames, float, wait frames: one 32-bit value (swapping halves froze the game)


def swap_tag(b):
    """Switch tag -> Wii U. Fields are 16-bit (header, params, UTF-16 strings) except the types handled below."""
    key = struct.unpack("<HH", b[2:6]) if b[:2] == b"\x0e\x00" and len(b) >= 8 else None
    sw = lambda x, n: b"".join(x[i:i + n][::-1] for i in range(0, len(x), n))
    if key in U32_TAGS:
        return sw(b[:8], 2) + sw(b[8:], 4)
    if key == (3, 1):                       # two single bytes
        return sw(b[:8], 2) + b[8:]
    if key == (1, 4):                       # u16, u16, then two single bytes
        return sw(b[:12], 2) + b[12:]
    n = len(b) & ~1
    return sw(b[:n], 2) + b[n:]


def _pat(o):
    return re.compile(rf"(?<![{PL}])" + r"[ \n]+".join(map(re.escape, o.split(" "))) + rf"(?![{PL}])")


NL = chr(10)


def _repl(n):
    def f(m):
        if NL in n or NL not in m[0] or " " not in n:
            return n
        # keep the line break at about the same place
        pos = m[0].index(NL) / max(1, len(m[0]))
        sp = [i for i, c in enumerate(n) if c == " "]
        k = min(sp, key=lambda i: abs(i / len(n) - pos))
        return n[:k] + NL + n[k + 1:]
    return f


SHAPED_RULES = [(_pat(o), _repl(n)) for o, n in HESHAM_RULES + RULES + ROUND4]
FORB = re.compile(rf"(?<![{PL}])(" + "|".join(map(re.escape, sorted(list(FORBIDDEN) + ROUND4_FORBIDDEN, key=len, reverse=True))) + rf")(?![{PL}])")
HARAKAT = re.compile(r"[ً-ٰٓ۫]")


def edit(s):
    for p, n in SHAPED_RULES:
        s = p.sub(n, s)
    return s


AR_RUN = re.compile(r"[ﭐ-﷿ﹰ-ﻼ]+")
LTR_RUN = re.compile(r"([A-Za-z0-9]+(?:[.,:/+\-][A-Za-z0-9]+)*%?)")
MIRROR = str.maketrans("()[]<>«»", ")(][><»«")


def is_reversed(raw):
    """Old Wii U patch stores menu/map texts in visual (reversed) order. Returns True/False/None (unknown)."""
    lg = rv = 0
    for w in AR_RUN.findall(plain(raw)):
        u = unshape(w)
        if len(u) < 2:
            continue
        lg += shape(u) == w
        rv += shape(unshape(w[::-1])) == w[::-1]
    return None if lg == rv else rv > lg


def visual(text):
    """Logical shaped text -> visual order, line by line; Latin/number runs stay left-to-right."""
    out = []
    for line in text.split("\n"):
        parts = LTR_RUN.split(line)
        out.append("".join(p if i % 2 else p[::-1].translate(MIRROR) for i, p in reversed(list(enumerate(parts)))))
    return "\n".join(out)


def build_override(template_raw, text):
    tags = [x for x in segs(template_raw, ">") if x[0] == "g"]
    parts = re.split(r"(\{\d+\.\d+\})", text)
    out, ti = b"", 0
    for p in parts:
        m = re.fullmatch(r"\{(\d+)\.(\d+)\}", p)
        if m:
            tag = tags[ti]; ti += 1
            assert tag[1] == (int(m[1]), int(m[2])), (text, tag[1])
            out += tag[2]
        elif p:
            out += shape(p).encode("utf-16-be")
    assert ti == len(tags), ("tag count", text)
    return out + b"\x00\x00"


def build_workshop(raw, text):
    tags = [x for x in segs(raw, ">") if x[0] == "g" and x[1][0] in (1, 2)]   # choices/waits (1.x), inserted names/numbers (2.x)
    ins = [t for t in tags if t[1][0] == 2]; end = [t for t in tags if t[1][0] == 1 and tuple(t[1][:2]) not in ((1, 0), (1, 1), (1, 3))]   # pauses dropped
    parts = text.split("{N}")
    if text != WORKSHOP_DEFAULT:
        assert len(ins) == len(parts) - 1, ("inserted tags", text, ins)
    out = shape(parts[0]).encode("utf-16-be")
    for t, p in zip(ins, parts[1:]):
        out += t[2] + shape(p).encode("utf-16-be")
    return out + b"".join(t[2] for t in end) + b"\x00\x00"


# Logical-order messages are drawn in mirrored text boxes (scale x = -1 with a mirrored font), so anything that
# reads left-to-right (numbers, Latin words) must be stored backwards. Numbers the game inserts by tag are flipped by
# patch_ArabicNumbers.asm; here only the order of joined tags (minutes:seconds.ms) is swapped.
FLIP = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:[ .:/\-]+[A-Za-z0-9]+)*|[0-9]+(?:[.,:/][0-9]+)*%?")
NUM_TAGS = {(2, n) for n in (2, 9, 12, 14, 15, 16, 17, 18, 19)}
SEP = re.compile(r"[ :.,]{0,3}")


def flip_ltr(raw):
    sg = segs(raw, ">")
    toks = [["t", FLIP.sub(lambda m: m[0][::-1], x[1])] if x[0] == "t" else ["g", x[1], x[2]] for x in sg]
    i = 0
    while i < len(toks):
        if toks[i][0] == "g" and toks[i][1] in NUM_TAGS:
            slots, pend, j = [i], [], i + 1
            while j < len(toks):
                if toks[j][0] == "g" and toks[j][1] in NUM_TAGS:
                    slots += pend + [j]; pend = []
                elif toks[j][0] == "t" and SEP.fullmatch(toks[j][1]):
                    pend.append(j)
                elif toks[j][0] == "t":
                    break
                j += 1
            vals = [toks[k] for k in slots][::-1]
            for k, v in zip(slots, vals):
                toks[k] = ["t", v[1][::-1]] if v[0] == "t" else v
            i = slots[-1]
        i += 1
    return b"".join(x[1].encode("utf-16-be") if x[0] == "t" else x[2] for x in toks) + b"\x00\x00"


h_outer, _, h_inner = load(HESHAM_PACK)
o_outer, msg_name, o_inner = load(OLD_PACK)
_, _, n_inner = load(NOST_PACK)
n_msbt = {f.name: Msbt(bytes(f.data)) for f in n_inner.get_files()}
h_files = {f.name for f in h_inner.get_files()}
# original game text (English, update v208): the old translation has a broken label (Demo6*10) the game cannot find
GAME = _R+r"\games\The Legend of Zelda Breath of the Wild [Update] [0005000e101c9500]\content\Pack\Bootup_EUen.pack"
g_msbt = {f.name: Msbt(bytes(f.data)) for f in load(GAME)[2].get_files()}

writer = oead.SarcWriter.from_sarc(o_inner)
stats = dict(hesham=0, kept_old=0, swapped_tags=0, override=0, rule_edits=0)
log, warn, glyphs = [], [], set()
for f in o_inner.get_files():
    m = Msbt(bytes(f.data)); g = g_msbt[f.name]
    if set(m.labels.values()) != set(g.labels.values()):
        miss = set(g.labels.values()) - set(m.labels.values()); extra = set(m.labels.values()) - set(g.labels.values())
        assert len(m.texts) == len(g.texts) and len(miss) == len(extra) == 1, (f.name, miss, extra)
        good, wrong = miss.pop(), extra.pop()
        print("label fixed", f.name, wrong, "->", good)
        at = {(good if v == wrong else v): k for k, v in m.labels.items()}
        lb = bytearray(g.sec(b"LBL1")[1])          # the game's own table (right hash buckets), our text numbers
        for k in range(struct.unpack(">I", lb[:4])[0]):
            cnt, q = struct.unpack(">II", lb[4 + k * 8:12 + k * 8])
            for _ in range(cnt):
                ln = lb[q]; nm = lb[q + 1:q + 1 + ln].decode()
                struct.pack_into(">I", lb, q + 1 + ln, at[nm]); q += 5 + ln
        m.sec(b"LBL1")[1] = bytes(lb); m.labels = m._labels()
        assert {v: k for k, v in m.labels.items()} == at
    h = le_labels(bytes(h_inner.get_file(f.name).data)) if f.name in h_files else {}
    dirs = [is_reversed(raw) for raw in m.texts]
    known = [d for d in dirs if d is not None]
    file_rev = bool(known) and sum(known) > len(known) - sum(known)
    for i, raw in enumerate(m.texts):
        rev = file_rev if dirs[i] is None else dirs[i]
        logical = None
        label = m.labels.get(i, i)
        key = f"{f.name}|{label}"
        if key in OVERRIDES:
            tpl = n_msbt[f.name].texts[i] if key.startswith("DemoMsg/Demo034") else raw
            new = build_override(tpl, OVERRIDES[key]); stats["override"] += 1
        elif key in WORKSHOP or "/Npc_DressFairy_0" in key or "/HorseGod001.msbt" in key:
            assert not rev, key
            new = build_workshop(raw, WORKSHOP.get(key, WORKSHOP_DEFAULT)); stats["workshop"] = stats.get("workshop", 0) + 1
        elif label in h:
            hs = segs(h[label], "<")
            old_tags = [x for x in segs(raw, ">") if x[0] == "g"]
            same = [x[1] for x in hs if x[0] == "g"] == [x[1] for x in old_tags]
            if not same:
                stats["swapped_tags"] += 1
            out, lout, ti, edited = b"", "", 0, False
            for x in hs:
                if x[0] == "t":
                    t = HARAKAT.sub("", x[1]); t2 = edit(t); edited |= t2 != t
                    # glyphs the Wii U font lacks
                    st = shape(t2).replace("ﯩ", "ـ").replace("・", "•")
                    lout += st
                    out += (visual(st) if rev else st).encode("utf-16-be")
                else:
                    out += old_tags[ti][2] if same else swap_tag(x[2]); ti += 1
            new = out + b"\x00\x00"
            logical = lout
            stats["reversed"] = stats.get("reversed", 0) + rev
            stats["hesham"] += 1; stats["rule_edits"] += edited
            if edited:
                log.append((key, plain_h := "".join(x[1] if x[0] == "t" else "{%s}" % ".".join(map(str, x[1])) for x in hs),
                            unshape(plain(new))))
        else:
            new = raw; stats["kept_old"] += 1
        if not rev and not re.search(r"StaffRoll|ReadyGo|ActorType/NPC|ErrorMessage", f.name):
            fl = flip_ltr(new); stats["flipped"] = stats.get("flipped", 0) + (fl != new); new = fl
        m.texts[i] = new
        txt = plain(new)
        glyphs.update(txt)
        left = FORB.findall(HARAKAT.sub("", unshape(logical if logical is not None else txt)))
        if left:
            warn.append((key, left, unshape(txt)))
    writer.files[f.name] = m.build()

_, inner_bytes = writer.write()
ow = oead.SarcWriter.from_sarc(o_outer)
ow.files[msg_name] = oead.yaz0.compress(inner_bytes)
_, outer_bytes = ow.write()
open(OUT_PACK, "wb").write(outer_bytes)
json.dump({"inner_size": len(inner_bytes), "glyphs": sorted(glyphs)}, open(OUT_PACK + ".json", "w", encoding="utf-8"))

with open(REPORT, "w", encoding="utf-8") as r:
    r.write(json.dumps(stats) + "\n\n")
    for k, b, a in log:
        r.write(f"## {k}\n- {b}\n+ {a}\n\n")
    r.write("\n==== leftover words (check) ====\n")
    for k, l, t in warn:
        r.write(f"## {k} {l}\n{t}\n\n")
print(stats, "leftover", len(warn), "inner", len(inner_bytes))
