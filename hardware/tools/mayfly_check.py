"""Mayfly layout check: rules that KiCad's own checker cannot test.

In KiCad:   copy this file to Documents/KiCad/9.0/scripting/plugins, restart the board editor,
            then use Tools > External Plugins > Mayfly check. It reads the board as it is on screen.
By command: "C:/Program Files/KiCad/9.0/bin/python.exe" mayfly_check.py board.kicad_pcb

What to check on each board is in <board>.checks.json, next to the board.
It changes nothing on the board."""
import pcbnew, json, math, os, re, sys

MM = 1e6
def mm(v): return v / MM
def val(v):
    m = re.match(r'([\d.]+)\s*([pnu])F?', v or '')
    return float(m[1]) * {'p': 1e-12, 'n': 1e-9, 'u': 1e-6}[m[2]] if m else None
def pos(p): q = p.GetPosition(); return mm(q.x), mm(q.y)
def short(n): return n.split('/')[-1]
def match(name, pats):
    n = short(name)
    return any(re.fullmatch(p.replace('+', r'\+').replace('*', '.*').replace('?', '.'), n) for p in pats)

class Board:
    def __init__(s, b):
        s.b = b; s.F = {f.GetReference(): f for f in b.GetFootprints()}; s.out = []
        s.tracks = [t for t in b.GetTracks()]
        s.vias = [t for t in s.tracks if t.GetClass() == 'PCB_VIA']; s.segs = [t for t in s.tracks if t.GetClass() != 'PCB_VIA']
    def say(s, level, group, text): s.out.append((level, group, text))
    def body(s, r):
        """outline of the pads, close to the part body: x0, y0, x1, y1"""
        xs, ys = [], []
        for p in s.F[r].Pads():
            k = p.GetBoundingBox(); xs += [mm(k.GetLeft()), mm(k.GetRight())]; ys += [mm(k.GetTop()), mm(k.GetBottom())]
        return min(xs), min(ys), max(xs), max(ys)
    def gap(s, a, b):
        a, b = s.body(a), s.body(b)
        return math.hypot(max(a[0]-b[2], b[0]-a[2], 0), max(a[1]-b[3], b[1]-a[3], 0))
    def side(s, r): return s.F[r].IsFlipped()

    def capacitors(s, c):
        """every supply pin has a small capacitor close by; small ones sit closer than large ones"""
        lim = c.get('max_mm', 2.0); skip = set(c.get('skip', [])); caps = []
        for r, f in s.F.items():
            if not re.fullmatch(r'C\d+', r): continue
            nets = {p.GetNetname() for p in f.Pads()}; v = val(f.GetValue())
            if 'GND' in nets and len(nets) == 2 and v:
                caps += [(r, v, p) for p in f.Pads() if p.GetNetname() != 'GND']
        n = 0
        for r, f in s.F.items():
            if not re.fullmatch(r'U\d+', r): continue
            for p in f.Pads():
                key = f'{r}.{p.GetNumber()}'; net = p.GetNetname()
                if key in skip or r in skip or not match(net, c['supply_nets']): continue
                # through the board counts as 1.6 mm
                L = sorted((math.hypot(math.dist(pos(p), pos(q)), 1.6 if s.side(cr) != s.side(r) else 0), v, cr) for cr, v, q in caps if q.GetNetname() == net)
                small = [x for x in L if x[1] <= 2.3e-7]; big = [x for x in L if 2.3e-7 < x[1]]; n += 1
                if not L: s.say('FAIL', 'Capacitors', f'{key} {short(net)}: no capacitor'); continue
                if not small: s.say('LOOK', 'Capacitors', f'{key} {short(net)}: no 100 nF, nearest is {L[0][2]} at {L[0][0]:.1f} mm'); continue
                if small[0][0] > lim: s.say('FAIL', 'Capacitors', f'{key} {short(net)}: {small[0][2]} is {small[0][0]:.1f} mm away, limit {lim}')
                if big and big[0][0] + .2 < small[0][0]: s.say('LOOK', 'Capacitors', f'{key} {short(net)}: {big[0][2]} (larger) sits closer than {small[0][2]}')
        s.say('INFO', 'Capacitors', f'{n} supply pins checked')
        if s.segs:                       # only useful once routing has started
            gv = [pos(v) for v in s.vias if v.GetNetname() == 'GND']
            for r, v, p in caps:
                g = [q for q in s.F[r].Pads() if q.GetNetname() == 'GND'][0]
                if v <= 2.3e-7 and gv and min(math.dist(pos(g), x) for x in gv) > 1.0: s.say('LOOK', 'Capacitors', f'{r}: no ground via within 1 mm of its ground pad')

    def sensors(s, L):
        for c in L:
            r = c['ref']; a = s.body(r); side = s.side(r); lay = s.F[r].GetLayer(); cu = pcbnew.B_Cu if side else pcbnew.F_Cu; nm = f"{r} {c.get('name', '')}".strip()
            for q, f in s.F.items():
                if q == r or not len(f.Pads()): continue
                d = s.gap(r, q); same = s.side(q) == side
                if re.match(r'H\d', q) and d < c.get('hole_mm', 2): s.say('FAIL', 'Sensors', f'{nm}: screw hole {q} is {d:.1f} mm away, limit {c.get("hole_mm", 2)}')
                if re.match(r'(J|SW)\d', q) and d < c.get('plug_mm', 10): s.say('FAIL', 'Sensors', f'{nm}: plug {q} is {d:.1f} mm away, limit {c.get("plug_mm", 10)}')
                if q.startswith('TP') and d < c.get('testpoint_mm', 3): s.say('LOOK', 'Sensors', f'{nm}: test point {q} is {d:.1f} mm away. Pressing a probe there bends the board')
                if re.match(r'[URCLDQ]|FB', q) and same and d < c.get('part_mm', 1): s.say('LOOK', 'Sensors', f'{nm}: {q} is {d:.1f} mm away, target {c.get("part_mm", 1)}')
            for q, lim in c.get('hot', {}).items():
                if q in s.F and s.gap(r, q) < lim: s.say('FAIL', 'Sensors', f'{nm}: warm part {q} is {s.gap(r, q):.1f} mm away{"" if s.side(q) == side else " (other side of the board)"}, limit {lim}')
            # free area between the pads
            i = .35; x0, y0, x1, y1 = a[0]+i, a[1]+i, a[2]-i, a[3]-i
            inside = lambda p: x0 < p[0] < x1 and y0 < p[1] < y1
            for v in s.vias:
                if inside(pos(v)): s.say('FAIL', 'Sensors', f'{nm}: via under the sensor ({short(v.GetNetname())})')
            for t in s.segs:
                if t.GetLayer() == cu:
                    p, q = (mm(t.GetStart().x), mm(t.GetStart().y)), (mm(t.GetEnd().x), mm(t.GetEnd().y)); k = max(2, int(math.dist(p, q) / .1))
                    if any(inside((p[0]+(q[0]-p[0])*j/k, p[1]+(q[1]-p[1])*j/k)) for j in range(k+1)): s.say('FAIL', 'Sensors', f'{nm}: track {short(t.GetNetname())} under the sensor, same side')
            if 'centre_mm' in c:
                e = s.b.GetBoardEdgesBoundingBox().GetCenter(); d = math.dist(((a[0]+a[2])/2, (a[1]+a[3])/2), (mm(e.x), mm(e.y)))
                s.say('FAIL' if d > c['centre_mm'] else 'INFO', 'Sensors', f'{nm}: {d:.1f} mm from the board centre, limit {c["centre_mm"]}')

    def distances(s, L):
        for c in L:
            (a, pa), (b, pb) = c['from'].split('.'), c['to'].split('.')
            try: p = [x for x in s.F[a].Pads() if x.GetNumber() == pa][0]; q = [x for x in s.F[b].Pads() if x.GetNumber() == pb][0]
            except (KeyError, IndexError): s.say('FAIL', 'Datasheet distances', f"{c['from']} or {c['to']} not found"); continue
            d = math.hypot(math.dist(pos(p), pos(q)), 1.6 if s.side(a) != s.side(b) else 0)
            if d > c['max_mm']: s.say('FAIL', 'Datasheet distances', f"{c['why']}: {c['from']} to {c['to']} is {d:.1f} mm, limit {c['max_mm']}")
        s.say('INFO', 'Datasheet distances', f'{len(L)} distances checked')

    def nets(s, L):
        names = sorted({t.GetNetname() for t in s.tracks})
        for c in L:
            for n in names:
                if not match(n, c['nets']): continue
                T = [t for t in s.segs if t.GetNetname() == n]; V = [v for v in s.vias if v.GetNetname() == n]
                ln = sum(mm(t.GetLength()) for t in T); w = min([mm(t.GetWidth()) for t in T] or [99])
                if ln > c.get('max_length_mm', 1e9): s.say('FAIL', 'Tracks', f"{c['why']}: {short(n)} is {ln:.1f} mm long, limit {c['max_length_mm']}")
                if w < c.get('min_width_mm', 0) - 1e-4: s.say('FAIL', 'Tracks', f"{c['why']}: {short(n)} is only {w:.2f} mm wide, needs {c['min_width_mm']}")
                if len(V) > c.get('max_vias', 1e9): s.say('LOOK', 'Tracks', f"{c['why']}: {short(n)} has {len(V)} vias, target {c['max_vias']}")
                if c.get('ground_via_mm') and V:
                    gv = [pos(v) for v in s.vias if v.GetNetname() == 'GND']
                    bad = sum(1 for v in V if not gv or min(math.dist(pos(v), g) for g in gv) > c['ground_via_mm'])
                    if bad: s.say('LOOK', 'Tracks', f"{c['why']}: {short(n)} changes layer {bad} times without a ground via within {c['ground_via_mm']} mm")

    def pairs(s, L):
        for c in L:
            g = lambda n: sum(mm(t.GetLength()) for t in s.segs if short(t.GetNetname()) == n)
            a, b = g(c['a']), g(c['b'])
            if a and b and abs(a - b) > c['max_diff_mm']: s.say('LOOK', 'Tracks', f"{c['why']}: {c['a']} and {c['b']} differ by {abs(a-b):.1f} mm, limit {c['max_diff_mm']}")

