# Treasure-path game: independent black-box browser test suite (17 rules of PROMPT.md).
# Usage inside browser_exec:  exec(open(P).read()); run_suite(url)
# Finds elements by visible text / emoji / layout, so it works on any implementation of the spec.
import json, time

HELPER = r"""
window.__tp = (() => {
  const vis = e => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const txt = e => (e.innerText || e.textContent || '').trim();
  function board() {
    // element with >=16 visible children, 16 of which are equal-size cells laid out 4 columns x 4 rows
    for (const el of document.querySelectorAll('body *')) {
      const ch = Array.from(el.children).filter(vis);
      if (ch.length < 16) continue;
      const groups = {};
      ch.forEach(c => { const r = c.getBoundingClientRect(); const k = Math.round(r.width) + 'x' + Math.round(r.height); (groups[k] = groups[k] || []).push(c); });
      for (const k in groups) {
        let g = groups[k];
        if (g.length > 16) g = g.filter(c => !['absolute', 'fixed'].includes(getComputedStyle(c).position));  // overlay pieces the size of a cell
        if (g.length !== 16) continue;
        const rs = g.map(c => c.getBoundingClientRect());
        if (new Set(rs.map(r => Math.round(r.top))).size === 4 && new Set(rs.map(r => Math.round(r.left))).size === 4) { el.__cells = g; return el; }
      }
    }
    return null;
  }
  function cells() {
    const b = board(); if (!b) return null;
    const ch = b.__cells;
    const rs = ch.map(c => c.getBoundingClientRect());
    const tops = [...new Set(rs.map(r => Math.round(r.top)))].sort((a, b) => a - b);
    const lefts = [...new Set(rs.map(r => Math.round(r.left)))].sort((a, b) => a - b);
    return ch.map((c, i) => ({ el: c, r: tops.indexOf(Math.round(rs[i].top)), c: lefts.indexOf(Math.round(rs[i].left)), t: txt(c), w: rs[i].width, h: rs[i].height, rect: rs[i] }));
  }
  // locate an emoji by where it is drawn: innermost visible element on the board whose text has it, mapped to the cell under its centre
  function find(emo) {
    const b = board(); if (!b) return null; const cs = cells();
    const els = Array.from(b.querySelectorAll('*')).concat([b]).filter(e => vis(e) && txt(e).includes(emo));
    els.sort((x, y) => txt(x).length - txt(y).length);
    const e = els[0]; if (!e) return null;
    const r = e.getBoundingClientRect(); const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    const k = cs.find(k => cx >= k.rect.left - 1 && cx <= k.rect.right + 1 && cy >= k.rect.top - 1 && cy <= k.rect.bottom + 1);
    return k ? [k.r, k.c] : null;
  }
  function btn(re) {
    return Array.from(document.querySelectorAll('button, [role=button]')).filter(vis).find(b => re.test(txt(b)) || re.test(b.getAttribute('aria-label') || '') || re.test(b.title || ''));
  }
  const B = {
    up: /^\W*(up|↑|⬆️?)\W*$|^\W*↑?\s*up\b/i, down: /^\W*(down|↓|⬇️?)\W*$|^\W*↓?\s*down\b/i,
    left: /^\W*(left|←|⬅️?)\W*$|^\W*←?\s*left\b/i, right: /^\W*(right|→|➡️?)\W*$|^\W*→?\s*right\b/i,
    undo: /undo/i, clear: /clear/i, run: /^\W*(▶️?\s*)?run\b/i, newg: /new\s*game/i,
  };
  function pathBlock() {
    // smallest element containing the "Your path" title, then its container
    const all = Array.from(document.querySelectorAll('body *')).filter(e => vis(e) && /your path/i.test(txt(e)));
    all.sort((a, b) => txt(a).length - txt(b).length);
    let t = all[0]; if (!t) return null;
    // climb until the block contains more than the title
    let blk = t; while (blk && txt(blk).replace(/your path/i, '').trim() === '' && blk.parentElement) blk = blk.parentElement;
    return blk;
  }
  function pathText() { const b = pathBlock(); return b ? txt(b).replace(/your path:?/i, '').replace(/moves:\s*\d+/i, '').trim() : null; }
  function arrows() { const t = pathText() || ''; return (t.match(/[←↑→↓]/g) || []).join(' '); }
  function arrowEls() {
    const b = pathBlock(); if (!b) return [];
    return Array.from(b.querySelectorAll('*')).filter(e => e.children.length === 0 && /^[←↑→↓]$/.test(txt(e)));
  }
  function sig(e) { const s = getComputedStyle(e); return [e.className, s.backgroundColor, s.color, s.outlineStyle, s.borderColor, s.transform, s.fontWeight, s.boxShadow, s.opacity].join('|'); }
  let baseSig = null;
  function markBase() { const els = arrowEls(); baseSig = els.length ? sig(els[els.length - 1]) : null; }
  // highlighted arrow = the furthest arrow whose look differs from the planning look (done arrows may differ too)
  function highlighted() {
    const els = arrowEls(); if (!els.length || baseSig === null) return -1;
    let h = -1; els.forEach((e, i) => { if (sig(e) !== baseSig) h = i; }); return h;
  }
  // in-page sampler: records player cell + highlight every 20 ms, so timing is not distorted by the test driver
  function sample(ms) {
    window.__samples = []; const t0 = performance.now();
    const id = setInterval(() => { const t = performance.now() - t0; window.__samples.push({ t: Math.round(t), p: find('🧍'), h: highlighted(), body: /bump!/i.test(document.body.innerText) }); if (t > ms) clearInterval(id); }, 20);
  }
  function moves() { const m = (document.body.innerText.match(/moves:\s*(\d+)/i) || [])[1]; return m === undefined ? null : +m; }
  function click(name) { const b = btn(B[name]); if (!b) return 'nobutton'; if (b.disabled) return 'disabled'; b.click(); return 'ok'; }
  function key(k) { const ev = new KeyboardEvent('keydown', { key: k, code: k, bubbles: true }); document.body.dispatchEvent(ev); }
  return { board, cells, find, btn, B, pathText, arrows, arrowEls, highlighted, markBase, sample, moves, click, key, txt };
})(); true
"""

