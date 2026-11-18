// ---- The piece: calcs, formats, drawings, scenes ----
const GX_STRATS = ['Status quo', 'Price war', 'Move upmarket', 'Data first'];

dash.calc('facts', {inputs: ['games'], title: 'Headline counts',
  description: 'Total mock games, and survivors in the one world shown in chapter 3 (status quo, GoPro alone, ban stays, memory high, AI collapsing).',
  fn: (games) => {
    const cell = games.filter((r) => r.strategy === 'Status quo' && r.version === 'Alone' && String(r.scenario_id) === '4');
    return [{games: games.length, survive: cell.filter((r) => +r.survived === 1).length, of: cell.length}];
  }});

dash.calc('cells', {inputs: ['games'], title: 'Survival per strategy and world, GoPro alone',
  description: 'Share of the 30 mock games in which GoPro survives to 2030, per strategy and world.',
  fn: (games) => d3.rollups(games.filter((r) => r.version === 'Alone'), (v) => Math.round(100 * d3.mean(v, (r) => +r.survived)),
    (r) => r.strategy, (r) => r.scenario_id)
    .flatMap(([strategy, byS]) => byS.map(([sid, survival]) => ({key: strategy + '|' + sid, strategy, scenario_id: +sid, survival})))});

dash.calc('recap', {inputs: ['games'], title: 'Survival alone and recapitalised',
  description: 'Per strategy: % of the 240 mock games (8 worlds × 30) in which GoPro survives, alone and recapitalised.',
  fn: (games) => d3.rollups(games, (v) => ({
    alone: Math.round(100 * d3.mean(v.filter((r) => r.version === 'Alone'), (r) => +r.survived)),
    recap: Math.round(100 * d3.mean(v.filter((r) => r.version === 'Recapitalised'), (r) => +r.survived)),
  }), (r) => r.strategy).map(([strategy, o]) => ({strategy, ...o}))});

dash.calc('effects', {inputs: ['games'], title: 'Effect of each uncertainty on survival, GoPro alone',
  description: 'Per strategy: % surviving when the outcome favours GoPro minus when it does not, in points.',
  fn: (games) => {
    const fav = {ban: 'stays', memory: 'normal from 2027', ai: 'rising'};
    return d3.groups(games.filter((r) => r.version === 'Alone'), (r) => r.strategy).map(([strategy, rows]) => {
      const row = {strategy};
      for (const k of Object.keys(fav)) {
        row[k] = Math.round(100 * (d3.mean(rows.filter((r) => r[k] === fav[k]), (r) => +r.survived)
          - d3.mean(rows.filter((r) => r[k] !== fav[k]), (r) => +r.survived)));
      }
      return row;
    });
  }});

const pct = (v) => v + '%';
const signed = (v) => (v > 0 ? '+' : '') + v;

const root = document.querySelector('#dash-root'), vs = root.querySelector('.vs'), stage = vs.querySelector('.vs-stage');
const [chs, caps, mks] = ['.vs-ch', '.vs-cap', '.vs-mk'].map((q) => [...vs.querySelectorAll(q)]); // one of each, and one scene, per chapter
const still = matchMedia('(prefers-reduced-motion: reduce)');
const words = (el) => el.textContent.replace(/\s+/g, ' ').trim();
const write = (el, s) => { if (el && el.textContent !== s) el.textContent = s; }; // text only when it changes
const says = (i) => [...(caps[i]?.querySelectorAll('.vs-s:not([hidden])') ?? [])]; // a chapter's sentences, less any the data ruled out
const called = (i) => ['.vs-label', 'h1, h2, h3'].map((q) => chs[i]?.querySelector(q)).map((el) => (el ? words(el) : '')).find(Boolean) ?? String(i + 1);
// How a figure is written, by source and field; any other as it comes.
const fmt = {'market.share': pct, 'facts.games': d3.format(','), 'cells.survival': pct, 'recap.alone': pct, 'recap.recap': pct,
  'effects.ban': signed, 'effects.memory': signed, 'effects.ai': signed};