def run(board, cfg):
    s = Board(board)
    if 'capacitors' in cfg: s.capacitors(cfg['capacitors'])
    for k in ('sensors', 'distances', 'nets', 'pairs'):
        if cfg.get(k): getattr(s, k)(cfg[k])
    board.BuildConnectivity(); left = board.GetConnectivity().GetUnconnectedCount(False)
    bad = sum(x[0] == 'FAIL' for x in s.out); look = sum(x[0] == 'LOOK' for x in s.out)
    T = [f'{bad} to fix, {look} to look at, {left} connections still to route', '']
    for g in dict.fromkeys(x[1] for x in s.out):
        T.append(g)
        for lv in ('FAIL', 'LOOK', 'INFO'): T += [f'  {lv}  {x[2]}' for x in s.out if x[1] == g and x[0] == lv]
        T.append('')
    return bad, '\n'.join(T)
def config(path):
    p = os.path.splitext(path)[0] + '.checks.json'
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None

class Plugin(pcbnew.ActionPlugin):
    def defaults(s): s.name = 'Mayfly check'; s.category = 'Check'; s.description = 'Capacitor, sensor and datasheet distances'; s.show_toolbar_button = True
    def Run(s):
        import wx
        b = pcbnew.GetBoard(); c = config(b.GetFileName())
        text = run(b, c)[1] if c else 'No .checks.json file next to this board.'
        d = wx.Dialog(None, title='Mayfly check', size=(820, 620), style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER); z = wx.BoxSizer(wx.VERTICAL)
        t = wx.TextCtrl(d, value=text, style=wx.TE_MULTILINE | wx.TE_READONLY); z.Add(t, 1, wx.EXPAND | wx.ALL, 8); z.Add(d.CreateButtonSizer(wx.OK), 0, wx.EXPAND | wx.ALL, 8); d.SetSizer(z); d.ShowModal(); d.Destroy()

if __name__ == '__main__':
    c = config(sys.argv[1])
    if not c: sys.exit('No .checks.json file next to this board.')
    bad, text = run(pcbnew.LoadBoard(sys.argv[1]), c); print(text); sys.stdout.flush(); os._exit(1 if bad else 0)
else:
    Plugin().register()
