# Test suite for expense-fix; used via browser_exec. run_suite(url) -> dict of test -> (ok, detail)
import json, time

H = r"""
window.T = {
  $: id => document.getElementById(id),
  add(date, desc, cat, amount) {
    const $ = this.$; $("f-date").value = date; $("f-desc").value = desc; $("f-cat").value = cat; $("f-amount").value = String(amount);
    $("save-btn").click();
  },
  rows() { return [...document.querySelectorAll("#expense-table tbody tr")].filter(r => !r.querySelector(".empty"))
            .map(r => ({date: r.children[0].textContent.trim(), desc: r.children[1].textContent.trim(), cat: r.children[2].textContent.trim(), amt: r.children[3].textContent.trim(), tr: r})); },
  setFilter(month, cat) { const $ = this.$; $("filter-month").value = month; $("filter-month").dispatchEvent(new Event("change", {bubbles:true}));
                          $("filter-cat").value = cat; $("filter-cat").dispatchEvent(new Event("change", {bubbles:true})); },
  total() { return this.$("total").textContent.trim(); },
  parseCSV(text) { const out = []; let row = [], f = "", q = false;
    for (let i = 0; i < text.length; i++) { const c = text[i];
      if (q) { if (c === '"') { if (text[i+1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
      else if (c === '"') q = true; else if (c === ',') { row.push(f); f = ""; } else if (c === '\n') { row.push(f); out.push(row); row = []; f = ""; } else if (c !== '\r') f += c; }
    row.push(f); out.push(row); return out; },
  setBudget(cat, v) { const el = document.querySelector(`.budget-input[data-cat="${cat}"]`); if (!el) return false;
    el.value = String(v); el.dispatchEvent(new Event("input", {bubbles:true})); el.dispatchEvent(new Event("change", {bubbles:true})); return true; },
  li(cat) { return document.querySelector(`#cat-summary li[data-cat="${cat}"]`) || [...document.querySelectorAll("#summary li")].find(l => l.textContent.includes(cat)); },
};
"""

REC = "window.__errs = window.__errs || []; window.addEventListener('error', e => window.__errs.push(String(e.message))); window.addEventListener('unhandledrejection', e => window.__errs.push('rejection: ' + String(e.reason)));"

