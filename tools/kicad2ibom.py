"""Generate an InteractiveHtmlBom from a KiCad 10 .kicad_pcb without pcbnew.

Parses the s-expression board file directly, builds iBOM pcbdata, and calls
InteractiveHtmlBom's own HTML generator.
"""
import math, re, sys, os, logging, datetime
from InteractiveHtmlBom.core import ibom
from InteractiveHtmlBom.core.config import Config
from InteractiveHtmlBom.core.fontparser import FontParser
from InteractiveHtmlBom.ecad.common import EcadParser, Component
from InteractiveHtmlBom.version import version as IBOM_VERSION


# ---------------- s-expression parser ----------------
def sexp(text):
    tok = re.compile(r'\s*(\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+)')
    stack, cur, pos = [], [], 0
    while True:
        m = tok.match(text, pos)
        if not m:
            break
        pos = m.end()
        t = m.group(1)
        if t == '(':
            stack.append(cur); cur = []
        elif t == ')':
            done = cur; cur = stack.pop(); cur.append(done)
        elif t.startswith('"'):
            cur.append(bytes(t[1:-1], 'utf-8').decode('unicode_escape').encode('latin-1').decode('utf-8'))
        else:
            cur.append(t)
    return cur[0]

def kids(node, name):
    return [c for c in node[1:] if isinstance(c, list) and c and c[0] == name]

def kid(node, name):
    k = kids(node, name)
    return k[0] if k else None

def num(v):
    return float(v)

def xy(node):
    return [num(node[1]), num(node[2])]


# ---------------- geometry ----------------
def rot(p, deg):
    a = math.radians(deg)
    x, y = p
    return [x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)]

def to_abs(local, fpos, frot):
    r = rot(local, frot)
    return [fpos[0] + r[0], fpos[1] + r[1]]

