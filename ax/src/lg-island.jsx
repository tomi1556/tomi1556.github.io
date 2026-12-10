// サイトの押す所を Liquid Glass（https://liquidglass.onemorethink.dev・MIT）にする。
// 元の HTML はそのまま（JS がない・WebGL2 がない人には、今までの見た目）。読みこんだあとで次の3つを差しかえる：
//   1. a.pbtn / a.gbtn（入り方・Discord などの大きなボタン）→ GlassButton
//   2. 機種のタブ（はじめての方へ）→ 今までのタブに GlassLens（選んだ所をガラスの玉が動く）
//   3. Wiki の切り替え（.wsw）→ GlassLens。押すと玉が動いてから次のページへ
// liquid-glass/ の中は写したまま変えない（作者の決まり）。
import {createRoot} from 'react-dom/client';
import {createPortal} from 'react-dom';
import {useEffect, useState} from 'react';
import {GlassButton} from './liquid-glass/glass-button';
import {GlassLens} from './liquid-glass/glass-lens';

const RENAME = {class: 'className', for: 'htmlFor', tabindex: 'tabIndex'};
function propsOf(el) {
  const p = {};
  for (const a of el.attributes) {
    if (a.name === 'style') {
      const s = {};
      for (const d of a.value.split(';')) {
        const i = d.indexOf(':');
        if (i < 0) continue;
        const k = d.slice(0, i).trim();
        s[k.startsWith('--') ? k : k.replace(/-([a-z])/g, (_, c) => c.toUpperCase())] = d.slice(i + 1).trim();
      }
      p.style = s;
    } else p[RENAME[a.name] || a.name] = a.value;
  }
  return p;
}

function glassButtons() {
  for (const el of document.querySelectorAll('a.pbtn, a.gbtn')) {
    if (el.closest('[data-no-glass]')) continue;
    const host = document.createElement('span');
    host.className = 'lg-host';
    el.replaceWith(host);
    const tinted = el.classList.contains('pbtn');
    createRoot(host).render(
      <GlassButton asChild material={tinted ? 'tinted' : 'clear'} pull={false}>
        <a {...propsOf(el)}><span className="lg-in" dangerouslySetInnerHTML={{__html: el.innerHTML}} /></a>
      </GlassButton>
    );
  }
}

// 選んだ札の中に、玉の休む所（data-glass-highlight）を置く
function mark(opts, cur) {
  for (const o of opts) {
    const h = o.querySelector(':scope > [data-glass-highlight]');
    if (o === cur && !h) {
      const s = document.createElement('span');
      s.setAttribute('data-glass-highlight', '');
      s.setAttribute('aria-hidden', 'true');
      s.className = 'lg-hl';
      o.prepend(s);
    } else if (o !== cur && h) h.remove();
  }
}

function Lens({root, getCur, subscribe}) {
  const [v, setV] = useState(() => getCur()?.dataset.lg);
  useEffect(() => subscribe(setV), []);
  return createPortal(<GlassLens value={v} />, root);
}

function lensOn(root, opts, getCur, subscribe) {
  root.setAttribute('data-glass-host', '');
  root.classList.add('lg-row');
  opts.forEach((o, i) => { o.dataset.lg = 'o' + i; o.classList.add('lg-opt'); });
  mark(opts, getCur());
  const host = document.createElement('span');
  host.hidden = true;
  root.after(host);
  createRoot(host).render(<Lens root={root} getCur={getCur} subscribe={subscribe} />);
}

function glassTabs() {
  for (const list of document.querySelectorAll('.tabs[role="tablist"]')) {
    const opts = [...list.querySelectorAll('[role="tab"]')];
    const cur = () => opts.find((o) => o.getAttribute('aria-selected') === 'true');
    lensOn(list, opts, cur, (set) => {
      const mo = new MutationObserver(() => { const c = cur(); mark(opts, c); set(c?.dataset.lg); });
      opts.forEach((o) => mo.observe(o, {attributes: true, attributeFilter: ['aria-selected']}));
      return () => mo.disconnect();
    });
  }
}

function glassWikiSwitch() {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  for (const nav of document.querySelectorAll('nav.wsw')) {
    const opts = [...nav.querySelectorAll('a')];
    if (!opts.some((o) => o.hasAttribute('aria-current'))) continue;
    // GlassLens は role="tab" の札を見る。行き先はリンクのまま（aria-current も残す）
    opts.forEach((o) => { o.setAttribute('role', 'tab'); o.setAttribute('aria-selected', String(o.hasAttribute('aria-current'))); });
    let picked = opts.find((o) => o.hasAttribute('aria-current'));
    lensOn(nav, opts, () => picked, (set) => {
      const click = (e) => {
        const a = e.target.closest('a');
        if (!a || a === picked || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || reduced) return;
        e.preventDefault();
        picked = a;
        mark(opts, a);
        set(a.dataset.lg);
        setTimeout(() => { location.href = a.href; }, 420);
      };
      nav.addEventListener('click', click);
      return () => nav.removeEventListener('click', click);
    });
  }
}

function start() {
  glassButtons();
  glassTabs();
  glassWikiSwitch();
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
else start();