def _j(expr, default=None):
    try:
        v = js(expr)
        return default if v is None else v
    except Exception:
        return default

def _load(url):
    goto_url(url); wait_for_load(); time.sleep(0.8)
    # background tabs clamp timers to 1 s; keep the tab focused so 400 ms steps can be measured
    for m, kw in (('Page.bringToFront', {}), ('Emulation.setFocusEmulationEnabled', {'enabled': True})):
        try: cdp(m, **kw)
        except Exception: pass
    _j(HELPER)

def _click(name):
    return _j(f"__tp.click('{name}')", "err")

def _treasure():
    return _j("__tp.find('💎')")

def _player():
    return _j("__tp.find('🧍')")

def _body():
    return _j("document.body.innerText", "")

def _plan(moves):
    _click('clear')
    for m in moves:
        _click(m)

def _run_and_wait(n, extra=1.5):
    _click('run'); time.sleep(n * 0.45 + extra)
    # wait for buttons to be enabled again (run finished)
    for _ in range(20):
        if _j("!(__tp.btn(__tp.B.run) || {}).disabled", True): break
        time.sleep(0.3)

def _path_to(t, extra=None):
    mv = ['down'] * t[0] + ['right'] * t[1]
    return mv

def run_suite(url):
    R = []
    def check(name, fn):
        try:
            ok, info = fn()
        except Exception as e:
            ok, info = False, 'EXC ' + repr(e)[:150]
        R.append((name, bool(ok), str(info)[:160]))
        print(('PASS ' if ok else 'FAIL ') + name + ' :: ' + str(info)[:160])

    _load(url)

    def t1():
        cs = _j("(__tp.cells()||[]).length", 0)
        return cs == 16 and _player() == [0, 0], f"cells={cs} player={_player()}"
    check('01 board 4x4, player starts r1c1', t1)

    def t2():
        seen = set(); bad = 0
        for _ in range(30):
            _click('newg'); time.sleep(0.05); _j(HELPER)
            t = _treasure()
            if not t or t == [0, 0]: bad += 1
            else: seen.add(tuple(t))
        return bad == 0 and len(seen) >= 4, f"bad={bad} distinct={len(seen)}"
    check('02 treasure random, visible, never on start', t2)

    _load(url)
    def t3():
        b = _body().lower()
        return ('run' in b) and _j("!!__tp.btn(__tp.B.run)", False), "planning UI with Run button present"
    check('03 two phases (planning then run)', t3)

    def t4():
        _plan(['right', 'down'])
        a = _j("__tp.arrows()", "")
        _j("__tp.key('ArrowRight'); __tp.key('ArrowDown'); true"); time.sleep(0.2)
        a2 = _j("__tp.arrows()", "")
        return a == '→ ↓' and a2 == '→ ↓ → ↓', f"buttons='{a}' after keys='{a2}' (expect 2 arrows each, keys may double-fire={a2.count('→')})"
    check('04 buttons + arrow keys build the path', t4)

    def t5():
        _plan(['right', 'right', 'down'])
        p = _player(); bt = _j("(__tp.cells()||[]).map(k => k.t).join('')", "")
        rest = ''.join(ch for ch in bt.replace('🧍', '').replace('💎', '') if not ch.isspace() and ch not in '\ufe0f\u200d')
        return p == [0, 0] and rest == '', f"player={p} board_text_besides_emoji='{rest[:40]}'"
    check('05 no movement and no path drawn during planning', t5)

    def t6():
        _click('clear'); empty = _j("__tp.pathText()", "")
        _plan(['right', 'right', 'down', 'down', 'left'])
        a = _j("__tp.arrows()", "")
        return '(no moves yet)' in empty and a == '→ → ↓ ↓ ←', f"empty='{empty}' arrows='{a}'"
    check('06 "Your path" block, arrows in order, "(no moves yet)"', t6)

    def t7():
        _plan(['right', 'down', 'left']); _click('undo'); a = _j("__tp.arrows()", "")
        _click('clear'); e = _j("__tp.pathText()", "")
        return a == '→ ↓' and '(no moves yet)' in e, f"after undo='{a}' after clear='{e}'"
    check('07 Undo last move / Clear path', t7)

    def t8():
        _plan(['right', 'right', 'down', 'down', 'left']); m = _j("__tp.moves()")
        return m == 5 and 'moves: 5' in _body().lower(), f"moves={m}"
    check('08 "Moves: N" counter', t8)

    # --- run phase: use a non-winning 3-move path that stays on board and avoids the treasure
    def safe3():
        t = tuple(_treasure())
        for cand in (['right', 'right', 'down'], ['down', 'down', 'right'], ['right', 'down', 'down'], ['down', 'right', 'right']):
            r, c = 0, 0; cells = []
            for m in cand:
                r += {'down': 1, 'up': -1}.get(m, 0); c += {'right': 1, 'left': -1}.get(m, 0); cells.append((r, c))
            if t not in cells: return cand, cells
        return None, None

    def _sampled_run():
        _load(url); cand, cells = safe3(); _plan(cand)
        _j("__tp.markBase(); __tp.sample(3500); __tp.click('run'); true"); time.sleep(4)
        return cand, cells, _j("window.__samples", [])

    def t9():
        cand, cells, S = _sampled_run()
        ch = []  # times when the player's cell changed
        last = (0, 0)  # the run always starts on the start cell
        for x in S:
            p = tuple(x['p'] or ())
            if p and p != last: ch.append((x['t'], p)); last = p
        gaps = [b[0] - a[0] for a, b in zip(ch, ch[1:])]
        ok = [c[1] for c in ch] == cells and all(250 <= g <= 700 for g in gaps)
        return ok, f"cells visited {[c[1] for c in ch]} expected {cells}; step gaps ms {gaps}"
    check('09 Run animates step by step (~400 ms/step)', t9)

    def t10():
        cand, cells, S = _sampled_run()
        seq = []
        for x in S:
            if not seq or seq[-1] != x['h']: seq.append(x['h'])
        idx = [h for h in seq if h >= 0]
        return idx[:3] == [0, 1, 2], f"highlight index sequence {seq}"
    check('10 current arrow highlighted during run', t10)

    def t11():
        _load(url); cand, cells = safe3(); _plan(cand); _click('run'); time.sleep(0.2)
        st = _j("JSON.stringify(['up','down','left','right','undo','clear','run'].map(n=>{const b=__tp.btn(__tp.B[n]); return b? (b.disabled || b.getAttribute('aria-disabled')==='true') : null}))", "[]")
        before = _j("__tp.moves()"); _click('up'); after = _j("__tp.moves()")
        time.sleep(2)
        flags = json.loads(st)
        return all(f is True for f in flags) and before == after, f"disabled flags {flags} moves {before}->{after}"
    check('11 planning buttons + Run disabled while running', t11)

    def t12():
        _load(url); t = tuple(_treasure())
        mv = ['up', 'right'] if t != (0, 1) else ['left', 'down']
        end = (0, 1) if t != (0, 1) else (1, 0)
        _plan(mv); _click('run'); bump = False
        for _ in range(30):
            if 'bump!' in _body().lower(): bump = True
            time.sleep(0.05)
        time.sleep(1)
        return bump and tuple(_player() or ()) == end, f"bump shown={bump} final={_player()} expected={list(end)}"
    check('12 off-board move = Bump!, stays, run continues', t12)

    def t13():
        _load(url); t = _treasure(); mv = _path_to(t); _plan(mv); _run_and_wait(len(mv))
        b = _body()
        return 'Success!' in b, f"treasure={t} path={mv} -> {'Success!' in b}"
    check('13 win when the last move ends on the treasure', t13)

    def t14():
        _load(url); t = _treasure(); mv = _path_to(t)
        extra = 'right' if t[1] < 3 else 'left'
        mv = mv + [extra]; _plan(mv); _run_and_wait(len(mv)); b = _body()
        return 'Failed' in b and 'passed the treasure too early but did not end on it' in b and 'Success!' not in b, f"path={mv} text has early-reason={'passed the treasure too early' in b}"
    check('14 stepping on treasure early does not count', t14)

    def t15():
        _load(url); t = tuple(_treasure())
        mv, end = (['right'], (0, 1)) if t != (0, 1) else (['down'], (1, 0))
        _plan(mv); _run_and_wait(1); b = _body()
        ok_wrong = 'Failed' in b and 'ended on the wrong cell' in b
        zero = any(z in b.lower() for z in ('row 0', 'column 0', 'col 0', '(0,', '(0 ,'))
        one_based = (str(end[0] + 1) in b) and (str(end[1] + 1) in b)
        _load(url); _click('clear'); r = _click('run'); time.sleep(1.2); b2 = _body()
        ok_empty = 'empty path' in b2
        return ok_wrong and ok_empty and not zero and one_based, f"wrong-cell={ok_wrong} empty={ok_empty} (run click={r}) zero-based-text={zero} 1-based={one_based}"
    check('15 result text: Success!/Failed + reasons, 1-based', t15)

    def t16():
        _load(url); cand, cells = safe3(); _plan(cand); _run_and_wait(3)
        ts = set()
        for _ in range(6):
            _click('newg'); time.sleep(0.15); ts.add(tuple(_treasure() or ()))
        p = _player(); e = _j("__tp.pathText()", ""); m = _j("__tp.moves()")
        return p == [0, 0] and '(no moves yet)' in e and m == 0 and len(ts) >= 2, f"player={p} path='{e}' moves={m} treasures={len(ts)}"
    check('16 New game resets player/path, new treasure', t16)

    def t17():
        _load(url)
        info = _j("""(() => { const b = __tp.board().getBoundingClientRect(); const cs = __tp.cells();
            const sq = cs.every(k => Math.abs(k.w - k.h) <= 2);
            return {center: Math.abs((b.left + b.width/2) - innerWidth/2) / innerWidth, sq, w: Math.round(cs[0].w), h: Math.round(cs[0].h)}; })()""", {})
        return info.get('center', 1) < 0.1 and info.get('sq') and _player() and _treasure(), f"{info}"
    check('17 centered board, square cells, 🧍 and 💎', t17)

    n = sum(1 for r in R if r[1])
    print(f"RESULT {n}/{len(R)}")
    return R