def arc_from_3pts(s, m, e):
    ax, ay = s; bx, by = m; cx, cy = e
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax*ax+ay*ay)*(by-cy) + (bx*bx+by*by)*(cy-ay) + (cx*cx+cy*cy)*(ay-by)) / d
    uy = ((ax*ax+ay*ay)*(cx-bx) + (bx*bx+by*by)*(ax-cx) + (cx*cx+cy*cy)*(bx-ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    a1 = math.degrees(math.atan2(ay - uy, ax - ux))
    am = math.degrees(math.atan2(by - uy, bx - ux))
    a2 = math.degrees(math.atan2(cy - uy, cx - ux))
    # choose direction so that mid lies between start and end (canvas angles, clockwise-positive in y-down)
    def between(a, b, c):
        return (b - a) % 360 <= (c - a) % 360
    if between(a1, am, a2):
        return [ux, uy], r, a1, a2
    return [ux, uy], r, a2, a1

def stroke_width(node, default=0.12):
    s = kid(node, 'stroke')
    if s is not None and kid(s, 'width') is not None:
        return num(kid(s, 'width')[1])
    w = kid(node, 'width')
    return num(w[1]) if w is not None else default

def shape_drawing(node, tf):
    """Convert gr_*/fp_* graphic to iBOM drawing(s). tf maps local->abs."""
    t = node[0][3:] if node[0].startswith(('gr_', 'fp_')) else node[0]
    w = stroke_width(node)
    filled = 1 if (kid(node, 'fill') is not None and kid(node, 'fill')[1] in ('yes', 'solid')) else 0
    if t == 'line':
        return [{"type": "segment", "start": tf(xy(kid(node, 'start'))), "end": tf(xy(kid(node, 'end'))), "width": w}]
    if t == 'rect':
        s, e = xy(kid(node, 'start')), xy(kid(node, 'end'))
        pts = [tf(p) for p in ([s[0], s[1]], [e[0], s[1]], [e[0], e[1]], [s[0], e[1]])]
        if filled:
            return [{"type": "polygon", "pos": [0, 0], "angle": 0, "polygons": [pts], "filled": 1, "width": w}]
        return [{"type": "segment", "start": pts[i], "end": pts[(i + 1) % 4], "width": w} for i in range(4)]
    if t == 'circle':
        c = tf(xy(kid(node, 'center'))); e = tf(xy(kid(node, 'end')))
        return [{"type": "circle", "start": c, "radius": math.hypot(e[0]-c[0], e[1]-c[1]), "filled": filled, "width": w}]
    if t == 'arc':
        c, r, a1, a2 = arc_from_3pts(tf(xy(kid(node, 'start'))), tf(xy(kid(node, 'mid'))), tf(xy(kid(node, 'end'))))
        return [{"type": "arc", "start": c, "radius": r, "startangle": a1, "endangle": a2, "width": w}]
    if t == 'poly':
        pts = [tf(xy(p)) for p in kids(kid(node, 'pts'), 'xy')]
        return [{"type": "polygon", "pos": [0, 0], "angle": 0, "polygons": [pts], "filled": filled or 1, "width": w}]
    return []

JUST_H = {'left': -1, 'right': 1}
JUST_V = {'top': -1, 'bottom': 1}

def text_drawing(text, node, pos, angle, font_parser):
    eff = kid(node, 'effects')
    font = kid(eff, 'font') if eff else None
    size = kid(font, 'size') if font else None
    h, w = (num(size[1]), num(size[2])) if size else (1.0, 1.0)
    th = kid(font, 'thickness') if font else None
    thickness = num(th[1]) if th else 0.15 * h
    jh, jv = 0, 0
    j = kid(eff, 'justify') if eff else None
    attr = []
    if j:
        for v in j[1:]:
            jh = JUST_H.get(v, jh); jv = JUST_V.get(v, jv)
            if v == 'mirror':
                attr.append('mirrored')
    font_parser.parse_font_for_string(text)
    return {"pos": pos, "text": text, "height": h, "width": w, "justify": [jh, jv],
            "thickness": thickness, "attr": attr, "angle": angle}


# ---------------- part numbers (fabrication/FM-1_SD_BOM.csv) ----------------
import csv
PARTS = {}
def load_parts(path):
    if os.path.isfile(path):
        for r in csv.DictReader(open(path, encoding='utf-8-sig')):
            for ref in r['Designator'].split(','):
                PARTS[ref.strip()] = {'MPN': r['Manufacturer'] + ' ' + r['MPN'], 'LCSC': r['LCSC Part #']}
    PARTS['J4'] = {'MPN': '(solder pads, no part)', 'LCSC': ''}

# ---------------- board conversion ----------------
class KicadSexpParser(EcadParser):
    def parse(self):
        board = sexp(open(self.file_name, encoding='utf-8').read())
        fp_font = FontParser()
        ident = lambda p: p

        # edges
        edges = []
        for n in board[1:]:
            if isinstance(n, list) and n[0].startswith('gr_') and kid(n, 'layer') and kid(n, 'layer')[1] == 'Edge.Cuts':
                edges += shape_drawing(n, ident)
        xs = [p for e in edges for p in (e.get('start', [0, 0])[0], e.get('end', e.get('start'))[0])]
        ys = [p for e in edges for p in (e.get('start', [0, 0])[1], e.get('end', e.get('start'))[1])]
        edges_bbox = {"minx": min(xs), "miny": min(ys), "maxx": max(xs), "maxy": max(ys)}

        silk = {"F": [], "B": []}
        fab = {"F": [], "B": []}

        def side_of(layer):
            return 'B' if layer.startswith('B.') else 'F'

        # board-level graphics & text
        for n in board[1:]:
            if not isinstance(n, list):
                continue
            lay = kid(n, 'layer')
            if lay is None:
                continue
            ln = lay[1]
            target = silk if ln.endswith('SilkS') else fab if ln.endswith('Fab') else None
            if target is None:
                continue
            if n[0] == 'gr_text':
                at = kid(n, 'at')
                target[side_of(ln)].append(text_drawing(n[1], n, [num(at[1]), num(at[2])],
                                                         num(at[3]) if len(at) > 3 else 0, fp_font))
            elif n[0].startswith('gr_'):
                target[side_of(ln)] += shape_drawing(n, ident)

        # footprints
        footprints, components = [], []
        for f in kids(board, 'footprint'):
            at = kid(f, 'at')
            fpos = [num(at[1]), num(at[2])]
            frot = num(at[3]) if len(at) > 3 else 0.0
            fside = side_of(kid(f, 'layer')[1])
            tf = lambda p, fpos=fpos, frot=frot: to_abs(p, fpos, frot)
            props = {p[1]: p for p in kids(f, 'property')}
            ref = props['Reference'][2]
            val = props['Value'][2] if 'Value' in props else ''
            fpname = f[1].split(':')[-1]
            attr_n = kid(f, 'attr')
            attr = 'Virtual' if attr_n and 'board_only' in attr_n else None

            # graphics
            crt = []
            for g in f[1:]:
                if not (isinstance(g, list) and g[0].startswith('fp_') and kid(g, 'layer')):
                    continue
                ln = kid(g, 'layer')[1]
                if ln.endswith('CrtYd'):
                    crt += shape_drawing(g, lambda p: p)
                    continue
                target = silk if ln.endswith('SilkS') else fab if ln.endswith('Fab') else None
                if target is None:
                    continue
                if g[0] == 'fp_text':
                    if kid(g, 'hide') is not None or 'hide' in g:
                        continue
                    txt = g[2].replace('${REFERENCE}', ref).replace('%R', ref).replace('${VALUE}', val).replace('%V', val)
                    ta = kid(g, 'at')
                    d = text_drawing(txt, g, tf(xy(ta)), num(ta[3]) if len(ta) > 3 else 0, fp_font)
                    if g[2] in ('${REFERENCE}', '%R'):
                        d['ref'] = 1
                    target[side_of(ln)].append(d)
                else:
                    target[side_of(ln)] += shape_drawing(g, tf)

            # pads
            pads, pad_pts = [], []
            for p in kids(f, 'pad'):
                name, ptype, pshape = p[1], p[2], p[3]
                pa = kid(p, 'at')
                local = xy(pa)
                pang = num(pa[3]) if len(pa) > 3 else 0.0
                sz = kid(p, 'size')
                size = [num(sz[1]), num(sz[2])]
                layers = kid(p, 'layers')[1:]
                if ptype in ('thru_hole', 'np_thru_hole'):
                    play = ['F', 'B']; typ = 'th'
                else:
                    play = ['B'] if any(l.startswith('B.') for l in layers) else ['F']; typ = 'smd'
                shape = {'rect': 'rect', 'circle': 'circle', 'oval': 'oval', 'roundrect': 'roundrect',
                         'trapezoid': 'rect', 'custom': 'rect'}.get(pshape, 'rect')
                d = {"layers": play, "pos": tf(local), "size": size, "angle": pang, "shape": shape, "type": typ}
                if shape == 'roundrect':
                    rr = kid(p, 'roundrect_rratio')
                    d['radius'] = (num(rr[1]) if rr else 0.25) * min(size)
                if typ == 'th':
                    dr = kid(p, 'drill')
                    if dr and dr[1] == 'oval':
                        d['drillshape'] = 'oblong'; d['drillsize'] = [num(dr[2]), num(dr[3] if len(dr) > 3 and not isinstance(dr[3], list) else dr[2])]
                    else:
                        dv = num(dr[1]) if dr else size[0]
                        d['drillshape'] = 'circle'; d['drillsize'] = [dv, dv]
                net = kid(p, 'net')
                if net is not None:
                    d['net'] = net[-1]
                if name in ('1', 'A1'):
                    d['pin1'] = 1
                if ptype != 'np_thru_hole':
                    pads.append(d)
                hw, hh = size[0] / 2, size[1] / 2
                rl = rot([hw, hh], pang - frot)
                rl2 = rot([hw, -hh], pang - frot)
                ex, ey = max(abs(rl[0]), abs(rl2[0])), max(abs(rl[1]), abs(rl2[1]))
                pad_pts += [[local[0] - ex, local[1] - ey], [local[0] + ex, local[1] + ey]]

            pts = []
            for c in crt:
                for k in ('start', 'end'):
                    if k in c:
                        pts.append(c[k])
            if not pts:
                pts = pad_pts
            mnx, mny = min(p[0] for p in pts), min(p[1] for p in pts)
            mxx, mxy = max(p[0] for p in pts), max(p[1] for p in pts)
            bbox = {"pos": fpos, "relpos": [mnx, mny], "size": [mxx - mnx, mxy - mny], "angle": frot}
            footprints.append({"ref": ref, "center": fpos, "bbox": bbox, "pads": pads,
                               "drawings": [], "layer": fside})

            extra = dict(PARTS.get(ref, {}))
            components.append(Component(ref, val, fpname, fside, attr, extra))

        # tracks & vias
        tracks = {"F": [], "B": []}
        for s in kids(board, 'segment'):
            ln = kid(s, 'layer')[1]
            if ln not in ('F.Cu', 'B.Cu'):
                continue
            tracks[side_of(ln)].append({"start": xy(kid(s, 'start')), "end": xy(kid(s, 'end')),
                                        "width": num(kid(s, 'width')[1]), "net": kid(s, 'net')[-1]})
        for v in kids(board, 'via'):
            p = xy(kid(v, 'at'))
            t = {"start": p, "end": p, "width": num(kid(v, 'size')[1]),
                 "drillsize": num(kid(v, 'drill')[1]), "net": kid(v, 'net')[-1]}
            tracks['F'].append(dict(t)); tracks['B'].append(dict(t))

        # zones
        zones = {"F": [], "B": []}
        for z in kids(board, 'zone'):
            net = kid(z, 'net_name') or kid(z, 'net')
            netname = net[-1] if net else ''
            for fp_ in kids(z, 'filled_polygon'):
                ln = kid(fp_, 'layer')[1]
                if ln not in ('F.Cu', 'B.Cu'):
                    continue
                pts = [xy(q) for q in kids(kid(fp_, 'pts'), 'xy')]
                zones[side_of(ln)].append({"polygons": [pts], "net": netname, "width": 0})

        nets = sorted({t['net'] for s in tracks.values() for t in s} |
                      {p['net'] for f in footprints for p in f['pads'] if 'net' in p})

        tb = kid(board, 'title_block')
        meta = {"title": "FM-1 MicroSD Reader Module", "revision": "1.0", "company": "W. Chen",
                "date": datetime.date.today().isoformat()}
        if tb:
            for k, mk in (('title', 'title'), ('rev', 'revision'), ('company', 'company'), ('date', 'date')):
                v = kid(tb, k)
                if v and v[1]:
                    meta[mk] = v[1]

        pcbdata = {
            "edges_bbox": edges_bbox, "edges": edges,
            "drawings": {"silkscreen": silk, "fabrication": fab},
            "footprints": footprints, "metadata": meta,
            "tracks": tracks, "zones": zones, "nets": nets,
            "font_data": fp_font.get_parsed_font(),
        }
        return pcbdata, components


if __name__ == '__main__':
    pcb, outdir, name = sys.argv[1], sys.argv[2], sys.argv[3]
    logging.basicConfig(level=logging.INFO)
    log = logging.getLogger('ibom')
    cfg = Config(IBOM_VERSION, os.path.dirname(os.path.abspath(pcb)))
    cfg.open_browser = False
    cfg.bom_dest_dir = os.path.abspath(outdir)
    cfg.bom_name_format = name
    cfg.include_tracks = True
    cfg.include_nets = True
    cfg.highlight_pin1 = 'selected'
    cfg.show_fabrication = False
    cfg.layer_view = 'F'
    cfg.extra_fields = ['LCSC', 'MPN']
    cfg.show_fields = ['Value', 'Footprint', 'MPN', 'LCSC']
    cfg.group_fields = ['Value', 'Footprint']
    cfg.board_rotation = 0
    load_parts(sys.argv[4] if len(sys.argv) > 4 else '')
    p = KicadSexpParser(pcb, cfg, log)
    ibom.main(p, cfg, log)
