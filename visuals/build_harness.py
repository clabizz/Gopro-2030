"""Local test: wrap a dashboard page in a stand-in `dash` runtime with the CSVs inlined.
Usage: python3 visuals/build_harness.py <page.html> <out.html> <csv_dir>; serve visuals/ and open out.html.
<csv_dir> holds games.csv-style mock_games.csv and mock_paths.csv (visuals/mock_data, or a renamed copy of a run's output)."""
import json, sys
from pathlib import Path

page, out = Path(sys.argv[1]), Path(sys.argv[2])
mock = Path(sys.argv[3])
csvs = {"games": (mock / "mock_games.csv").read_text(), "paths": (mock / "mock_paths.csv").read_text(),
        "market": (Path(__file__).resolve().parent.parent / "data" / "market_shares_jiqian.csv").read_text()}
text = page.read_text()
for name in ["vs.css", "vs.js"]:  # inline the page's own files, as the dashboard loads them
    f = page.parent / name
    if f.exists():
        tag = f'<link rel="stylesheet" href="{name}">' if name.endswith(".css") else f'<script src="{name}"></script>'
        text = text.replace(tag, f"<style>{f.read_text()}</style>" if name.endswith(".css") else f"<script>{f.read_text()}</script>")

harness = """<!doctype html><html><head><meta charset="utf-8">
<script src="https://cdn.jsdelivr.net/npm/d3@7"></script>
<style>
:root{--font-anthropic-sans:system-ui;--font-anthropic-serif:Georgia,serif;--color-fg:#1a1a1a;--color-fg-muted:#666;--color-bg:#fff;
--color-panel:#fafaf8;--color-border-line:#e3e1dc;--color-ok:#2e8b57;--color-warn:#d4a017;--color-bad:#c0392b;
--cds-font-size-caption:12px;--cds-font-size-body:14px;--cds-font-size-heading:18px;--cds-font-size-title:28px;--cds-font-weight-medium:500;
--cds-gap-xs:4px;--cds-gap-sm:8px;--cds-gap-md:12px;--cds-gap-lg:16px;--cds-gap-xl:24px;--cds-pad-sm:6px;--cds-pad-md:12px;--cds-pad-lg:16px;--cds-radius:8px;
--cds-chart-grid:#eee;--cds-chart-muted:#c9c6bf;--cds-ease-out:cubic-bezier(.2,.8,.2,1);--cds-dur-slow:400ms;--cds-chart-axis:#bbb;--cds-chart-reference:#888;--cds-chart-status-critical:#c0392b;--cds-text-secondary:#666;
--cds-surface-popover:#fff;--cds-border:#ddd;--cds-shadow-popover:0 2px 8px rgba(0,0,0,.15)}
body{margin:16px;background:var(--color-bg)} #errors{color:#c00;font:12px monospace;white-space:pre-wrap}
</style></head><body><div id="errors"></div><div id="dash-root"></div>
<script>
window.__errors = [];
const logErr = (m) => { window.__errors.push(m); document.getElementById('errors').textContent += m + '\\n'; };
window.addEventListener('error', (e) => logErr('ERROR: ' + e.message + ' @' + e.lineno));
const RAW = __CSVS__;
const files = {}; for (const k in RAW) { const rows = d3.csvParse(RAW[k]); rows.forEach(r => { for (const c in r) if (r[c] === '') r[c] = null; }); files[k] = rows; }
const calcs = {}, draws = {};
window.dash = {
  colors: ['#2f6fdf', '#e07b39', '#2e9e6b', '#9b59b6', '#c0392b'],
  data(id) {
    if (files[id]) return {status: 'ok', data: files[id], columns: files[id].columns};
    const c = calcs[id];
    if (c) { try { return {status: 'ok', data: c.fn(...c.inputs.map((i) => dash.data(i).data))}; } catch (e) { logErr('CALC ' + id + ': ' + e.message); return {status: 'error', data: null}; } }
    logErr('MISSING source ' + id); return {status: 'missing', data: []};
  },
  calc(id, o) { calcs[id] = o; },
  loader() {},
  onData(fn) { fn(); },
  draw(name, fn) {
    if (fn) draws[name] = fn;
    const f = draws[name]; if (!f) return;
    if (fn && !window.__ready) return;
    document.querySelectorAll('[data-draw="' + name + '"]').forEach((el) => { try { f(el); } catch (e) { logErr('DRAW ' + name + ': ' + e.message); } });
  },
  params: () => ({}), setParams() {}, setLink() {},
};
</script>
<script>
const PAGE = __PAGE__;
(() => {
const root = document.getElementById('dash-root');
const tmp = document.createElement('div'); tmp.innerHTML = PAGE;
const scripts = [...tmp.querySelectorAll('script')]; scripts.forEach((s) => s.remove());
root.append(...tmp.childNodes);
for (const s of scripts) { const n = document.createElement('script'); n.textContent = '(() => {' + s.textContent + '\\n})();'; document.body.append(n); }
window.__ready = true;
for (const name of Object.keys(draws)) dash.draw(name);
// self-check: every calc runs, every drawing filled
for (const id of Object.keys(calcs)) { const d = dash.data(id); if (!d.data || !d.data.length) logErr('EMPTY calc ' + id); }
document.querySelectorAll('[data-draw]').forEach((el) => { if (!['now','settle','copy'].includes(el.dataset.draw) && (!el.textContent.trim() || el.textContent.trim() === '\\u2014')) logErr('UNFILLED draw ' + el.dataset.draw); });
})();
</script></body></html>"""
harness = harness.replace("__CSVS__", json.dumps(csvs)).replace("__PAGE__", json.dumps(text).replace("</", "<\\/"))
out.write_text(harness)
print(out, len(harness))
