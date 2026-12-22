# Voxel pagoda suite: exec(open(P).read()); run_suite(url)  (browser_exec helpers)
import json, time, colorsys

def _js(e, d=None):
    try:
        v = js(e); return d if v is None else v
    except Exception:
        return d

def expected_voxels():
    S = set()
    for x in range(9):
        for z in range(9): S.add((x, 0, z, "#888888"))
    def ring(lo, hi, ys):
        for y in ys:
            for x in range(lo, hi + 1):
                for z in range(lo, hi + 1):
                    if x in (lo, hi) or z in (lo, hi): S.add((x, y, z, "#c0392b"))
    def slab(lo, hi, y, c):
        for x in range(lo, hi + 1):
            for z in range(lo, hi + 1): S.add((x, y, z, c))
    ring(2, 6, [1, 2]); slab(1, 7, 3, "#1e8449"); ring(3, 5, [4, 5]); slab(2, 6, 6, "#1e8449")
    for y in (7, 8, 9): S.add((4, y, 4, "#f1c40f"))
    return S

PIX = """((x,y,z) => { const c = pagoda.canvas, r = c.getBoundingClientRect(); const [px,py] = pagoda.project(x,y,z);
  const sx = c.width / r.width, sy = c.height / r.height;
  let g = c.getContext('2d'); let d;
  if (g) { d = g.getImageData(Math.round(px*sx), Math.round(py*sy), 1, 1).data; }
  else { const gl = c.getContext('webgl') || c.getContext('webgl2'); const b = new Uint8Array(4);
         gl.readPixels(Math.round(px*sx), c.height - 1 - Math.round(py*sy), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); d = b; }
  return JSON.stringify([d[0], d[1], d[2]]); })"""

def _pix(x, y, z):
    try: return json.loads(_js(f"{PIX}({x},{y},{z})", "null") or "null")
    except Exception: return None

def _hsv(rgb):
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in rgb)); return h * 360, s, v

