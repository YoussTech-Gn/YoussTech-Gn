"""Turn a line of text into SVG path data from a TrueType font (with GPOS kerning)."""
from struct import unpack_from

class Font:
    def __init__(self, path):
        self.d = d = open(path, 'rb').read()
        self.t = {d[12+16*i:16+16*i].decode(): unpack_from('>I', d, 20+16*i)[0] for i in range(self.u(4))}
        self.upm = self.u(self.t['head']+18)
        self.long_loca = self.u(self.t['head']+50)
        self.kern = self._kern_tables()

    def u(self, o): return unpack_from('>H', self.d, o)[0]
    def s(self, o): return unpack_from('>h', self.d, o)[0]
    def l(self, o): return unpack_from('>I', self.d, o)[0]

    def glyph_id(self, ch):
        c, base = ord(ch), self.t['cmap']
        for i in range(self.u(base+2)):
            st = base + self.l(base+8+8*i)
            if self.u(st) != 4: continue
            n = self.u(st+6)//2
            for k in range(n):
                end, start = self.u(st+14+2*k), self.u(st+16+2*n+2*k)
                if start <= c <= end:
                    delta, ro_at = self.u(st+16+4*n+2*k), st+16+6*n+2*k
                    ro = self.u(ro_at)
                    g = self.u(ro_at+ro+2*(c-start)) if ro else c
                    return (g+delta) & 0xFFFF
        raise KeyError(ch)

    def advance(self, g):
        n = self.u(self.t['hhea']+34)
        return self.u(self.t['hmtx']+4*min(g, n-1))

    def contours(self, g):
        lo = self.t['loca']
        a, b = ((self.l(lo+4*g), self.l(lo+4*g+4)) if self.long_loca
                else (2*self.u(lo+2*g), 2*self.u(lo+2*g+2)))
        if a == b: return []
        o = self.t['glyf']+a
        n = self.s(o)
        return self._simple(o, n) if n >= 0 else self._composite(o+10)

    def _simple(self, o, n):
        ends = [self.u(o+10+2*i) for i in range(n)]
        p = o+10+2*n
        p += 2+self.u(p)
        flags = []
        while len(flags) <= ends[-1]:
            f = self.d[p]; p += 1; flags.append(f)
            if f & 8:
                flags += [f]*self.d[p]; p += 1
        def axis(p, short, same):
            v, out = 0, []
            for f in flags:
                if f & short:
                    v += self.d[p] if f & same else -self.d[p]; p += 1
                elif not f & same:
                    v += self.s(p); p += 2
                out.append(v)
            return out, p
        xs, p = axis(p, 2, 16)
        ys, p = axis(p, 4, 32)
        pts = [(x, y, f & 1) for x, y, f in zip(xs, ys, flags)]
        return [pts[s:e+1] for s, e in zip([0]+[e+1 for e in ends[:-1]], ends)]

    def _composite(self, p):
        out = []
        while True:
            f, g = self.u(p), self.u(p+2); p += 4
            assert f & 2, 'point-matched composites are not supported'
            if f & 1: dx, dy = self.s(p), self.s(p+2); p += 4
            else: dx, dy = unpack_from('>bb', self.d, p); p += 2
            assert not f & (8 | 64 | 128), 'scaled composites are not supported'
            out += [[(x+dx, y+dy, on) for x, y, on in c] for c in self.contours(g)]
            if not f & 32: return out

    def _kern_tables(self):
        g = self.t['GPOS']
        feats, looks = g+self.u(g+6), g+self.u(g+8)
        wanted = set()
        for i in range(self.u(feats)):
            if self.d[feats+2+6*i:feats+6+6*i] == b'kern':
                ft = feats+self.u(feats+6+6*i)
                wanted |= {self.u(ft+4+2*k) for k in range(self.u(ft+2))}
        out = []
        for i in sorted(wanted):
            lk = looks+self.u(looks+2+2*i)
            subs = []
            for k in range(self.u(lk+4)):
                st, kind = lk+self.u(lk+6+2*k), self.u(lk)
                if kind == 9: kind, st = self.u(st+2), st+self.l(st+4)
                if kind == 2: subs.append(st)
            out.append(subs)
        return out

    def _coverage(self, o, g):
        if self.u(o) == 1:
            for i in range(self.u(o+2)):
                if self.u(o+4+2*i) == g: return i
        else:
            for i in range(self.u(o+2)):
                s, e, idx = (self.u(o+4+6*i+2*k) for k in range(3))
                if s <= g <= e: return idx+g-s

    def _class(self, o, g):
        if self.u(o) == 1:
            s, n = self.u(o+2), self.u(o+4)
            return self.u(o+6+2*(g-s)) if s <= g < s+n else 0
        for i in range(self.u(o+2)):
            s, e, c = (self.u(o+4+6*i+2*k) for k in range(3))
            if s <= g <= e: return c
        return 0

    def _pair(self, st, a, b):
        fmt, cov = self.u(st), self._coverage(st+self.u(st+2), a)
        if cov is None: return None
        v1, v2 = self.u(st+4), self.u(st+6)
        size = 2*(bin(v1).count('1')+bin(v2).count('1'))
        xadv = 2*bin(v1 & 3).count('1')
        if fmt == 1:
            ps = st+self.u(st+10+2*cov)
            for i in range(self.u(ps)):
                rec = ps+2+i*(2+size)
                if self.u(rec) == b: return self.s(rec+2+xadv) if v1 & 4 else 0
            return None
        c1 = self._class(st+self.u(st+8), a)
        c2 = self._class(st+self.u(st+10), b)
        rec = st+16+(c1*self.u(st+14)+c2)*size
        return self.s(rec+xadv) if v1 & 4 else 0

    def kerning(self, a, b):
        total = 0
        for subs in self.kern:
            for st in subs:
                v = self._pair(st, a, b)
                if v is not None:
                    total += v; break
        return total

def _path(c, sx, sy):
    pts = []
    for i, (x, y, on) in enumerate(c):
        px, py, pon = c[i-1]
        if not on and not pon: pts.append(((x+px)/2, (y+py)/2, 1))
        pts.append((x, y, on))
    first = next(i for i, p in enumerate(pts) if p[2])
    pts = pts[first:]+pts[:first]+[pts[first]]
    f = lambda p: f'{sx(p[0]):.2f} {sy(p[1]):.2f}'
    d, i = 'M'+f(pts[0]), 1
    while i < len(pts):
        if pts[i][2]: d += 'L'+f(pts[i]); i += 1
        else: d += 'Q'+f(pts[i])+' '+f(pts[i+1]); i += 2
    return d+'Z'

def line(font, text, x, baseline, size, tracking=0):
    """Return (path data, x position after the text)."""
    k, out, prev = size/font.upm, [], None
    for ch in text:
        g = font.glyph_id(ch)
        if prev is not None: x += font.kerning(prev, g)*k
        for c in font.contours(g):
            out.append(_path(c, lambda u: x+u*k, lambda v: baseline-v*k))
        x += font.advance(g)*k+tracking
        prev = g
    return ''.join(out), x