let said = [], durs = [], cur = 0, t = Infinity, playing = false, begun = false, raf = 0, last = 0, heard = null, was = null, pace = 1;
const phase = () => root.getAttribute('data-dash-read-phase'); // there while a reading is open, and for a moment as a reader edits by hand

// While a reading is open every time is scaled by `pace`: how long the voice took over the last caption it read through, against 15 characters a second.
const paced = (at) => (phase() ? at * pace : at);
// The second at which the mark named by `word` arrives in chapter i: where the word starts in the caption; 0 if it isn't there.
const cue = (i, word) => paced(Math.max(0, said[i].indexOf(word)) / 15);
// How far a move that starts at second `from` has got at time t, 0 to 1.
const moved = (t, from, len = 0.6) => d3.easeCubicOut(Math.max(0, Math.min(1, (t - from) / len)));

// Helpers for the drawings
const mk = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
const mark = (tag, cls, source, field, where) => { const e = mk(tag, cls); Object.assign(e.dataset, {source, field, where}); fig(e); return e; };
const enc = (s) => String(s).replace(/%/g, '%25').replace(/&/g, '%26').replace(/=/g, '%3D');
const empty = (el, d) => { el.replaceChildren(d.status === 'error' ? 'Failed to load' : '—'); };
const tipper = (el) => {
  const tip = mk('div', 'gx-tip'); el.append(tip);
  return (target, text) => {
    target.addEventListener('pointerenter', () => {
      const b = el.getBoundingClientRect(), r = target.getBoundingClientRect();
      tip.textContent = text; tip.style.opacity = 1;
      tip.style.left = Math.max(0, Math.min(r.left - b.left, el.clientWidth - tip.offsetWidth)) + 'px';
      tip.style.top = Math.max(0, r.top - b.top - tip.offsetHeight - 6) + 'px';
    });
    target.addEventListener('pointerleave', () => { tip.style.opacity = 0; });
  };
};
const tone = (v) => 'color-mix(in srgb, var(' + (v >= 70 ? '--color-ok' : v >= 40 ? '--color-warn' : '--color-bad') + ') 30%, transparent)';

// Title: a grid of survival, strategy by world, GoPro alone.
dash.draw('d0', (el) => {
  const d = dash.data('cells');
  if (d.status !== 'ok') return empty(el, d);
  const g = mk('div', 'gx-grid');
  g.append(mk('span'));
  for (let s = 1; s <= 8; s++) g.append(mk('span', 'gx-colh', 'W' + s));
  el.replaceChildren(g);
  const tip = tipper(el);
  for (const s of GX_STRATS) {
    g.append(mk('span', 'gx-rowh', s));
    for (let w = 1; w <= 8; w++) {
      const c = d.data.find((r) => r.strategy === s && r.scenario_id === w);
      const cell = c ? mark('span', 'gx-cell', 'cells', 'survival', 'key=' + enc(c.key)) : mk('span', 'gx-cell', '—');
      if (c) { cell.style.background = tone(c.survival); tip(cell, s + ', world ' + w + ': ' + c.survival + '% survive'); }
      g.append(cell);
    }
  }
});

// The fall: GoPro's share in 2022 and 2025, and the 2025 leaders.
dash.draw('d1', (el) => {
  const d = dash.data('market');
  if (d.status !== 'ok') return empty(el, d);
  const order = [['2022', 'GoPro'], ['2025', 'GoPro'], ['2025', 'DJI'], ['2025', 'Insta360']];
  const box = mk('div', 'gx-bars');
  el.replaceChildren(box);
  const tip = tipper(el);
  for (const [year, firm] of order) {
    const r = d.data.find((x) => String(x.year) === year && x.firm === firm);
    if (!r) continue;
    const row = mk('div', 'gx-row'), track = mk('div', 'gx-track'), bar = mk('div', 'gx-bar');
    const w = (+r.share / 100) * 88; // leaves room for the value
    bar.dataset.w = w; bar.style.width = w + '%';
    if (firm === 'GoPro') { bar.classList.add('gx-acc'); bar.style.background = dash.colors[0]; }
    const val = mark('span', 'gx-val', 'market', 'share', 'year=' + year + '&firm=' + enc(firm));
    val.style.left = w + '%';
    track.append(bar, val);
    row.append(mk('span', null, firm + ', ' + year), track);
    box.append(row);
    tip(bar, firm + ' in ' + year + ': ' + r.share + '% of the market');
  }
});

