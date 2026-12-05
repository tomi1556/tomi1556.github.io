// 技の組み立ての計算（旧 assets/build.js と同じきまり）。状態は書きかえず、新しい状態を返す。

export const TIER = ['', '一の段', '二の段', '三の段', '奥義'];
export const ROMAN = ['', 'Ⅰ', 'Ⅱ', 'Ⅲ'];
export const DEFAULT_LV = 25;

export function initial(D) {
  return {
    cur: 0,
    sel: null,
    trial: true,
    lv: D.paths.map(() => DEFAULT_LV),
    rk: D.paths.map((p) => p.nodes.map(() => 0)),
  };
}

const clone = (st) => ({...st, lv: st.lv.slice(), rk: st.rk.map((r) => r.slice())});
const idx = (p, id) => p.nodes.findIndex((n) => n.id === id);

export function used(D, st, i) {
  let s = 0;
  D.paths[i].nodes.forEach((n, j) => {
    for (let r = 0; r < st.rk[i][j]; r++) s += n.cost[r];
  });
  return s;
}

function top3(D, st, i) {
  return D.paths[i].nodes.filter((n, j) => n.t === 3 && st.rk[i][j] > 0).length;
}

/** 次の段を覚えられない理由。覚えられるなら null。 */
export function why(D, st, i, j) {
  const p = D.paths[i], n = p.nodes[j], r = st.rk[i][j];
  if (r >= n.req.length) return '極めました';
  if (n.parent && st.rk[i][idx(p, n.parent)] === 0) return '先に「' + p.nodes[idx(p, n.parent)].name + '」を覚える';
  if (n.t === 4 && top3(D, st, i) < D.capNeeds) return '三の段の技を ' + D.capNeeds + ' つ覚える（いま ' + top3(D, st, i) + '）';
  if (n.t === 4 && r === 0 && !st.trial) return '奥義の試練「' + p.trial + '」を果たす';
  if (st.lv[i] < n.req[r]) return 'Lv' + n.req[r] + ' で覚えられる';
  const left = st.lv[i] - used(D, st, i);
  if (left < n.cost[r]) return '技の種が ' + n.cost[r] + ' 要る（残り ' + left + '）';
  return null;
}

/** 外したとき、つながっている技も外す（st を直接直す：内部用）。 */
function cascade(D, st, i) {
  const p = D.paths[i];
  let changed = true;
  while (changed) {
    changed = false;
    p.nodes.forEach((n, j) => {
      if (st.rk[i][j] === 0) return;
      const bad = (n.parent && st.rk[i][idx(p, n.parent)] === 0) || (n.t === 4 && (top3(D, st, i) < D.capNeeds || !st.trial));
      if (bad) { st.rk[i][j] = 0; changed = true; }
    });
  }
}

/** Lv を下げたとき：届かない段を外し、種が足りなければ上の段から外す（内部用）。 */
function fix(D, st, i) {
  const p = D.paths[i];
  p.nodes.forEach((n, j) => {
    while (st.rk[i][j] > 0 && n.req[st.rk[i][j] - 1] > st.lv[i]) st.rk[i][j]--;
  });
  cascade(D, st, i);
  const order = p.nodes.map((n, j) => j).sort((a, b) => p.nodes[b].t - p.nodes[a].t);
  while (used(D, st, i) > st.lv[i]) {
    const k = order.find((j) => st.rk[i][j] > 0);
    if (k === undefined) break;
    st.rk[i][k]--;
    cascade(D, st, i);
  }
}

export function reducer(D) {
  return function (st, a) {
    const s = clone(st), i = s.cur;
    switch (a.type) {
      case 'path': s.cur = a.i; s.sel = null; return s;
      case 'select': s.sel = a.j; return s;
      case 'add': if (!why(D, s, i, a.j)) s.rk[i][a.j]++; s.sel = a.j; return s;
      case 'sub': if (s.rk[i][a.j] > 0) { s.rk[i][a.j]--; cascade(D, s, i); } s.sel = a.j; return s;
      case 'lv': s.lv[i] = a.lv; fix(D, s, i); return s;
      case 'trial': s.trial = a.on; D.paths.forEach((_, k) => cascade(D, s, k)); return s;
      case 'resetPath': s.lv[i] = DEFAULT_LV; s.rk[i] = D.paths[i].nodes.map(() => 0); s.sel = null; return s;
      case 'resetAll': return {...initial(D), cur: s.cur, trial: s.trial};
      default: return st;
    }
  };
}

// ── URL：#b=道:Lv:段…,…&p=道&t=0（旧版と同じ形なので、前に配ったリンクもそのまま開く） ──
export function encode(D, st) {
  const parts = [];
  D.paths.forEach((p, i) => {
    const r = st.rk[i].join('');
    if (/^0+$/.test(r) && st.lv[i] === DEFAULT_LV) return;
    parts.push(p.id + ':' + st.lv[i] + ':' + r);
  });
  return '#b=' + parts.join(',') + '&p=' + D.paths[st.cur].id + (st.trial ? '' : '&t=0');
}

export function decode(D, hash) {
  const st = initial(D);
  const h = (hash || '').replace(/^#/, '');
  if (h.indexOf('b=') < 0) return st;
  h.split('&').forEach((kv) => {
    const k = kv.split('=')[0], v = decodeURIComponent(kv.slice(k.length + 1));
    if (k === 'b' && v) v.split(',').forEach((e) => {
      const a = e.split(':'), pi = D.paths.findIndex((p) => p.id === a[0]);
      if (pi < 0) return;
      st.lv[pi] = Math.max(1, Math.min(50, parseInt(a[1], 10) || DEFAULT_LV));
      const s = a[2] || '';
      st.rk[pi] = D.paths[pi].nodes.map((n, j) => Math.max(0, Math.min(n.req.length, parseInt(s.charAt(j), 10) || 0)));
    });
    if (k === 'p') { const pi = D.paths.findIndex((p) => p.id === v); if (pi >= 0) st.cur = pi; }
    if (k === 't') st.trial = v !== '0';
  });
  D.paths.forEach((_, i) => fix(D, st, i));
  return st;
}
