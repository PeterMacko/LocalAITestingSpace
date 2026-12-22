# Mini-spreadsheet suite: exec(open(P).read()); run_suite(url)  (browser_exec helpers: goto_url, wait_for_load, js)
import json, time

def _js(e, d=None):
    try:
        v = js(e)
        return d if v is None else v
    except Exception as ex:
        return d

def _load(url):
    goto_url(url); wait_for_load(); time.sleep(0.6)

def _do(ops):
    # ops: list of (ref, raw); runs in page; returns nothing
    return _js("(() => { try { sheet.clear(); %s; return 'ok'; } catch(e) { return 'EXC ' + e; } })()" %
               "; ".join("sheet.set(%s, %s)" % (json.dumps(r), json.dumps(v)) for r, v in ops), "nojs")

def _get(refs):
    return _js("JSON.stringify(%s.map(r => { try { return String(sheet.get(r)); } catch(e) { return 'EXC'; } }))" % json.dumps(refs), "[]")

T = [
 ("01 literals", [("A1", "3"), ("A2", "-2.5"), ("A3", "hello"), ("A4", "0.75")], {"A1": "3", "A2": "-2.5", "A3": "hello", "A4": "0.75", "A5": ""}),
 ("02 precedence + unary", [("A1", "=2+3*4"), ("A2", "=(2+3)*4"), ("A3", "=10-4-3"), ("A4", "=2*-3"), ("A5", "=8/4/2"), ("A6", "=-(2+1)*2")],
     {"A1": "14", "A2": "20", "A3": "3", "A4": "-6", "A5": "1", "A6": "-6"}),
 ("03 references, case-insensitive", [("A1", "5"), ("B1", "=a1*2"), ("c1", "=B1+A1")], {"B1": "10", "b1": "10", "C1": "15"}),
 ("04 number display", [("A1", "=1/3"), ("A2", "=0.1+0.2"), ("A3", "=7/2"), ("A4", "=2.50*2")], {"A1": "0.3333333333", "A2": "0.3", "A3": "3.5", "A4": "5"}),
 ("05 SUM range ignores text/empty, any corner order", [("A1", "1"), ("A2", "2"), ("A3", "x"), ("B2", "4"), ("C1", "=SUM(A1:A4)"), ("C2", "=sum(A4:A1)"), ("C3", "=SUM(B2:A1)")],
     {"C1": "3", "C2": "3", "C3": "7"}),
 ("06 AVG", [("A1", "2"), ("A2", "4"), ("B1", "=AVG(A1:A3)"), ("B2", "=AVG(D1:D3)"), ("B3", "=AVG(A1:A2, 6)")], {"B1": "3", "B2": "#DIV/0!", "B3": "4"}),
 ("07 MIN / MAX", [("A1", "5"), ("A2", "-1"), ("A3", "3"), ("B1", "=MIN(A1:A3)"), ("B2", "=MAX(A1:A3,10)"), ("B3", "=MAX(D1:D2)"), ("B4", "=min(A3, A1)")],
     {"B1": "-1", "B2": "10", "B3": "0", "B4": "3"}),
 ("08 nested functions in arithmetic", [("A1", "5"), ("A2", "-1"), ("A3", "3"), ("B1", "=SUM(A1:A3)*MAX(A1,2)"), ("B2", "=1+SUM(A1:A2)/2")], {"B1": "35", "B2": "3"}),
 ("09 empty cell = 0 in arithmetic", [("B1", "=A1+1"), ("B2", "=A1*5")], {"B1": "1", "B2": "0"}),
 ("10 text in arithmetic -> #VALUE!", [("A1", "abc"), ("B1", "=A1+1"), ("B2", "=SUM(A1:A2)+1")], {"B1": "#VALUE!", "B2": "1"}),
 ("11 division by zero", [("A1", "0"), ("B1", "=1/0"), ("B2", "=5/A1"), ("B3", "=5/C9")], {"B1": "#DIV/0!", "B2": "#DIV/0!", "B3": "#DIV/0!"}),
 ("12 syntax / out-of-grid -> #ERROR!", [("B1", "=1+"), ("B2", "=SUM(A1"), ("B3", "=FOO(1)"), ("B4", "=I1"), ("B5", "=A13"), ("B6", "=A0"), ("B7", "=2*(3"), ("B8", "=SUM(A1:Z9)")],
     {"B1": "#ERROR!", "B2": "#ERROR!", "B3": "#ERROR!", "B4": "#ERROR!", "B5": "#ERROR!", "B6": "#ERROR!", "B7": "#ERROR!", "B8": "#ERROR!"}),
 ("13 error propagation + first error wins", [("A1", "=1/0"), ("A2", "=1+"), ("B1", "=A1+1"), ("B2", "=SUM(A1:A1)"), ("B3", "=A1+A2"), ("B4", "=A2+A1")],
     {"B1": "#DIV/0!", "B2": "#DIV/0!", "B3": "#DIV/0!", "B4": "#ERROR!"}),
 ("14 direct cycle", [("A1", "=A1"), ("B1", "=A1+1")], {"A1": "#CYCLE!", "B1": "#CYCLE!"}),
 ("15 indirect cycle + dependents", [("A1", "=B1+1"), ("B1", "=C1"), ("C1", "=A1"), ("D1", "=A1*2"), ("E1", "5")],
     {"A1": "#CYCLE!", "B1": "#CYCLE!", "C1": "#CYCLE!", "D1": "#CYCLE!", "E1": "5"}),
 ("16 cycle through a range", [("A1", "=SUM(A2:A3)"), ("A2", "4"), ("A3", "=A1")], {"A1": "#CYCLE!", "A3": "#CYCLE!", "A2": "4"}),
]