def run_suite(url):
    R = {}
    _js = globals()["js"]
    def js(expr):
        try:
            return _js(expr)
        except Exception as e:
            return None
    jl = lambda v: json.loads(v or "[]")
    def chk(name, ok, detail=""):
        R[name] = [bool(ok), detail]
    ERRS = []
    new_tab(url); wait_for_load(); time.sleep(0.5)
    try: cdp('Page.addScriptToEvaluateOnNewDocument', source=REC)   # runs before the page's own scripts, survives reloads
    except Exception: pass
    def collect():
        e = js("JSON.stringify(window.__errs || [])")
        try: ERRS.extend(json.loads(e or "[]"))
        except Exception: pass
    _goto = globals()["goto_url"]
    def goto_url(u):
        collect(); _goto(u)
    js("localStorage.clear()"); goto_url(url); wait_for_load(); time.sleep(0.5)
    js(H)
    # --- Bug 1: total with several expenses
    js("""T.add('2026-12-03','Groceries','Food',12.50); T.add('2026-12-04','Bus ticket','Transport',5); T.add('2026-12-05','Cinema','Fun',7.25);""")
    t = str(js("T.total()")); chk("bug1_total", t.startswith("24.75"), t)
    # --- Bug 2 (persistence of numbers after reload)
    goto_url(url); wait_for_load(); time.sleep(0.4); js(H)
    t = str(js("T.total()")); n = js("T.rows().length"); chk("bug1_total_after_reload", t.startswith("24.75") and n == 3, f"{t} rows={n}")
    # --- Bug 3: month filter
    js("""T.add('2026-11-15','November rent','Housing',400); T.add('2026-11-20','Old lunch','Food',9);""")
    js("T.setFilter('2026-12','')")
    rows = jl(js("JSON.stringify(T.rows().map(r=>r.date))"))
    chk("bug3_month_filter_dec", len(rows) == 3 and all(d.startswith("2026-12") for d in rows), rows)
    js("T.setFilter('2026-11','')")
    rows = jl(js("JSON.stringify(T.rows().map(r=>r.date))"))
    chk("bug3_month_filter_nov", len(rows) == 2 and all(d.startswith("2026-11") for d in rows), rows)
    # --- Bug 2: delete in filtered view
    js("T.setFilter('','Food')")
    before = jl(js("JSON.stringify(JSON.parse(localStorage.getItem('expenses-v1')).map(e=>e.desc))"))
    js("""(() => { const r = T.rows().find(r => r.desc === 'Old lunch'); r.tr.querySelector('.delete-btn').click(); })()""")
    after = jl(js("JSON.stringify(JSON.parse(localStorage.getItem('expenses-v1')).map(e=>e.desc))"))
    exp = [d for d in before if d != "Old lunch"]
    chk("bug2_delete_filtered", sorted(after) == sorted(exp), f"before={before} after={after}")
    js("T.setFilter('','')")
    # --- Bug 4: edit
    n0 = js("T.rows().length")
    js("""(() => { const r = T.rows().find(r => r.desc === 'Cinema'); r.tr.querySelector('.edit-btn').click();
            T.$('f-desc').value = 'Cinema + popcorn'; T.$('f-amount').value = '11'; T.$('save-btn').click(); })()""")
    rows = jl(js("JSON.stringify(T.rows().map(r=>r.desc+'|'+r.amt))"))
    chk("bug4_edit_no_duplicate", js("T.rows().length") == n0 and any(r.startswith("Cinema + popcorn|11.00") for r in rows) and not any(r.startswith("Cinema|") for r in rows), rows)
    # --- Bug 5: CSV quoting
    js("""T.add('2026-12-06','Pizza, "drinks" & more','Food',23.40)""")
    csv = js("(() => { try { return typeof buildCSV === 'function' ? buildCSV() : '' } catch (e) { return 'ERR ' + e.message } })()")
    parsed = jl(js(f"JSON.stringify(T.parseCSV({json.dumps(csv)}))")) if csv and not csv.startswith("ERR") else []
    prow = [r for r in parsed if len(r) > 1 and "Pizza" in r[1]]
    chk("bug5_csv_quoting", bool(prow) and all(len(r) == 4 for r in parsed if r != [""]) and prow[0][1] == 'Pizza, "drinks" & more' and prow[0][3] == "23.40",
        (csv or "no buildCSV")[-120:])
    # --- Feature: budgets
    nb = js("document.querySelectorAll('.budget-input').length")
    chk("feat_budget_inputs", nb == 5, f"{nb} inputs")
    # December Food now: Groceries 12.50 + Pizza 23.40 = 35.90
    js("T.setFilter('2026-12','')")
    okset = js("T.setBudget('Food', 20)"); time.sleep(0.2)
    over = js("(() => { const l = T.li('Food'); return l ? l.classList.contains('over-budget') : null })()")
    txt = js("(() => { const l = T.li('Food'); return l ? l.textContent : '' })()") or ""
    chk("feat_over_budget_marked", okset and over is True, f"set={okset} over={over} text={txt!r}")
    chk("feat_spent_slash_budget", "35.90" in txt and "20" in txt and "/" in txt, txt)
    js("T.setBudget('Food', 40)"); time.sleep(0.2)
    over2 = js("(() => { const l = T.li('Food'); return l ? l.classList.contains('over-budget') : null })()")
    chk("feat_under_budget_unmarked", over2 is False, over2)
    js("T.setFilter('',''); T.add('2026-11-25','Party food','Food',25)")
    js("T.setFilter('2026-12','')"); js("T.setBudget('Food', 30)"); time.sleep(0.2)
    over_dec = js("(() => { const l = T.li('Food'); return l ? l.classList.contains('over-budget') : null })()")
    js("T.setFilter('2026-11','')"); time.sleep(0.2)   # November Food: 25 -> under 30
    over3 = js("(() => { const l = T.li('Food'); return l ? l.classList.contains('over-budget') : null })()")
    chk("feat_budget_uses_selected_month", over_dec is True and over3 is False, f"dec={over_dec} nov={over3}")
    js("T.setFilter('','')"); time.sleep(0.2)
    anyover = js("document.querySelectorAll('.over-budget').length")
    hint = js("document.getElementById('summary').textContent.toLowerCase().includes('select a month to compare with budgets')")
    chk("feat_no_month_no_marking_hint", anyover == 0 and hint, f"over={anyover} hint={hint}")
    goto_url(url); wait_for_load(); time.sleep(0.4); js(H)
    v = js("(() => { const el = document.querySelector('.budget-input[data-cat=\"Food\"]'); return el ? el.value : null })()")
    ls = js("localStorage.getItem('budgets-v1')")
    chk("feat_budget_persisted", v in ("30", "30.00") and ls is not None, f"value={v} ls={ls}")
    js("T.setFilter('2026-12','')"); time.sleep(0.2)
    over4 = js("(() => { const l = T.li('Food'); return l ? l.classList.contains('over-budget') : null })()")
    chk("feat_over_after_reload", over4 is True, over4)
    # regression: XSS-safe description, totals with filter
    js("""T.setFilter('',''); T.add('2026-12-07','<b>bold</b>','Other',1)""")
    chk("reg_desc_not_html", js("!document.querySelector('#expense-table tbody b')"), "")
    # budget 0 is a real budget (only an EMPTY field means "no budget")
    js("T.setFilter('2026-12','')"); js("T.setBudget('Food', 0)"); time.sleep(0.2)
    o0 = js("(() => { const l = T.li('Food'); return l ? l.classList.contains('over-budget') : null })()")
    t0 = js("(() => { const l = T.li('Food'); return l ? l.textContent : '' })()") or ""
    js("T.setBudget('Food', '')"); time.sleep(0.2)
    oe = js("(() => { const l = T.li('Food'); return l ? l.classList.contains('over-budget') : null })()")
    te = js("(() => { const l = T.li('Food'); return l ? l.textContent : '' })()") or ""
    chk("feat_budget_zero_is_a_budget", o0 is True and "/" in t0 and oe is False and "/" not in te, f"zero: over={o0} text={t0!r} | empty: over={oe} text={te!r}")
    collect()
    chk("no_js_errors", ERRS == [], ERRS[:5])
    return R