def run_suite(url):
    goto_url(url); wait_for_load(); time.sleep(1.0)
    for m, kw in (('Page.bringToFront', {}), ('Emulation.setFocusEmulationEnabled', {'enabled': True})):
        try: cdp(m, **kw)
        except Exception: pass
    R = []
    def rec(n, ok, info): R.append((n, bool(ok), str(info)[:220])); print(("PASS " if ok else "FAIL ") + n + " :: " + str(info)[:220])

    api = _js("typeof pagoda==='object' && ['voxels','setView','getView','project'].every(k=>typeof pagoda[k]==='function') && pagoda.canvas instanceof HTMLCanvasElement", False)
    rec("01 window.pagoda API", api, api)

    v = json.loads(_js("JSON.stringify(pagoda.voxels())", "[]") or "[]")
    got = set((int(a[0]), int(a[1]), int(a[2]), str(a[3]).lower()) for a in v)
    exp = expected_voxels()
    rec("02 exact voxel set (206 voxels, coordinates + colors)", got == exp and len(v) == 206, f"count={len(v)} missing={len(exp-got)} extra={len(got-exp)} e.g. missing {sorted(exp-got)[:3]} extra {sorted(got-exp)[:3]}")

    dv = json.loads(_js("JSON.stringify(pagoda.getView())", "{}") or "{}")
    rec("03 default view yaw 45 / pitch 30 / zoom 1", abs(dv.get('yaw', -1) % 360 - 45) < 0.01 and abs(dv.get('pitch', -1) - 30) < 0.01 and abs(dv.get('zoom', -1) - 1) < 0.01, dv)

    _js("pagoda.setView(10, 120, 9)"); c1 = json.loads(_js("JSON.stringify(pagoda.getView())", "{}")); _js("pagoda.setView(10, -20, 0.01)"); c2 = json.loads(_js("JSON.stringify(pagoda.getView())", "{}"))
    rec("04 clamping (pitch 5..85, zoom 0.3..4)", abs(c1.get('pitch', 0) - 85) < 0.01 and abs(c1.get('zoom', 0) - 4) < 0.01 and abs(c2.get('pitch', 0) - 5) < 0.01 and abs(c2.get('zoom', 0) - 0.3) < 0.01, f"{c1} {c2}")

    # whole pagoda inside the canvas at the default view
    _js("pagoda.setView(45,30,1)")
    inside = _js("""(() => { const c = pagoda.canvas.getBoundingClientRect(); let ok = true;
        for (const [x,y,z] of pagoda.voxels()) for (const dx of [0,1]) for (const dy of [0,1]) for (const dz of [0,1]) { const [px,py] = pagoda.project(x+dx,y+dy,z+dz); if (px<0||py<0||px>c.width||py>c.height) ok=false; }
        return ok && c.width >= 600 && c.height >= 450; })()""", False)
    rec("05 canvas >= 600x450, whole pagoda visible at default view", inside, inside)

    _js("pagoda.setView(45,30,1)"); top = json.loads(_js("JSON.stringify([pagoda.project(4.5,10,4.5), pagoda.project(4.5,0,4.5)])", "[]"))
    rec("06 up is up on screen", top and top[0][1] < top[1][1] - 50, top)

    _js("pagoda.setView(0,30,1)"); a = json.loads(_js("JSON.stringify([pagoda.project(9,0,4.5)[0], pagoda.project(0,0,4.5)[0]])", "[]"))
    _js("pagoda.setView(180,30,1)"); b = json.loads(_js("JSON.stringify([pagoda.project(9,0,4.5)[0], pagoda.project(0,0,4.5)[0]])", "[]"))
    rec("07 yaw 180 mirrors left/right", a and b and (a[0] - a[1]) * (b[0] - b[1]) < 0, f"yaw0 {a} yaw180 {b}")

    def span(z):
        _js(f"pagoda.setView(45,30,{z})"); p = json.loads(_js("JSON.stringify([pagoda.project(0,0,0), pagoda.project(9,0,9)])", "[]"))
        return ((p[0][0] - p[1][0]) ** 2 + (p[0][1] - p[1][1]) ** 2) ** 0.5
    s1, s2 = span(1), span(2)
    rec("08 zoom 2 = twice as large", 1.7 < s2 / max(s1, 1e-6) < 2.3, f"span z1={s1:.0f} z2={s2:.0f}")

    # colors / occlusion by pixel sampling
    _js("pagoda.setView(45,60,1)"); g = _pix(4.5, 10, 4.5)
    hg = _hsv(g) if g else None
    rec("09 spire top face is gold where it projects", hg and 35 <= hg[0] <= 60 and hg[1] > 0.5 and hg[2] > 0.6, f"rgb={g}")
    _js("pagoda.setView(45,85,1)"); gr = _pix(1.5, 4, 1.5); gy = _pix(0.15, 1, 0.15); rd = _pix(4.5, 6.0001, 3.2)
    hr = _hsv(gr) if gr else None; hy = _hsv(gy) if gy else None
    rec("10 top-down: roof corner green, platform corner gray", hr and 100 <= hr[0] <= 170 and hr[1] > 0.4 and hy and hy[1] < 0.12, f"roof={gr} platform={gy}")

    # occlusion: the red wall face nearest to the camera must hide the spire base behind it at a low pitch
    _js("pagoda.setView(45,8,1)")
    behind = _pix(4.5, 1.5, 4.5)      # center of the hollow tier-1 room, hidden by the front red walls
    hb = _hsv(behind) if behind else None
    rec("11 occlusion: inside of the tier-1 ring hidden behind its red wall", hb and (hb[0] < 15 or hb[0] > 340) and hb[1] > 0.4, f"rgb={behind}")

    # shading: top face vs side face of the same color differ
    _js("pagoda.setView(45,30,1)")
    side = _js("""(() => { const v = pagoda.getView(); const yaw = v.yaw*Math.PI/180;
        return 1; })()""", 1)
    t = _pix(4.5, 10, 4.5); s_a = _pix(5.0, 8.5, 4.5); s_b = _pix(4.5, 8.5, 5.0); s_c = _pix(4.0, 8.5, 4.5); s_d = _pix(4.5, 8.5, 4.0)
    golds = [p for p in (s_a, s_b, s_c, s_d) if p and _hsv(p)[0] >= 30 and _hsv(p)[0] <= 65 and _hsv(p)[1] > 0.4]
    vals = sorted(set(round(_hsv(p)[2], 2) for p in golds))
    tv = round(_hsv(t)[2], 2) if t else None
    rec("12 shaded faces: top brighter than sides, two side shades", tv is not None and len(vals) >= 2 and all(tv > x for x in vals), f"top V={tv} side Vs={vals}")

    # view change redraws
    _js("pagoda.setView(45,30,1)"); h1 = _js("pagoda.canvas.toDataURL().length", 0); _js("pagoda.setView(135,30,1)"); h2 = _js("pagoda.canvas.toDataURL()", "")
    _js("pagoda.setView(45,30,1)"); h3 = _js("pagoda.canvas.toDataURL()", "")
    rec("13 setView redraws immediately", h2 != h3, "changed" if h2 != h3 else "same image")

    # mouse drag + wheel + reset
    _js("pagoda.setView(45,30,1)")
    drag = _js("""(() => { const c = pagoda.canvas, r = c.getBoundingClientRect(); const x0 = r.left + r.width/2, y0 = r.top + r.height/2;
        const ev = (t, x, y, tgt) => { const o = {clientX:x, clientY:y, bubbles:true, button:0, buttons: t.endsWith('up')?0:1, pointerId:1, isPrimary:true};
            tgt.dispatchEvent(t.startsWith('pointer') ? new PointerEvent(t, o) : new MouseEvent(t, o)); };
        const before = pagoda.getView();
        ev('pointerdown', x0, y0, c); ev('mousedown', x0, y0, c);
        for (let i = 1; i <= 5; i++) { ev('pointermove', x0 + i*16, y0 + i*8, c); ev('mousemove', x0 + i*16, y0 + i*8, c); ev('pointermove', x0 + i*16, y0 + i*8, window); ev('mousemove', x0 + i*16, y0 + i*8, window); }
        ev('pointerup', x0+80, y0+40, c); ev('mouseup', x0+80, y0+40, c); ev('mouseup', x0+80, y0+40, window);
        const after = pagoda.getView(); return JSON.stringify({before, after}); })()""", "{}")
    d = json.loads(drag or "{}"); bf, af = d.get('before', {}), d.get('after', {})
    rec("14 mouse drag changes yaw and pitch", af and abs(af.get('yaw', 0) - bf.get('yaw', 0)) > 1 and abs(af.get('pitch', 0) - bf.get('pitch', 0)) > 1, d)

    wz = _js("""(() => { const c = pagoda.canvas, r = c.getBoundingClientRect(); const z0 = pagoda.getView().zoom;
        c.dispatchEvent(new WheelEvent('wheel', {deltaY: -300, clientX: r.left+50, clientY: r.top+50, bubbles: true, cancelable: true}));
        return JSON.stringify([z0, pagoda.getView().zoom]); })()""", "[]")
    w = json.loads(wz or "[]")
    rec("15 wheel zooms", w and abs(w[1] - w[0]) > 0.01, w)

    rs = _js("""(() => { pagoda.setView(200, 70, 2.5); const b = Array.from(document.querySelectorAll('button')).find(b => /reset/i.test(b.innerText));
        if (!b) return 'nobutton'; b.click(); return JSON.stringify(pagoda.getView()); })()""", "")
    try: rv = json.loads(rs)
    except Exception: rv = {}
    rec("16 Reset view button", isinstance(rv, dict) and abs(rv.get('yaw', 0) % 360 - 45) < 0.01 and abs(rv.get('pitch', 0) - 30) < 0.01 and abs(rv.get('zoom', 0) - 1) < 0.01, rs)

    _js("pagoda.setView(45,30,1)")
    n = sum(1 for x in R if x[1]); print(f"RESULT {n}/{len(R)}")
    return R
