"""Measured drawings (inline SVG). Each one shows a buyer which dimensions to send."""
from math import cos, pi


def _svg(title, body, w=420, h=300):
    return (f'<svg class="drawing" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">'
            '<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M0 0L8 4L0 8Z" class="ah"/></marker></defs>{body}</svg>')


def _t(x, y, s, a="middle"):
    return f'<text x="{x}" y="{y}" text-anchor="{a}">{s}</text>'


def _h(x1, x2, y, label, ext=None, below=False):
    """Horizontal dimension line; ext is the y the extension lines start from."""
    e = "".join(f'<path class="ext" d="M{x} {ext}V{y}"/>' for x in (x1, x2)) if ext is not None else ""
    return e + f'<path class="dim" d="M{x1} {y}H{x2}"/>' + _t((x1 + x2) / 2, y + (19 if below else -7), label)


def _v(x, y1, y2, label, ext=None, side=1):
    e = "".join(f'<path class="ext" d="M{ext} {y}H{x}"/>' for y in (y1, y2)) if ext is not None else ""
    return e + f'<path class="dim" d="M{x} {y1}V{y2}"/>' + _t(x + 9 * side, (y1 + y2) / 2 + 5, label, "start" if side > 0 else "end")


def tube():
    b = ('<path class="body" fill-rule="evenodd" d="M30 130a75 75 0 1 0 150 0a75 75 0 1 0 -150 0ZM60 130a45 45 0 1 0 90 0a45 45 0 1 0 -90 0Z"/>'
         + _h(60, 150, 134, "bore") + _h(30, 180, 240, "outside", 130, True)
         + '<path class="body" d="M230 55H345V85H230ZM230 175H345V205H230Z"/><path class="line" d="M230 85V175M345 85V175"/>'
         + _v(362, 55, 85, "wall", 345) + _h(230, 345, 240, "length", 205, True))
    return _svg("Silicone tube, end view and section, showing bore, outside diameter, wall and length", b)


def tc_gasket():
    b = ('<path class="body" fill-rule="evenodd" d="M25 130a95 95 0 1 0 190 0a95 95 0 1 0 -190 0ZM65 130a55 55 0 1 0 110 0a55 55 0 1 0 -110 0Z"/>'
         '<circle class="line" cx="120" cy="130" r="80"/><circle class="line" cx="120" cy="130" r="70"/>'
         + _h(65, 175, 134, "bore") + _h(25, 215, 260, "outside", 130, True)
         + '<path class="body" d="M290 35H304V44A9 9 0 0 1 304 62V75H290V62A9 9 0 0 1 290 44Z"/>'
         '<path class="body" d="M290 185H304V198A9 9 0 0 1 304 216V225H290V216A9 9 0 0 1 290 198Z"/>'
         '<path class="line" d="M290 75V185M304 75V185"/><path class="ext" d="M313 53H340"/>' + _t(345, 58, "bead", "start")
         + '<path class="ext" d="M290 225V262M304 225V262"/><path class="dim" d="M262 254H290M332 254H304"/>' + _t(340, 259, "thickness", "start"))
    return _svg("TC gasket, face view and section, showing outside diameter, bore, bead and thickness", b)


def bellows():
    n, x0, x1, lo, hi, cy = 6, 95, 325, 42, 72, 135
    pts = [(x0 + (x1 - x0) * i / 120, lo + (hi - lo) * (1 - cos(2 * pi * n * i / 120)) / 2) for i in range(121)]
    top = " ".join(f"L{x:.1f} {cy - r:.1f}" for x, r in pts)
    bottom = " ".join(f"L{x:.1f} {cy + r:.1f}" for x, r in reversed(pts))
    folds = "".join(f'<path class="line" d="M{x0 + (x1 - x0) * (i + .5) / n:.1f} {cy - hi}V{cy + hi}"/>' for i in range(n))

    def upright(x, y1, y2, ext, label, lx):
        return (f'<path class="ext" d="M{ext} {y1}H{x}M{ext} {y2}H{x}"/><path class="dim" d="M{x} {y1}V{y2}"/>'
                f'<text transform="translate({lx} {cy}) rotate(-90)" text-anchor="middle">{label}</text>')
    b = (f'<path class="body" d="M60 {cy - lo} {top} L360 {cy - lo} V{cy + lo} {bottom} L60 {cy + lo}Z"/>{folds}'
         + _h(60, 360, 248, "free length", cy + lo, True) + upright(40, cy - lo, cy + lo, 60, "inside", 32)
         + upright(388, cy - hi, cy + hi, 306, "outside", 406) + _t(210, 40, "6 convolutions"))
    return _svg("Bellow, side view, showing free length, inside and outside diameter and number of convolutions", b)


def cap():
    b = ('<path class="body" d="M120 70Q120 60 130 60H270Q280 60 280 70V210H250V95H150V210H120Z"/>'
         + _h(150, 250, 190, "bore") + _h(120, 280, 246, "outside", 210, True)
         + _v(300, 95, 210, "depth", 250) + _h(120, 150, 36, "", 60) + _t(165, 41, "wall", "start"))
    return _svg("Cap in section, showing bore, outside diameter, depth and wall", b)


def profiles():
    s = [("round", '<circle class="body" cx="70" cy="60" r="32"/>'),
         ("square", '<path class="body" d="M179 29H241V91H179Z"/>'),
         ("D section", '<path class="body" fill-rule="evenodd" d="M318 90V60A32 32 0 0 1 382 60V90ZM328 82V60A22 22 0 0 1 372 60V82Z"/>'),
         ("P section", '<path class="body" fill-rule="evenodd" d="M35 200a26 26 0 1 1 26 26H113V214H81A26 26 0 0 0 61 174ZM47 200a14 14 0 1 0 28 0a14 14 0 1 0 -28 0Z"/>'),
         ("U channel", '<path class="body" d="M180 168H196V214H224V168H240V230H180Z"/>'),
         ("hollow", '<path class="body" fill-rule="evenodd" d="M318 200a32 32 0 1 0 64 0a32 32 0 1 0 -64 0ZM334 200a16 16 0 1 0 32 0a16 16 0 1 0 -32 0Z"/>')]
    pos = [(70, 122), (210, 122), (350, 122), (70, 262), (210, 262), (350, 262)]
    return _svg("Six cord and profile sections: round, square, D, P, U channel and hollow", "".join(p + _t(x, y, n) for (n, p), (x, y) in zip(s, pos)))


def sheet():
    b = ('<path class="body" d="M60 120L190 50L370 110L240 190Z"/><path class="body" d="M60 120V138L240 208V190ZM240 190V208L370 128V110Z"/>'
         '<path class="dim" d="M56 156L236 226"/>' + _t(130, 212, "length") + '<path class="dim" d="M248 226L376 147"/>' + _t(328, 204, "width", "start")
         + '<path class="ext" d="M370 110H396M370 128H396"/><path class="dim" d="M390 84V110M390 154V128"/>' + _t(396, 76, "thickness", "end"))
    return _svg("Silicone sheet, showing length, width and thickness", b)


def ring():
    b = ('<path class="body" fill-rule="evenodd" d="M30 135a95 95 0 1 0 190 0a95 95 0 1 0 -190 0ZM55 135a70 70 0 1 0 140 0a70 70 0 1 0 -140 0Z"/>'
         + _h(55, 195, 139, "inside diameter") + '<circle class="body" cx="325" cy="90" r="38"/>' + _h(287, 363, 158, "section", 90, True)
         + _t(325, 218, "round, square") + _t(325, 238, "or lipped"))
    return _svg("Seal ring, face view and section, showing inside diameter and section size", b)