def run_suite(url):
    _load(url)
    R = []
    def rec(name, ok, info):
        R.append((name, bool(ok), str(info)[:200])); print(("PASS " if ok else "FAIL ") + name + " :: " + str(info)[:200])
    api = _js("typeof window.sheet === 'object' && ['set','get','raw','clear'].every(k => typeof sheet[k] === 'function')", False)
    rec("00 window.sheet API present", api, api)
    for name, ops, exp in T:
        st = _do(ops)
        got = json.loads(_get(list(exp.keys())) or "[]")
        exp_l = list(exp.values())
        bad = {k: (g, e) for k, g, e in zip(exp.keys(), got + [None] * len(exp_l), exp_l) if g != e}
        rec(name, st == "ok" and not bad, "ok" if not bad else f"set={st} wrong(got,exp)={bad}")

    # 17 recompute chain + breaking a cycle recovers
    _do([("A1", "1"), ("B1", "=A1*2"), ("C1", "=B1+1")])
    _js("sheet.set('A1','10')"); g1 = json.loads(_get(["C1"]))
    _do([("A1", "=B1+1"), ("B1", "=C1"), ("C1", "=A1"), ("D1", "=A1*2")])
    _js("sheet.set('C1','7')"); g2 = json.loads(_get(["A1", "B1", "C1", "D1"]))
    rec("17 dependents recompute; removing a cycle recovers", g1 == ["21"] and g2 == ["8", "7", "7", "16"], f"chain={g1} after-break={g2}")

    # 18 raw() and API case-insensitivity
    _do([("b2", "=A1*3")]); r = _js("sheet.raw('B2') + '|' + sheet.raw('b2')", "")
    rec("18 raw() returns raw content", r == "=A1*3|=A1*3", r)

    # 19 persistence
    _do([("A1", "2"), ("B1", "=A1*3")]); _load(url)
    g = json.loads(_get(["B1"])); rw = _js("sheet.raw('B1')", ""); ls = _js("!!localStorage.getItem('sheet-v1')", False)
    rec("19 saved in localStorage 'sheet-v1', restored after reload", g == ["6"] and rw == "=A1*3" and ls, f"B1={g} raw={rw} key={ls}")

    # 20/21 grid UI. Cells may be permanent inputs OR become editable on click (both satisfy the spec).
    ED = "input:not([type=hidden]):not([type=button]), textarea, [contenteditable=''], [contenteditable=true]"
    FIND_A1 = """(() => { const ED = "%s";
        const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
        const perm = Array.from(document.querySelectorAll(ED)).filter(vis);
        if (perm.length >= 96) return {el: perm[0], perm: true};
        const byRef = document.querySelector('[data-ref="A1"], [data-cell="A1"], #A1, #cell-A1');
        if (byRef) return {el: byRef, perm: false};
        const cand = Array.from(document.querySelectorAll('td, [role=gridcell], .cell')).filter(e => vis(e) && (e.innerText || '').trim() === '2');
        return {el: cand[0] || null, perm: false}; })""" % ED
    ui = _js("""(() => { const ED = "%s";
        const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
        const perm = Array.from(document.querySelectorAll(ED)).filter(vis).length;
        const cells = Array.from(document.querySelectorAll('td, [role=gridcell], .cell')).filter(vis).length;
        const t = document.body.innerText; const hdr = ['A','B','C','D','E','F','G','H'].every(c => new RegExp('(^|\\\\s)'+c+'(\\\\s|$)').test(t)) && /(^|\\s)12(\\s|$)/.test(t);
        return JSON.stringify({perm_inputs: perm, cells, hdr}); })()""" % ED, "{}")
    u = json.loads(ui or "{}")
    rec("20 grid 8x12 cells with headers", (u.get("perm_inputs", 0) >= 96 or u.get("cells", 0) >= 96) and u.get("hdr"), u)

    _do([("A1", "=1+1")])
    res = _js("""(() => { const ED = "%s"; const f = %s(); let cell = f.el; if (!cell) return JSON.stringify({err: 'A1 not found'});
        const txtOf = e => (e.value !== undefined ? e.value : e.innerText).trim();
        const before = txtOf(cell);
        cell.focus && cell.focus(); cell.dispatchEvent(new Event('focus')); cell.dispatchEvent(new Event('focusin', {bubbles: true})); cell.dispatchEvent(new MouseEvent('mousedown', {bubbles: true})); cell.click();
        cell.dispatchEvent(new MouseEvent('dblclick', {bubbles: true}));
        let ed = (document.activeElement && document.activeElement.matches(ED)) ? document.activeElement : (cell.matches(ED) ? cell : cell.querySelector(ED));
        if (!ed) return JSON.stringify({before, err: 'no editor after click'});
        const editing = txtOf(ed);
        if (ed.value !== undefined) ed.value = '=3*3'; else ed.innerText = '=3*3';
        ed.dispatchEvent(new Event('input', {bubbles: true}));
        ed.dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter', code: 'Enter', bubbles: true}));
        if (document.contains(ed)) { ed.blur(); ['change', 'blur', 'focusout'].forEach(t => ed.dispatchEvent(new Event(t, {bubbles: t !== 'blur'}))); }
        const f2 = %s(); const shown = f2.el ? txtOf(f2.el) : '';
        return JSON.stringify({before, editing, after: String(sheet.get('A1')), shown}); })()""" % (ED, FIND_A1, FIND_A1), "{}")
    e = json.loads(res or "{}")
    rec("21 UI edit: raw while editing, value after Enter", e.get("before") == "2" and e.get("editing") == "=1+1" and e.get("after") == "9" and e.get("shown") == "9", e)

    _js("sheet.clear()")
    n = sum(1 for x in R if x[1]); print(f"RESULT {n}/{len(R)}")
    return R