// Thirty games: GoPro cash per game, status quo, alone, world 4.
dash.draw('d2', (el) => {
  const THRESHOLD = 40; // mock failure threshold, $M
  const d = dash.data('paths');
  if (d.status !== 'ok') return empty(el, d);
  const rows = d.data.filter((r) => r.strategy === 'Status quo' && r.version === 'Alone' && String(r.scenario_id) === '4'
    && r.gopro_cash != null && r.gopro_cash !== '');
  const games = d3.groups(rows, (r) => r.game).map(([g, v]) => {
    const pts = v.map((r) => ({year: +r.year, cash: +r.gopro_cash})).sort((a, b) => a.year - b.year);
    return {g, pts, last: pts[pts.length - 1], failed: pts[pts.length - 1].cash < THRESHOLD};
  });
  const W = Math.max(240, el.clientWidth), H = Math.max(160, el.clientHeight), m = {t: 8, r: 24, b: 24, l: 44};
  const x = d3.scaleLinear().domain([2025, 2030]).range([m.l, W - m.r]);
  const y = d3.scaleLinear().domain(d3.extent([0, ...rows.map((r) => +r.gopro_cash)])).nice().range([H - m.b, m.t]);
  el.replaceChildren();
  const svg = d3.select(el).append('svg').attr('width', '100%').attr('height', '100%').attr('viewBox', `0 0 ${W} ${H}`)
    .attr('role', 'img').attr('aria-label', 'GoPro cash in each of 30 mock games, 2025 to 2030; failed games in red');
  svg.append('g').attr('class', 'gx-axis').attr('transform', `translate(0,${H - m.b})`).call(d3.axisBottom(x).ticks(6).tickFormat(d3.format('d')));
  svg.append('g').attr('class', 'gx-axis').attr('transform', `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(4).tickFormat((v) => '$' + v));
  const th = svg.append('g').attr('class', 'gx-th');
  th.append('line').attr('x1', m.l).attr('x2', W - m.r).attr('y1', y(THRESHOLD)).attr('y2', y(THRESHOLD))
    .style('stroke', 'var(--cds-chart-reference)').attr('stroke-dasharray', '4 4');
  th.append('text').attr('x', m.l + 6).attr('y', y(THRESHOLD) + 14) // below the line, at the left, where no line has fallen yet
    .style('fill', 'var(--cds-text-secondary)').style('font-size', 'max(11px, 1.2cqi)').text('failure threshold $' + THRESHOLD + 'M');
  const tip = tipper(el);
  for (const gm of games.sort((a, b) => a.failed - b.failed)) {
    const p = svg.append('path').datum(gm.pts).attr('class', 'gx-line').attr('pathLength', 1).attr('stroke-dasharray', 1)
      .style('stroke', gm.failed ? 'var(--cds-chart-status-critical)' : 'var(--cds-chart-muted)')
      .attr('d', d3.line((q) => x(q.year), (q) => y(q.cash)));
    tip(p.node(), 'Game ' + gm.g + (gm.failed ? ': fails in ' + gm.last.year : ': alive in 2030, cash $' + gm.last.cash + 'M'));
  }
});

// The deal: survival alone and recapitalised, per strategy.
dash.draw('d3', (el) => {
  const d = dash.data('recap');
  if (d.status !== 'ok') return empty(el, d);
  const box = mk('div', 'gx-bars');
  el.replaceChildren(box);
  const tip = tipper(el);
  for (const s of GX_STRATS) {
    const r = d.data.find((x) => x.strategy === s);
    if (!r) continue;
    const row = mk('div', 'gx-row'), pair = mk('div', 'gx-pair');
    for (const field of ['alone', 'recap']) {
      const track = mk('div', 'gx-track'), bar = mk('div', 'gx-bar'), w = (r[field] / 100) * 88;
      bar.dataset.w = w; bar.style.width = w + '%';
      if (field === 'recap') { bar.classList.add('gx-acc'); bar.style.background = dash.colors[0]; }
      const val = mark('span', 'gx-val', 'recap', field, 'strategy=' + enc(s));
      val.style.left = w + '%';
      track.append(bar, val);
      pair.append(track);
      tip(bar, s + (field === 'alone' ? ', alone: ' : ', recapitalised: ') + r[field] + '% survive');
    }
    row.append(mk('span', null, s), pair);
    box.append(row);
  }
});

// Where strategies break: points of survival per uncertainty.
dash.draw('d4', (el) => {
  const d = dash.data('effects');
  if (d.status !== 'ok') return empty(el, d);
  const g = mk('div', 'gx-egrid');
  g.append(mk('span'), mk('span', 'gx-colh', 'US ban stays'), mk('span', 'gx-colh', 'Memory price normal'), mk('span', 'gx-colh', 'AI demand rising'));
  el.replaceChildren(g);
  const top = d3.max(d.data, (r) => Math.max(Math.abs(r.ban), Math.abs(r.memory), Math.abs(r.ai))) || 1;
  for (const s of GX_STRATS) {
    const r = d.data.find((x) => x.strategy === s);
    if (!r) continue;
    const row = mk('div', 'gx-erow');
    row.append(mk('span', 'gx-rowh', s));
    const best = ['ban', 'memory', 'ai'].reduce((a, k) => (r[k] > r[a] ? k : a), 'ban');
    for (const k of ['ban', 'memory', 'ai']) {
      const c = mark('span', 'gx-ecell', 'effects', k, 'strategy=' + enc(s));
      c.style.background = 'color-mix(in srgb, ' + dash.colors[0] + ' ' + Math.round(8 + 50 * Math.abs(r[k]) / top) + '%, transparent)';
      if (k === best) c.dataset.max = '1';
      row.append(c);
    }
    g.append(row);
  }
});

const els = (i, q) => [...(chs[i]?.querySelectorAll(q) ?? [])];
const grow = (bar, p) => { bar.style.width = (+bar.dataset.w * p) + '%'; };
// One function per chapter: styles from t only; t = Infinity is the chapter whole.
const scenes = [
  (t) => { els(0, '.gx-cell').forEach((c, k) => { c.style.opacity = moved(t, cue(0, 'four') + k * 0.03, 0.4); }); },
  (t) => {
    const at = [cue(1, '2022'), cue(1, 'By 2025'), cue(1, 'new leader'), cue(1, 'new leader') + 0.3];
    els(1, '.gx-row').forEach((row, k) => {
      const s = at[k] ?? 0, bar = row.querySelector('.gx-bar'), val = row.querySelector('.gx-val');
      if (bar) grow(bar, moved(t, s));
      if (val) val.style.opacity = moved(t, s + 0.6, 0.3);
    });
  },
  (t) => {
    const s = cue(2, 'Each line');
    els(2, '.gx-line').forEach((p, k) => { p.style.strokeDashoffset = 1 - moved(t, s + k * 0.04, 2.5); });
    for (const th of els(2, '.gx-th')) th.style.opacity = moved(t, cue(2, 'Red lines'), 0.4);
  },
  (t) => {
    const a = cue(3, 'Grey'), b = cue(3, 'Coloured');
    els(3, '.gx-row').forEach((row, k) => row.querySelectorAll('.gx-track').forEach((tr, j) => {
      const s = (j ? b : a) + k * 0.15, bar = tr.querySelector('.gx-bar'), val = tr.querySelector('.gx-val');
      if (bar) grow(bar, moved(t, s));
      if (val) val.style.opacity = moved(t, s + 0.6, 0.3);
    }));
  },
  (t) => {
    const a = cue(4, 'Each number'), b = cue(4, 'biggest');
    els(4, '.gx-erow').forEach((r, k) => { for (const c of r.children) c.style.opacity = moved(t, a + k * 0.4, 0.4); });
    els(4, '[data-max]').forEach((c) => { c.style.outline = t >= b ? '2px solid var(--color-fg)' : 'none'; });
  },
  (t) => { ['calibrated', 'predict', 'Only then'].forEach((w, k) => { const s = els(5, '.gx-step')[k]; if (s) s.style.opacity = 0.25 + 0.75 * moved(t, cue(5, w), 0.5); }); },
];

// ---- The engine, as the skeleton gives it ----
const places = (v) => { const [m, e = 0] = String(v).split('e'); return Math.min(100, Math.max(0, (m.split('.')[1] ?? '').length - e)) || 0; };
const shown = (s) => (String(s).match(/\.(\d+)/)?.[1] ?? '').length;
const count = (real, copy, p, value, f) => {
  real.style.opacity = p < 1 ? 0 : 1; copy.style.opacity = p > 0 && p < 1 ? 1 : 0;
  if (p >= 1) return;
  let s = f(value * p);
  if (shown(s) > shown(f(value))) s = f(+(value * p).toFixed(places(value)));
  write(copy, s);
};

function fig(el) { // the one place marked text is written: fills one mark, its row found as the dashboard finds it
  const dec = (s) => { try { return decodeURIComponent(s); } catch { return s; } };
  const {source, field, where, row: n} = el.dataset, d = dash.data(source), rows = d.status === 'ok' && Array.isArray(d.data) ? d.data : [];
  const row = where == null ? rows[+(n ?? 0)] : rows.find((r) => where.split('&').every((p) => {
    const i = p.indexOf('='); return i > 0 && String(r[dec(p.slice(0, i)).trim()] ?? '') === dec(p.slice(i + 1)); }));
  const v = row?.[field];
  write(el, v == null || v === '' ? '—' : (fmt[source + '.' + field] ?? String)(v));
}
dash.draw('fig', fig);
for (const name of ['runs', 'now', 'copy']) dash.draw(name, () => {});
const due = new Map();
function timing() {
  said = chs.map((_, i) => says(i).map(words).join(' ')); durs = said.map((s) => s.length / 15 + 1);
  chs.forEach((_, i) => { let at = 0; for (const s of says(i)) { const w = words(s), j = said[i].indexOf(w, at); due.set(s, (j < 0 ? at : j) / 15); if (j >= 0) at = j + w.length; } });
  write(vs.querySelector('.vs-runs'), String(Math.round(d3.sum(durs) / 5) * 5));
}
function draw(i, t) {
  scenes[i]?.(still.matches || t >= paced(durs[i]) ? Infinity : t);
  const ss = says(i), k = begun ? ss.findLastIndex((s) => t >= paced(due.get(s))) : 0;
  ss.forEach((s, j) => s.classList.toggle('vs-on', j === Math.max(0, k)));
}
function frame() {
  draw(cur, t);
  mks.forEach((m, j) => { for (const bar of m.children) bar.style.width = (j < cur ? 1 : j > cur ? 0 : t === Infinity ? +begun : Math.min(1, t / paced(durs[cur]))) * 100 + '%'; });
}
function show(i, from) {
  if (i !== cur) { draw(cur, Infinity); if (!phase()) write(vs.querySelector('.vs-now'), called(i)); }
  [cur, t] = [i, from];
  for (const set of [chs, caps]) set.forEach((el, j) => el.classList.toggle('vs-on', j === i));
  chs.forEach((ch, j) => ch.setAttribute('aria-hidden', String(j !== i)));
  for (const set of [mks, caps]) set.forEach((el, j) => (j === i ? el.setAttribute('aria-current', 'true') : el.removeAttribute('aria-current')));
  mks.forEach((m, j) => m.getAttribute('aria-label') === called(j) || m.setAttribute('aria-label', called(j)));
  frame();
}
function tick(now) {
  raf = 0;
  if (!vs.isConnected || (phase() ? phase() !== 'playing' : !playing)) return;
  t += last ? Math.min(0.1, (now - last) / 1000) : 0; last = now;
  if (phase() || t < durs[cur]) frame();
  else if (cur < chs.length - 1) show(cur + 1, 0);
  else return play(false);
  raf = requestAnimationFrame(tick);
}
const kick = () => { if (!raf) { last = 0; raf = requestAnimationFrame(tick); } };
function look() { const on = phase() ? /starting|playing/.test(phase()) : playing; vs.classList.toggle('vs-playing', on); vs.querySelector('.vs-controls .vs-toggle')?.setAttribute('aria-label', on ? 'Pause' : 'Play'); }
function play(on) { playing = on; begun ||= on; look(); frame(); if (on) kick(); }
const from = (i) => (show(Math.max(0, Math.min(chs.length - 1, i)), 0), phase() || play(true));
const on = (q, f) => { const b = vs.querySelector('.vs-controls ' + q); if (b) b.onclick = f; };
on('.vs-toggle', () => phase() || (playing ? play(false) : t < durs[cur] ? play(true) : from(cur === chs.length - 1 ? 0 : cur)));
on('.vs-back', () => from(cur - 1));
on('.vs-next', () => from(cur + 1));
mks.forEach((m, j) => (m.onclick = () => from(j)));
on('.vs-cc', (e) => e.currentTarget.setAttribute('aria-pressed', String(!vs.classList.toggle('vs-hush'))));
stage.onpointermove = stage.onpointerdown = (e) => {
  const m = e.pointerType === 'mouse', move = e.type === 'pointermove', l = stage.classList;
  if (move && Math.abs(e.clientX - stage.x) + Math.abs(e.clientY - stage.y) < 4) return;
  [stage.x, stage.y] = [e.clientX, e.clientY];
  l.toggle('vs-idle', false); l.toggle('vs-touch', !m); l.toggle('vs-held', move && !!e.target.closest('.vs-controls'));
  clearTimeout(stage.idle); if (m) stage.idle = setTimeout(() => l.add('vs-idle'), 3000);
};
still.onchange = () => (vs.isConnected ? frame() : (still.onchange = null));

const mo = new MutationObserver(() => {
  if (!vs.isConnected) return mo.disconnect();
  const now = vs.querySelector('[data-dash-read-now]'), p = phase(), again = p === 'starting' && was !== 'starting';
  const through = heard && p === 'playing' && was === 'playing';
  const before = was; was = p;
  if (!p) { if (heard) t /= pace; heard = null; if (before) play(/starting|playing/.test(before)); return; }
  playing = false; begun = true; look();
  write(vs.querySelector('.vs-now'), '');
  if (now && (now !== heard || again)) {
    if (through) pace = Math.max(0.5, Math.min(1.5, t / (durs[cur] - 1) || 1));
    const i = caps.indexOf((heard = now));
    if (i >= 0) show(i, 0);
  }
  if (p === 'ended') show(cur, Infinity);
  kick();
});
mo.observe(root, {subtree: true, attributes: true, attributeFilter: ['data-dash-read-phase', 'data-dash-read-now']});

let paper = false;
function seat() {
  const top = vs.querySelector('.vs-in').getBoundingClientRect().top;
  chs.forEach((ch, i) => { const row = ch.querySelector('.vs-say, .vs-draw'); if (row && caps[i]) caps[i].style.top = row.getBoundingClientRect().top - top + 'px'; });
  if (durs.length) frame();
  if (paper && durs.length) scenes.forEach((scene) => scene(Infinity));
}

let box = vs.parentElement;
while (box.parentElement && !/auto|scroll/.test(getComputedStyle(box).overflowY)) box = box.parentElement;
const fit = () => vs.style.setProperty('--room', Math.max(240, box.getBoundingClientRect().bottom - box.scrollTop - vs.getBoundingClientRect().top
  - parseFloat(getComputedStyle(root).paddingBottom) - parseFloat(getComputedStyle(box).paddingBottom)) + 'px');
const ro = new ResizeObserver(() => (vs.isConnected ? (fit(), seat()) : ro.disconnect())); for (const el of [box, stage, ...vs.querySelectorAll('.vs-draw')]) ro.observe(el);
document.fonts.ready.then(() => vs.isConnected && seat());
addEventListener('beforeprint', () => vs.isConnected && (paper = true, play(false), show(cur, Infinity), seat()));
addEventListener('afterprint', () => (paper = false));

dash.onData(fit);
dash.draw('settle', () => { timing(); show(cur, t); seat(); });
