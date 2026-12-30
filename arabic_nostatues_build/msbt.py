"""Minimal MSBT (big-endian, UTF-16) reader/writer: rewrites TXT2 only."""
import struct

class Msbt:
    def __init__(self, data: bytes):
        self.data = bytes(data)
        assert data[:8] == b"MsgStdBn", "not msbt"
        assert data[8:10] == b"\xfe\xff", "expect big endian"
        self.enc = data[0x0C]
        assert self.enc == 1, "expect utf16"
        nsec = struct.unpack(">H", data[0x0E:0x10])[0]
        self.header = data[:0x20]
        self.sections = []  # (magic, body bytes)
        off = 0x20
        for _ in range(nsec):
            magic = data[off:off + 4]
            size = struct.unpack(">I", data[off + 4:off + 8])[0]
            body = data[off + 0x10:off + 0x10 + size]
            self.sections.append([magic, body])
            off += 0x10 + size
            off = (off + 15) & ~15
        self.labels = self._labels()
        self.texts = self._texts()

    def sec(self, m):
        for s in self.sections:
            if s[0] == m:
                return s
        return None

    def _labels(self):
        s = self.sec(b"LBL1")
        out = {}
        if not s:
            return out
        b = s[1]
        n = struct.unpack(">I", b[:4])[0]
        for i in range(n):
            cnt, off = struct.unpack(">II", b[4 + i * 8:12 + i * 8])
            p = off
            for _ in range(cnt):
                ln = b[p]
                name = b[p + 1:p + 1 + ln].decode("ascii")
                idx = struct.unpack(">I", b[p + 1 + ln:p + 5 + ln])[0]
                out[idx] = name
                p += 5 + ln
        return out

    def _texts(self):
        b = self.sec(b"TXT2")[1]
        n = struct.unpack(">I", b[:4])[0]
        offs = [struct.unpack(">I", b[4 + i * 4:8 + i * 4])[0] for i in range(n)]
        offs.append(len(b))
        return [b[offs[i]:offs[i + 1]] for i in range(n)]  # raw utf16-be incl. terminator

    def build(self):
        n = len(self.texts)
        head = struct.pack(">I", n)
        pos = 4 + 4 * n
        offs = b""
        for t in self.texts:
            offs += struct.pack(">I", pos)
            pos += len(t)
        self.sec(b"TXT2")[1] = head + offs + b"".join(self.texts)
        out = bytearray(self.header)
        for magic, body in self.sections:
            out += magic + struct.pack(">I", len(body)) + b"\x00" * 8 + body
            while len(out) % 16:
                out += b"\xab"
        struct.pack_into(">I", out, 0x12, len(out))
        return bytes(out)


def plain(raw: bytes) -> str:
    """Readable text: control tags (0x0E ...) shown as {tag}."""
    out = []
    i = 0
    while i + 1 < len(raw):
        c = struct.unpack(">H", raw[i:i + 2])[0]
        if c == 0x0E:
            grp, typ, sz = struct.unpack(">HHH", raw[i + 2:i + 8])
            out.append("{%d.%d}" % (grp, typ))
            i += 8 + sz
            continue
        if c == 0x0F:
            out.append("{/}")
            i += 6
            continue
        if c == 0:
            break
        out.append(chr(c))
        i += 2
    return "".join(out)


def replace_text(raw: bytes, old: str, new: str) -> bytes:
    """Replace plain-text runs only, never inside tag payloads."""
    segs = []  # list of (is_text, bytes)
    i = 0
    cur = bytearray()
    while i + 1 < len(raw):
        c = struct.unpack(">H", raw[i:i + 2])[0]
        if c in (0x0E, 0x0F):
            if cur:
                segs.append((True, bytes(cur)))
                cur = bytearray()
            if c == 0x0E:
                sz = struct.unpack(">H", raw[i + 6:i + 8])[0]
                segs.append((False, raw[i:i + 8 + sz]))
                i += 8 + sz
            else:
                segs.append((False, raw[i:i + 6]))
                i += 6
            continue
        cur += raw[i:i + 2]
        i += 2
    if cur:
        segs.append((True, bytes(cur)))
    ob, nb = old.encode("utf-16-be"), new.encode("utf-16-be")
    res = b""
    for is_text, b in segs:
        if is_text:
            # align-safe replace
            s = b.decode("utf-16-be").replace(old, new)
            b = s.encode("utf-16-be")
        res += b
    return res
