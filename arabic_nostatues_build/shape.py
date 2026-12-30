"""Arabic shaping to presentation forms (logical order), matching the BotW Arabic patch."""
import unicodedata

FORMS = {}   # base -> {'isolated':c, 'final':c, 'initial':c, 'medial':c}
LIG = {}     # (lam, alef) -> {'isolated':c, 'final':c}
for cp in list(range(0xFB50, 0xFE00)) + list(range(0xFE70, 0xFF00)):
    ch = chr(cp)
    dec = unicodedata.decomposition(ch)
    if not dec.startswith("<"):
        continue
    tag, *codes = dec.split()
    tag = tag.strip("<>")
    if tag not in ("isolated", "final", "initial", "medial"):
        continue
    base = "".join(chr(int(c, 16)) for c in codes)
    if len(base) == 1 and 0x0600 <= ord(base) <= 0x06FF and unicodedata.category(base) == "Lo":
        FORMS.setdefault(base, {}).setdefault(tag, ch)
    elif len(base) == 2 and base[0] == "ل" and base[1] in "اأإآ":
        LIG.setdefault(base, {}).setdefault(tag, ch)
FORMS["ـ"] = {"isolated": "ـ", "final": "ـ", "initial": "ـ", "medial": "ـ"}

HARAKA = set(chr(c) for c in range(0x064B, 0x0653)) | {"ٰ"}


def joins_next(c):
    f = FORMS.get(c)
    return bool(f) and "initial" in f


def joins_prev(c):
    f = FORMS.get(c)
    return bool(f) and "final" in f


def unshape(s: str) -> str:
    out = []
    for ch in s:
        o = ord(ch)
        if 0xFE70 <= o <= 0xFE7F:  # harakat presentation forms -> drop
            continue
        if 0xFB50 <= o <= 0xFDFF or 0xFE80 <= o <= 0xFEFC:
            out.append(unicodedata.normalize("NFKC", ch))
        else:
            out.append(ch)
    return "".join(out)


def shape(s: str) -> str:
    chars = [c for c in s if c not in HARAKA]
    out = []
    i = 0
    n = len(chars)
    while i < n:
        c = chars[i]
        if c not in FORMS:
            out.append(c)
            i += 1
            continue
        prev = chars[i - 1] if i > 0 else ""
        jp = prev in FORMS and joins_next(prev) and joins_prev(c)
        # lam-alef ligature
        if c == "ل" and i + 1 < n and (c + chars[i + 1]) in LIG:
            lig = LIG[c + chars[i + 1]]
            out.append(lig["final"] if jp else lig["isolated"])
            i += 2
            continue
        nxt = chars[i + 1] if i + 1 < n else ""
        jn = nxt in FORMS and joins_next(c) and joins_prev(nxt)
        f = FORMS[c]
        if jp and jn:
            out.append(f.get("medial", f["isolated"]))
        elif jp:
            out.append(f.get("final", f["isolated"]))
        elif jn:
            out.append(f.get("initial", f["isolated"]))
        else:
            out.append(f["isolated"])
        i += 1
    return "".join(out)
