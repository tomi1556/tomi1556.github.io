// 意見の広場（iken.html）。受け取り役（Cloudflare Workers）と話す。書いた字はすべて textContent で出す（HTML として読まない）。
(function () {
  'use strict';
  var root = document.getElementById('iken');
  if (!root) return;
  var API = root.getAttribute('data-api') || '';
  var q = new URLSearchParams(location.search);
  if (q.get('api') && /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(q.get('api'))) API = q.get('api'); // 手元で試すときだけ
  var RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var KEY = 'iken_token', ANON_KEY = 'iken_anon';
  var VIEWS = ['feat', 'new', 'ideas'];
  var KIND = { good: 'よい所', bad: '困った所', wish: 'こうしてほしい' };
  // 困った所・こうしてほしいの進み（運営がつける）。done は「改善した」の札に移る
  var VST = { look: '考えています', plan: '直します', done: '改善しました', keep: 'このままにします' };
  function vtot(f) { return f.voices.good + f.voices.bad + f.voices.wish + (f.voices.done || 0); }
  var S = null; // いまの中身
  var view = 'feat', fsort = 'avg', isort = 'lights', fresh = 0;
  var drafts = Object.create(null);
  var sheet = { id: null, kind: 'all', write: 'good' };
  var openThreads = {};

  // ───────── ログインから戻ったとき ─────────
  (function () {
    var h = location.hash;
    if (h.indexOf('#iken_token=') === 0) localStorage.setItem(KEY, decodeURIComponent(h.slice(12)));
    if (h.indexOf('#iken_err=') === 0) {
      var e = h.slice(10);
      setTimeout(function () {
        toast(e === 'not_member' ? '灯原の Discord に入っている人だけ書けます。先に Discord に入ってください。' : e === 'cancel' ? 'ログインをやめました。' : 'ログインできませんでした。もう一度どうぞ。', true);
      }, 300);
    }
    var back = sessionStorage.getItem('iken_view');
    if (h.indexOf('#iken_') === 0) { history.replaceState(null, '', location.pathname + location.search + (back ? '#' + back : '')); }
    var v = location.hash.slice(1);
    if (VIEWS.indexOf(v) >= 0) view = v;
    if (/^idea\/\d+$/.test(v)) view = 'ideas'; // Discord の知らせから：その案へ
  })();

  function token() { return localStorage.getItem(KEY); }
  function api(path, body) {
    var o = { method: body ? 'POST' : 'GET', headers: {} };
    var t = token();
    if (t) o.headers.authorization = 'Bearer ' + t;
    if (body) { o.headers['content-type'] = 'application/json'; o.body = JSON.stringify(body); }
    return fetch(API + path, o).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (d) {
        if (r.status === 401 && t) localStorage.removeItem(KEY);
        if (!r.ok) throw new Error(d.error || 'うまくいきませんでした。');
        return d;
      });
    });
  }
  function login() {
    sessionStorage.setItem('iken_view', view);
    location.href = API + '/auth/login?back=' + encodeURIComponent(location.origin + location.pathname + location.search);
  }

  // ───────── 小さな道具 ─────────
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function svg(html) { var s = el('span'); s.innerHTML = html; return s.firstChild; }
  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || root).querySelectorAll(s)); };
  var tt;
  function toast(msg, err) {
    var host = $('.ik-sheet[open]') || document.body;
    var t = document.querySelector('.ik-toast') || el('div', 'ik-toast');
    host.appendChild(t);
    t.setAttribute('role', 'status');
    t.textContent = msg;
    t.classList.toggle('err', !!err);
    t.classList.add('show');
    clearTimeout(tt);
    tt = setTimeout(function () { t.classList.remove('show'); }, 3200);
  }
  function ago(sec) {
    var d = Math.max(0, Date.now() / 1000 - sec);
    if (d < 60) return 'いま';
    if (d < 3600) return Math.floor(d / 60) + '分前';
    if (d < 86400) return Math.floor(d / 3600) + '時間前';
    return Math.floor(d / 86400) + '日前';
  }
  function avatar(by, small) {
    var a = el('span', 'ik-av' + (small ? ' sm' : '') + (by && by.anon && !by.avatar ? ' anon' : ''));
    if (by && by.avatar) a.style.backgroundImage = 'url("' + by.avatar.replace(/"/g, '') + '")';
    else if (by && by.anon) a.innerHTML = ICON.flame;
    else a.textContent = (by && by.name ? Array.from(by.name)[0] : '？');
    a.setAttribute('aria-hidden', 'true');
    return a;
  }
  function who(by) { return by.name + (by.anon && by.name !== '名なしの灯り' ? '（名を伏せて）' : ''); }
  function tween(node, to, digits) {
    if (!node) return;
    var from = parseFloat(node.getAttribute('data-v') || '0');
    node.setAttribute('data-v', to);
    if (RM || from === to) { node.textContent = to.toFixed(digits); return; }
    var t0 = performance.now(), dur = 800;
    (function step(t) {
      var k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      node.textContent = (from + (to - from) * e).toFixed(digits);
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }
  /** 押したところから火の粉が舞い上がる（広場と同じ）。 */
  function rise(node, n) {
    if (RM || !document.body.animate || !node) return;
    var r = node.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
    for (var i = 0; i < (n || 10); i++) {
      var e = document.body.appendChild(el('i', 'ik-rise'));
      var dx = (Math.random() - 0.5) * 70, dy = -50 - Math.random() * 70, s = 0.6 + Math.random() * 0.9;
      e.animate([
        { transform: 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')', opacity: 1 },
        { transform: 'translate(' + (x + dx * 0.6) + 'px,' + (y + dy * 0.7) + 'px) scale(' + s * 0.9 + ')', opacity: 0.9, offset: 0.55 },
        { transform: 'translate(' + (x + dx) + 'px,' + (y + dy) + 'px) scale(.2)', opacity: 0 },
      ], { duration: 650 + Math.random() * 450, easing: 'cubic-bezier(.16,1,.3,1)' }).onfinish = drop(e);
    }
  }
  function drop(node) { return function () { if (node.parentNode) node.parentNode.removeChild(node); }; }
  function sparks(btn, n) {
    rise(btn, n);
    if (RM) return;
    n = n || 8;
    for (var i = 0; i < n; i++) {
      var s = el('i', 'ik-spark'), a = (Math.PI * 2 * i) / n + Math.random() * .4, r = 20 + Math.random() * 16;
      s.style.setProperty('--x', Math.cos(a) * r + 'px');
      s.style.setProperty('--y', Math.sin(a) * r + 'px');
      btn.appendChild(s);
      setTimeout(s.remove.bind(s), 800);
    }
  }
  function pop(node, cls) { node.classList.remove(cls); void node.offsetWidth; node.classList.add(cls); }

  // ───────── 絵（線の絵。色は文字の色） ─────────
  function line(d) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>'; }
  var ICON = {
    lantern: line('M9 3h6M12 3v2M7 5h10l-1 13H8zM9 21h6M12 18v3M12 9c1.6 1.9 2.1 3.1 2.1 4.1a2.1 2.1 0 0 1-4.2 0c0-1 .5-2.2 2.1-4.1z'),
    moon: line('M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z'),
    spark: line('M12 3l2 6.5L20.5 12 14 14l-2 7-2-7-6.5-2L10 9.5zM19 3v3M17.5 4.5h3'),
    fish: line('M3 12c3-4 7-5.5 11-4.5 2.2.6 4 2 6 4.5-2 2.5-3.8 3.9-6 4.5-4 1-8-.5-11-4.5zM20 12l1.5-3v6zM14.5 11h.01'),
    crest: line('M12 2.5l8 3.5v6c0 5-3.5 8-8 9.5-4.5-1.5-8-4.5-8-9.5V6zM12 7.5l1.4 2.9 3.1.4-2.3 2.1.6 3.1-2.8-1.6-2.8 1.6.6-3.1-2.3-2.1 3.1-.4z'),
    medal: line('M8 2.5l4 6 4-6M12 21.5a6 6 0 1 0 0-12 6 6 0 0 0 0 12zM12 12.5v6M9.5 15.5h5'),
    house: line('M3 11l9-7.5 9 7.5M5.5 9.5V20h13V9.5M10 20v-5h4v5'),
    coin: line('M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM9.5 9.5h5v5h-5z'),
    shop: line('M3.5 9l2-5h13l2 5M3.5 9h17v1.5a2.8 2.8 0 0 1-5.6 0 2.8 2.8 0 0 1-5.8 0 2.8 2.8 0 0 1-5.6 0zM5 13v8h14v-8M10 21v-5h4v5'),
    fire: line('M12 21.5c3.9 0 6.5-2.8 6.5-6.5 0-3-1.8-5-3-6.8-.8 1.8-1.8 2.8-2.8 2.8 0-3-1-5.8-3.7-8.5 0 4-4.5 6.8-4.5 12 0 4 3.2 7 7.5 7z'),
    sword: line('M14.5 3.5H20.5V9.5L10 20 4 14zM5.5 15.5l3 3M2.5 21.5l3-3'),
    stairs: line('M3 5h5v4h4v4h4v4h5M3 5v14h18'),
    dice: line('M5 3.5h14A1.5 1.5 0 0 1 20.5 5v14a1.5 1.5 0 0 1-1.5 1.5H5A1.5 1.5 0 0 1 3.5 19V5A1.5 1.5 0 0 1 5 3.5zM8.5 8.5h.01M15.5 15.5h.01M12 12h.01M15.5 8.5h.01M8.5 15.5h.01'),
    calendar: line('M4 5.5h16V21H4zM4 10h16M8.5 3v4M15.5 3v4M8 14h2M12 14h2M8 17h2'),
    cycle: line('M20 11a8 8 0 0 0-14.3-4.6M4 3.5v4h4M4 13a8 8 0 0 0 14.3 4.6M20 20.5v-4h-4'),
    path: line('M7 21c0-4 3-5 5-7s3-4 1-7M8 6.5h.01M5 10h.01M17 4h.01M18 17.5h.01M15 20.5h.01'),
    menu: line('M4 6h16M4 12h16M4 18h10'),
    box: line('M3.5 7.5L12 3.5l8.5 4v9L12 20.5l-8.5-4zM3.5 7.5L12 11.5l8.5-4M12 11.5v9'),
    chat: line('M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12zM8.5 12h.01M12 12h.01M15.5 12h.01'),
    book: line('M4 4.5h6a2 2 0 0 1 2 2V20a2 2 0 0 0-2-2H4zM20 4.5h-6a2 2 0 0 0-2 2V20a2 2 0 0 1 2-2h6z'),
    dots: line('M5 12h.01M12 12h.01M19 12h.01M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18z'),
    star: line('M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z'),
    quill: line('M20 4c-6 0-11 4-13 11l-2 5 5-2c7-2 10-8 10-14zM7 15c2-1 5-3 7-6M4 20.5h16'),
    lamps: line('M5 7h5l-.6 8H5.6zM6.5 5h2M7.5 15v3M14 4h5l-.6 8h-3.8zM15.5 2.5h2M16.5 12v3M4 21h16'),
    flame: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 22c3.9 0 6.5-2.7 6.5-6.3 0-2.9-1.7-4.9-2.9-6.6-.7 1.7-1.7 2.6-2.7 2.6 0-2.9-1-5.6-3.6-8.2 0 3.9-4.3 6.6-4.3 11.6C5 18.8 8.1 22 12 22z"/></svg>',
    agree: line('M7 11v9H4v-9zM7 11l4-7c1.5 0 2.5 1 2.5 2.5L13 10h5.5a2 2 0 0 1 2 2.3l-1.2 6A2 2 0 0 1 17.3 20H7'),
  };
  var STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.5 1.3 6.6L12 17.2l-5.9 3.3 1.3-6.6L2.5 9.4l6.6-.8z"/></svg>';
  var LAMP = '<svg viewBox="0 0 32 32" aria-hidden="true"><defs><radialGradient id="ikG"><stop offset="0" stop-color="#FFD98A" stop-opacity=".55"/><stop offset="1" stop-color="#FFD98A" stop-opacity="0"/></radialGradient></defs>'
    + '<circle class="gl" cx="16" cy="18" r="15" fill="url(#ikG)"/><path d="M12 4h8v3h-8z" fill="currentColor"/><path d="M9 8h14l-1 16H10z" fill="none" stroke="currentColor" stroke-width="2"/>'
    + '<path class="fl" d="M16 11c2.5 3 3.5 5.5 3.5 7.5a3.5 3.5 0 0 1-7 0c0-2 1-4.5 3.5-7.5z"/><path d="M8 25h16v3H8z" fill="currentColor"/></svg>';
  var DISCORD = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.3 4.4A19.8 19.8 0 0 0 15.4 3l-.6 1.3a18.4 18.4 0 0 0-5.6 0L8.6 3a19.7 19.7 0 0 0-4.9 1.4C.6 9 -.3 13.6.1 18.1A19.9 19.9 0 0 0 6.2 21l1.3-2.1c-.7-.3-1.4-.6-2-1l.5-.4a14.2 14.2 0 0 0 12 0l.5.4c-.6.4-1.3.7-2 1l1.3 2.1a19.8 19.8 0 0 0 6.1-3c.5-5.2-.9-9.8-3.6-13.7zM8.5 15.4c-1.2 0-2.2-1.1-2.2-2.4s1-2.4 2.2-2.4 2.2 1.1 2.2 2.4-1 2.4-2.2 2.4zm7 0c-1.2 0-2.2-1.1-2.2-2.4s1-2.4 2.2-2.4 2.2 1.1 2.2 2.4-1 2.4-2.2 2.4z"/></svg>';

  function discordBtn() {
    var b = el('button', 'ik-discord');
    b.type = 'button';
    b.innerHTML = DISCORD;
    b.appendChild(el('span', null, 'Discord でログイン'));
    b.setAttribute('aria-label', 'Discord でログイン');
    b.onclick = login;
    return b;
  }

  /** 「名前を出さない」のつまみ。前に選んだものを覚えておく。 */
  function anonSwitch() {
    var l = el('label', 'ik-anon');
    var i = el('input'); i.type = 'checkbox'; i.name = 'anon';
    i.checked = localStorage.getItem(ANON_KEY) === '1';
    i.onchange = function () { localStorage.setItem(ANON_KEY, i.checked ? '1' : '0'); $$('.ik-anon input').forEach(function (x) { x.checked = i.checked; }); };
    l.appendChild(i);
    l.appendChild(el('span', 'ik-sw'));
    var t = el('span'); t.appendChild(document.createTextNode('名前を出さない'));
    t.appendChild(el('small', null, 'ほかの人には「名なしの灯り」。運営だけは分かります'));
    l.appendChild(t);
    return l;
  }

  // ───────── 場所（3つ）を切りかえる ─────────
  function setView(v, o) {
    o = o || {};
    if (VIEWS.indexOf(v) < 0) v = 'feat';
    var changed = v !== view || o.first;
    view = v;
    $$('.ik-seg button').forEach(function (b) { b.setAttribute('aria-current', b.getAttribute('data-view') === v ? 'true' : 'false'); });
    $$('.ik-panel').forEach(function (p) {
      var on = p.getAttribute('data-view') === v;
      if (on && p.hidden) { p.hidden = false; if (!RM) pop(p, 'enter'); pop(p, 'kindle'); }
      else if (!on) p.hidden = true;
    });
    if (changed && !o.first) history.replaceState(null, '', location.pathname + location.search + '#' + v);
    if (o.scroll) {
      var panel = $('#p-' + v);
      if (o.force || panel.getBoundingClientRect().top < 90) {
        panel.scrollIntoView({behavior: 'instant', block: 'start'});
      }
    }
    if (v === 'feat') revealFeats();
  }
  function setupTabs() {
    $$('.ik-seg button').forEach(function (b) {
      b.addEventListener('click', function () { setView(b.dataset.view, {scroll: true}); });
    });
    addEventListener('hashchange', function () {
      var v = location.hash.slice(1);
      if (VIEWS.indexOf(v) >= 0 && v !== view) setView(v, { scroll: true });
      else if (/^idea\/\d+$/.test(v)) focusIdea(Number(v.slice(5)));
    });
  }

  function chips(group, cur, on) {
    $$('.ik-chips[data-group="' + group + '"] button').forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-v') === cur ? 'true' : 'false');
      b.onclick = function () { on(b.getAttribute('data-v')); chips(group, b.getAttribute('data-v'), on); };
    });
  }

  // ───────── 描く ─────────
  function render() {
    renderStats();
    renderCamp();
    renderWho();
    renderFeats();
    renderIdeas();
    if (sheet.id) renderSheetTop();
    root.dispatchEvent(new Event('iken:state'));
  }

  // ───────── 期限つきの募集（受け取り役 1.5.0〜。topics.json の campaigns） ─────────
  var COUNT = { voice: 'いまの機能への声', idea: '案', vote: '運営からの問いへの答え' };
  function md(t) { var d = new Date((t + 9 * 3600) * 1000); return (d.getUTCMonth() + 1) + '/' + d.getUTCDate(); }
  function left(sec) {
    if (sec <= 0) return '0:00:00';
    var d = Math.floor(sec / 86400), h = Math.floor(sec % 86400 / 3600), m = Math.floor(sec % 3600 / 60), s = Math.floor(sec % 60);
    var p = function (n) { return (n < 10 ? '0' : '') + n; };
    return (d ? d + '日 ' : '') + p(h) + ':' + p(m) + ':' + p(s);
  }
  var campTimer = null;
  function renderCamp() {
    var box = $('.ik-camp'), c = S && S.campaign;
    if (campTimer) { clearInterval(campTimer); campTimer = null; }
    if (!c) { box.hidden = true; box.textContent = ''; return; }
    box.hidden = false;
    box.textContent = '';
    box.setAttribute('data-phase', c.phase);
    box.appendChild(el('span', 'ik-camp-ring'));
    var l = el('div', 'ik-camp-l');
    l.appendChild(el('p', 'ik-camp-k dot', (c.phase === 'soon' ? 'まもなく ・ ' : c.phase === 'open' ? '期限つきの募集 ・ ' : 'しめきりました ・ ') + md(c.from) + '〜' + md(c.to)));
    l.appendChild(el('h2', 'disp', c.name));
    if (c.lead) l.appendChild(el('p', 'ik-camp-lead', c.lead));
    var gift = el('div', 'ik-camp-gift');
    if (c.coins) gift.appendChild(el('b', null, '灯銭 ' + c.coins));
    if (c.title) gift.appendChild(el('b', null, '称号「' + c.title + '」'));
    gift.appendChild(el('span', null, '答えた人みんなに'));
    if (c.coins || c.title) l.appendChild(gift);
    var what = c.count.map(function (k) { return COUNT[k]; }).join('・');
    if (c.feats && c.feats.length) what = c.feats.map(function (f) { return '「' + f.title + '」'; }).join('') + 'への声' + (c.count.indexOf('idea') >= 0 ? '・案' : '');
    l.appendChild(el('p', 'ik-camp-how', what + 'を ' + c.need + ' つ' + (c.need > 1 ? '以上' : '') + '出すと受け取れます' + (c.minChars ? '（' + c.minChars + '字以上）' : '') + '。お礼は締め切りのあと ' + md(c.payAt) + ' ごろ、ゲームで届きます。'));
    box.appendChild(l);
    var r = el('div', 'ik-camp-r');
    var cd = el('div', 'ik-camp-cd');
    var cdl = el('i', null, c.phase === 'soon' ? 'はじまりまで' : c.phase === 'open' ? 'のこり' : '');
    var cdb = el('b', 'dot', '');
    cd.appendChild(cdl); cd.appendChild(cdb);
    var tick = function () {
      var now = Date.now() / 1000;
      if (c.phase === 'soon') cdb.textContent = left(c.from - now);
      else if (c.phase === 'open') cdb.textContent = left(c.to - now);
      else cdb.textContent = c.phase === 'paying' ? md(c.payAt) + ' ごろ届く' : '配りました';
    };
    tick();
    if (c.phase === 'soon' || c.phase === 'open') campTimer = setInterval(tick, 1000);
    r.appendChild(cd);
    var me = el('p', 'ik-camp-me');
    if (!S.me) me.textContent = c.phase === 'open' ? 'Discord でログインすると、答えた数が出ます。' : '';
    else if (c.phase === 'soon') me.textContent = md(c.from) + ' から数えます。';
    else if (c.got) { me.classList.add('ok'); me.textContent = c.phase === 'paid' ? '✔ 届きました。ありがとう！' : '✔ あなたも受け取ります。'; }
    else if (c.have >= c.need) { me.classList.add('ok'); me.textContent = '✔ 受け取れます（' + md(c.payAt) + ' ごろ届きます）'; }
    else if (c.phase === 'open') me.textContent = 'いま ' + c.have + ' / ' + c.need + ' ・ あと ' + (c.need - c.have) + ' つ';
    else me.textContent = '今回は受け取りがありません。また次の募集で。';
    if (me.textContent) r.appendChild(me);
    if (S.me && c.linked === false && (c.coins || c.title) && c.phase !== 'paid') r.appendChild(el('p', 'ik-camp-link', 'ゲームで /link を打って Discord とつなぐと、お礼が届きます。'));
    if (c.phase === 'open') {
      var go = el('div', 'ik-camp-go');
      if (!S.me) go.appendChild(discordBtn());
      else {
        if (c.count.indexOf('voice') >= 0) {
          var a = el('button', 'ik-go', c.feats && c.feats.length === 1 ? '「' + c.feats[0].title + '」に声を書く' : '声を書く');
          a.type = 'button';
          a.onclick = function () { if (c.feats && c.feats.length === 1) { setView('feat', { scroll: true, force: true }); openSheet(c.feats[0].id); } else setView('feat', { scroll: true, force: true, focus: true }); };
          go.appendChild(a);
        }
        if (c.count.indexOf('idea') >= 0) {
          var b = el('button', 'ik-ghost', '案を出す');
          b.type = 'button';
          b.onclick = function () { setView('new', { scroll: true, force: true, focus: true }); };
          go.appendChild(b);
        }
        if (c.count.indexOf('vote') >= 0) {
          var v = el('a', 'ik-ghost', '問いに答える');
          v.href = 'hiroba.html#toi';
          go.appendChild(v);
        }
      }
      r.appendChild(go);
    }
    box.appendChild(r);
  }

  function shownIdeas() { return S.ideas.filter(function (i) { return !i.hidden; }); }

  function renderStats() {
    var $d = function (s) { return document.querySelector(s); }; // 数は上の夜空（#iken の外）にもある
    tween($d('[data-k="people"]'), S.people, 0);
    tween($d('[data-k="voices"]'), S.voices, 0);
    tween($d('[data-k="ideas"]'), shownIdeas().length, 0);
  }

  function renderWho() {
    var w = $('.ik-who');
    w.textContent = '';
    if (S.me) {
      w.appendChild(avatar(S.me, true));
      w.appendChild(el('b', null, S.me.name));
      if (S.me.admin) w.appendChild(el('span', 'ik-tag', '運営'));
      var out = el('button', 'ik-ghost');
      out.type = 'button';
      out.innerHTML = line('M15 4h4v16h-4M10 8l-4 4 4 4M6 12h10');
      out.appendChild(el('span', null, 'ログアウト'));
      out.setAttribute('aria-label', 'ログアウト');
      out.onclick = function () { localStorage.removeItem(KEY); sessionStorage.removeItem('iken_draft'); sessionStorage.removeItem('fg_draft'); location.reload(); };
      w.appendChild(out);
    } else if (!S.closed) {
      w.appendChild(discordBtn());
    }
  }

  // いまの機能
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); showFeat(e.target); } });
  }, { rootMargin: '0px 0px -8% 0px' }) : null;

  function showFeat(c) {
    if (c.classList.contains('in')) return;
    var delay = RM ? 0 : (+c.getAttribute('data-k') % 3) * 70;
    setTimeout(function () { c.classList.add('in'); paintDist(c, c._f, true); }, delay);
  }
  function revealFeats() {
    $$('.ik-feat').forEach(function (c) { if (!c.classList.contains('in')) { if (io && !RM) io.observe(c); else showFeat(c); } });
  }

  function sortFeats(list) {
    var base = S.features.map(function (f) { return f.id; });
    var tot = vtot;
    return list.slice().sort(function (a, b) {
      if (fsort === 'avg') return (b.count > 0) - (a.count > 0) || b.avg - a.avg || b.count - a.count || base.indexOf(a.id) - base.indexOf(b.id);
      if (fsort === 'voices') return tot(b) - tot(a) || b.count - a.count || base.indexOf(a.id) - base.indexOf(b.id);
      if (fsort === 'done') return (b.voices.done || 0) - (a.voices.done || 0) || tot(b) - tot(a) || base.indexOf(a.id) - base.indexOf(b.id);
      if (fsort === 'count') return b.count - a.count || b.avg - a.avg || base.indexOf(a.id) - base.indexOf(b.id);
      return base.indexOf(a.id) - base.indexOf(b.id);
    });
  }

  function filterFeats() {
    if (!S) return;
    var term = $('#ik-find').value.normalize('NFKC').toLowerCase().trim();
    var found = 0;
    $$('.ik-feat').forEach(function (c) {
      c.hidden = !(c._f.title + ' ' + c._f.desc).normalize('NFKC').toLowerCase().includes(term);
      if (!c.hidden) found++;
    });
    $('.pl-none').hidden = !!found;
    revealFeats();
  }
  function renderFeats() {
    var grid = $('.ik-fgrid');
    var w = $('.ik-wait'); if (w) w.remove();
    // 並べかえの前の位置（なめらかに動かす）
    var before = {};
    $$('.ik-feat', grid).forEach(function (c) { before[c.getAttribute('data-id')] = c.getBoundingClientRect(); });
    sortFeats(S.features).forEach(function (f, k) {
      var c = grid.querySelector('.ik-feat[data-id="' + f.id + '"]');
      if (!c) { c = featCard(f); c.setAttribute('data-k', k); }
      c._f = f;
      grid.appendChild(c);
      updateFeat(c, f);
    });
    if (!RM) $$('.ik-feat', grid).forEach(function (c) {
      var b = before[c.getAttribute('data-id')];
      if (!b || !c.classList.contains('in')) return;
      var a = c.getBoundingClientRect(), dx = b.left - a.left, dy = b.top - a.top;
      if (!dx && !dy) return;
      c.style.transition = 'none';
      c.style.transform = 'translate(' + dx + 'px,' + dy + 'px)';
      requestAnimationFrame(function () { requestAnimationFrame(function () { c.style.transition = ''; c.style.transform = ''; }); });
    });
    filterFeats();
  }

  function distBlock() {
    var d = el('div', 'ik-dist');
    for (var n = 5; n >= 1; n--) {
      var r = el('div', 'ik-row'); r.setAttribute('data-n', n);
      r.appendChild(el('span', null, '★' + n));
      var b = el('div', 'ik-bar5'); b.appendChild(el('i')); r.appendChild(b);
      r.appendChild(el('span', null, '–'));
      d.appendChild(r);
    }
    return d;
  }
  // 札の中は1本の帯（★5→★1 の割合を左から）。くわしい画面は5本のまま
  function paintDist(host, f, animate) {
    var rows = $$('.ik-row', host), max = Math.max.apply(null, f.dist);
    rows.forEach(function (r, i) {
      var n = 5 - i, c = f.dist[n - 1], pct = f.count ? Math.round(c / f.count * 100) : 0;
      r.lastChild.textContent = f.count ? pct + '%' : '–';
      r.classList.toggle('top', f.count > 0 && c === max);
      var bar = r.querySelector('i');
      var v = f.count ? c / f.count : 0;
      if (v > 0) bar.removeAttribute('data-z'); else bar.setAttribute('data-z', '');
      var go = function () { bar.style.transform = 'translateX(' + (v * 100 - 100) + '%)'; };
      if (animate && !RM) setTimeout(go, 80 + i * 70); else go();
    });
  }

  function starsBlock(f) {
    var st = el('div', 'ik-stars');
    st.setAttribute('role', 'radiogroup');
    st.setAttribute('aria-label', f.title + 'の★');
    for (var n = 1; n <= 5; n++) {
      (function (n) {
        var b = el('button', 'ik-star');
        b.type = 'button';
        b.innerHTML = STAR;
        b.setAttribute('aria-label', '★' + n);
        b.setAttribute('role', 'radio');
        b.onmouseenter = function () { hover(st, n); };
        b.onfocus = function () { hover(st, n); };
        b.onblur = function () { hover(st, 0); };
        b.onclick = function () { vote(f.id, n, b); };
        st.appendChild(b);
      })(n);
    }
    st.onkeydown = function (e) {
      var dir = {ArrowLeft:-1, ArrowUp:-1, ArrowRight:1, ArrowDown:1}[e.key];
      if (!dir) return;
      e.preventDefault();
      var i = Array.prototype.indexOf.call(st.children, e.target);
      st.children[(i + 5 + dir) % 5].focus();
    };
    st.onmouseleave = function () { hover(st, 0); };
    return st;
  }
  function hover(st, n) { $$('.ik-star', st).forEach(function (b, i) { b.classList.toggle('hover', i < n); }); }
  function paintStars(host, mine) {
    $$('.ik-star', host).forEach(function (b, i) {
      b.classList.toggle('on', i < mine);
      b.setAttribute('aria-checked', i + 1 === mine ? 'true' : 'false');
      b.disabled = !!S.closed;
    });
  }

  function featCard(f) {
    var c = el('article', 'ik-feat');
    c.setAttribute('data-id', f.id);
    var h = el('div', 'ik-fh');
    var ic = el('span', 'ik-fic'); ic.innerHTML = ICON[f.icon] || ICON.dots; h.appendChild(ic);
    var t = el('div', 'ik-ft'); t.appendChild(el('h3', null, f.title)); t.appendChild(el('p', null, f.desc)); h.appendChild(t);
    var sc = el('div', 'ik-score'); sc.appendChild(el('b', null, '–')); sc.appendChild(el('small', null, '')); h.appendChild(sc);
    c.appendChild(h);

    var r = el('div', 'ik-rate');
    r.appendChild(el('small', null, 'あなたの★'));
    r.appendChild(starsBlock(f));
    c.appendChild(r);
    var ft = el('div', 'ik-ffoot');
    var read = el('button', 'ik-open');
    read.type = 'button';
    read.onclick = function () { openSheet(f.id); };
    ft.appendChild(read);
    if (!S.closed) {
      var write = el('button', 'ik-open ik-add', '声を書く');
      write.type = 'button';
      write.onclick = function () { openSheet(f.id, true); };
      ft.appendChild(write);
    }
    c.appendChild(ft);
    return c;
  }

  function updateFeat(c, f) {
    c.classList.toggle('rated', f.mine > 0);
    var b = c.querySelector('.ik-score b');
    if (f.count) { b.classList.remove('none'); tween(b, f.avg, 1); } else { b.classList.add('none'); b.textContent = 'まだ'; b.removeAttribute('data-v'); }
    c.querySelector('.ik-score small').textContent = f.count ? f.count + '人の★' : '★を待っています';
    if (c.classList.contains('in')) paintDist(c, f, false);
    paintStars(c, f.mine);
    var total = vtot(f);
    c.querySelector('.ik-open').textContent = 'みんなの声 ' + total + '件';
    var done = f.voices.done || 0, fx = c.querySelector('.ik-fdone');
    if (done && !fx) { fx = el('button', 'ik-fdone'); fx.type = 'button'; fx.onclick = function () { openSheet(f.id, false, null, 'done'); }; c.querySelector('.ik-ft').appendChild(fx); }
    if (fx) { fx.hidden = !done; fx.textContent = ''; fx.appendChild(el('i')); fx.appendChild(document.createTextNode('声から改善 ' + done + '件')); }
    var add = c.querySelector('.ik-add');
    if (add) add.hidden = !!S.closed;
  }

  function vote(id, n, btn) {
    if (!S.me) { toast('★をつけるには、Discord でログインしてください。', true); return; }
    var f = S.features.find(function (x) { return x.id === id; });
    if (f.pending) return;
    f.pending = true;
    if (f.mine === n) n = 0; // 同じ★をもう一度押すと取り消し
    var prev = f.mine;
    f.mine = n;
    var hosts = $$('[data-id="' + id + '"].ik-feat').concat(sheet.id === id ? [$('.ik-sheet')] : []);
    hosts.forEach(function (h) {
      paintStars(h, n);
      if (n > 0) $$('.ik-star', h).forEach(function (b, i) { if (i < n) setTimeout(function () { pop(b, 'pop'); }, RM ? 0 : i * 55); });
    });
    if (n > 0) sparks(btn, 10);
    api('/api/star', { topic: id, n: n }).then(function (r) {
      f.pending = false; f.count = r.count; f.avg = r.avg; f.dist = r.dist;
      if (prev === 0 && n > 0 && S.people === 0) S.people = 1;
      renderFeats();
      if (sheet.id === id) renderSheetTop();
      toast(n ? f.title + 'に ★' + n + ' をつけました' : '★を取り消しました');
    }).catch(function (e) { f.pending = false; f.mine = prev; hosts.forEach(function (h) { paintStars(h, prev); }); toast(e.message, true); });
  }

  // ───────── 機能のくわしい画面（★の割合と声） ─────────
  function openSheet(id, writing, focus, kind0) {
    var d = $('.ik-sheet');
    voicesCache = [];
    sheet.id = id; sheet.kind = kind0 || 'all'; sheet.write = 'good'; sheet.order = sheet.order || 'pick';
    d.textContent = '';
    var f = S.features.find(function (x) { return x.id === id; });
    var head = el('header', 'ik-sh');
    var ic = el('span', 'ik-fic'); ic.innerHTML = ICON[f.icon] || ICON.dots; head.appendChild(ic);
    var t = el('div'); var h = el('h3', null, f.title); h.id = 'ik-sheet-t'; t.appendChild(h); t.appendChild(el('p', null, f.desc)); head.appendChild(t);
    var x = el('button', 'ik-x', '×'); x.type = 'button'; x.setAttribute('aria-label', '閉じる'); x.onclick = closeSheet; head.appendChild(x);
    d.appendChild(head);
    var body = el('div', 'ik-sb');
    var sum = el('div', 'ik-sum');
    var big = el('div', 'ik-big'); big.appendChild(el('b', null, '–')); big.appendChild(el('small')); sum.appendChild(big);
    sum.appendChild(distBlock());
    var r = el('div', 'ik-rate'); r.appendChild(el('small', null, 'あなたの★')); r.appendChild(starsBlock(f)); sum.appendChild(r);
    var scores = el('details', 'ik-scores');
    scores.append(el('summary'), sum);
    body.appendChild(scores);
    var sec = el('div', 'ik-sec');
    sec.appendChild(el('h4', null, 'みんなの声'));
    var ch = el('div', 'ik-chips'); ch.setAttribute('role', 'group'); ch.setAttribute('aria-label', '声の種類');
    [['all', 'すべて'], ['good', KIND.good], ['bad', KIND.bad], ['wish', KIND.wish], ['done', '改善した']].forEach(function (k) {
      var b = el('button', k[0]); b.type = 'button'; b.setAttribute('data-v', k[0]); b.textContent = k[1];
      b.appendChild(el('i')); b.setAttribute('aria-pressed', k[0] === sheet.kind ? 'true' : 'false');
      b.onclick = function () { sheet.kind = k[0]; $$('button', ch).forEach(function (y) { y.setAttribute('aria-pressed', y === b ? 'true' : 'false'); }); filterVoices(); };
      ch.appendChild(b);
    });
    sec.appendChild(ch);
    var ord = el('select', 'ik-vorder'); ord.setAttribute('aria-label', '声の並べ方');
    [['pick', 'おすすめ順'], ['new', '新しい順'], ['done', '改善した順']].forEach(function (x) { var o = el('option', null, x[1]); o.value = x[0]; if (sheet.order === x[0]) o.selected = true; ord.appendChild(o); });
    ord.onchange = function () { sheet.order = ord.value; filterVoices(); };
    sec.appendChild(ord);
    body.appendChild(sec);
    body.appendChild(el('div', 'ik-voices'));
    var editor = writeBox(f);
    if (writing) body.prepend(editor);
    else body.appendChild(editor);
    d.appendChild(body);
    renderSheetTop(true);
    loadVoices(focus);
    if (!d.open) { d.showModal ? d.showModal() : d.setAttribute('open', ''); }
    body.scrollTop = 0;
    if (writing) {
      var write = d.querySelector('.ik-write');
      var field = write.querySelector('textarea') || write.querySelector('button');
      if (field) field.focus({preventScroll:true});
      body.scrollTop = write.getBoundingClientRect().top - body.getBoundingClientRect().top - 12;
    }
    d.onclick = function (e) { if (e.target === d) closeSheet(); };
    d.oncancel = function (e) { e.preventDefault(); closeSheet(); };
  }
  function closeSheet() {
    var d = $('.ik-sheet');
    if (!d.open) return;
    sheet.id = null;
    if (location.hash.indexOf('#voice/') === 0) history.replaceState(null, '', '#feat');
    if (RM) { d.close(); return; }
    d.classList.add('closing');
    setTimeout(function () { d.classList.remove('closing'); d.close(); }, 280);
  }
  function renderSheetTop(first) {
    var d = $('.ik-sheet'), f = S.features.find(function (x) { return x.id === sheet.id; });
    if (!f) return;
    d.querySelector('.ik-scores summary').textContent = f.count ?
      '★ ' + Number(f.avg).toFixed(1) + '　' + f.count + '人の評価を見る' : '星で評価する';
    var b = d.querySelector('.ik-big b');
    if (f.count) { b.classList.remove('none'); tween(b, f.avg, 1); } else { b.classList.add('none'); b.textContent = 'まだ'; b.removeAttribute('data-v'); }
    d.querySelector('.ik-big small').textContent = f.count ? f.count + '人がつけた★の平均' : 'まだ★がありません';
    paintDist(d.querySelector('.ik-sum'), f, !!first);
    paintStars(d, f.mine);
    var tot = vtot(f);
    $$('.ik-sec .ik-chips button', d).forEach(function (y) { var k = y.getAttribute('data-v'); y.querySelector('i').textContent = k === 'all' ? tot : (f.voices[k] || 0); });
    if (voicesCache.length) chipCounts();
  }

  var voicesCache = [], replyDrafts = new Map(), voiceLoad = 0;
  function loadVoices(focus) {
    var id = sheet.id, box = $('.ik-sheet .ik-voices'), ticket = ++voiceLoad;
    if (!id || !box) return;
    box.replaceChildren(el('p', 'ik-none', '読みこみ中…'));
    api('/api/comments?target=' + encodeURIComponent('feat:' + id) + (focus ? '&focus=' + focus : '')).then(function (r) {
      if (sheet.id !== id || ticket !== voiceLoad || !box.isConnected) return;
      voicesCache = r.comments.slice().sort(function (a, b) {
        return (b.pinnedAt || 0) - (a.pinnedAt || 0) || b.agrees - a.agrees || b.at - a.at;
      });
      sheet.focus = focus;
      chipCounts();
      filterVoices();
      sheet.focus = null;
      if (focus) {
        var card = box.querySelector('[data-voice="' + focus + '"]');
        if (!card) { toast('この声は現在表示できません。', true); return; }
        if (card.querySelector('.ik-respond')) card.querySelector('.ik-respond').focus({preventScroll:true});
        if (card.querySelector('.ik-show-replies')) card.querySelector('.ik-show-replies').click();
        card.scrollIntoView({block:'start', behavior:'instant'});
      }
    }).catch(function (e) {
      if (ticket !== voiceLoad) return;
      box.replaceChildren(el('p', 'ik-none', e.message), action('ik-retry', '読み直す', function () { loadVoices(focus); }));
    });
  }

  function action(cls, text, click) {
    var b = el('button', cls, text);
    b.type = 'button';
    b.onclick = click;
    return b;
  }

  function authorLine(c, staff) {
    var line = el('div', 'ik-author');
    line.append(avatar(c.by, true), el('b', null, who(c.by)));
    if (staff) line.appendChild(el('span', 'ik-staff', '運営'));
    if (c.hidden) line.appendChild(el('span', 'ik-muted', '非表示'));
    line.appendChild(el('small', null, ago(c.at)));
    return line;
  }

  function chipCounts() {
    var n = { all: voicesCache.length, good: 0, bad: 0, wish: 0, done: 0 };
    voicesCache.forEach(function (c) { if (n[c.kind] != null) n[c.kind]++; if (c.state === 'done') n.done++; });
    $$('.ik-sheet .ik-sec .ik-chips button').forEach(function (y) { var k = y.getAttribute('data-v'); if (n[k] != null) y.querySelector('i').textContent = n[k]; });
  }

  function filterVoices() {
    var box = $('.ik-sheet .ik-voices');
    box.textContent = '';
    var src = voicesCache.slice();
    if (sheet.order === 'new') src.sort(function (a, b) { return b.at - a.at; });
    var fixed = src.filter(function (c) { return c.state === 'done' && (sheet.kind === 'all' || sheet.kind === 'done' || c.kind === sheet.kind); });
    if (sheet.order === 'done') fixed.sort(function (a, b) { return (b.state_at || b.reply_at || 0) - (a.state_at || a.reply_at || 0); });
    var list = sheet.kind === 'done' ? [] : src.filter(function (c) {
      if (c.state === 'done') return false;
      return sheet.kind === 'all' || c.kind === sheet.kind;
    });
    var showFixed = true; // 種類で選んだときも、その種類の改善した声を上に出す（改善しても声の数に入る）
    if (showFixed && fixed.length) box.appendChild(fixedGroup(fixed, sheet.kind === 'done' || sheet.order === 'done'));
    if (!list.length && !(showFixed && fixed.length)) { box.appendChild(el('p', 'ik-none', sheet.kind === 'all' ? 'まだ声はありません。最初の声をどうぞ。' : sheet.kind === 'done' ? '改善した声は、まだありません。' : 'この種類の声は、まだありません。')); return; }
    if (showFixed && fixed.length && list.length) box.appendChild(el('h5', 'ik-vlist-h', 'みんなの声'));
    list.forEach(function (c, i) { box.appendChild(voiceCard(c, i)); });
  }

  // 改善した声の枠：困った所（前）→ 改善しました（あと）
  function fixedGroup(fixed, all) {
    var g = el('section', 'ik-fixg');
    var h = el('h5', 'ik-fixg-h');
    h.append(el('span', null, '改善したこと'), el('em', null, String(fixed.length)));
    g.appendChild(h);
    var max = all ? fixed.length : 2;
    var fi = sheet.focus ? fixed.findIndex(function (c) { return String(c.id) === String(sheet.focus); }) : -1;
    if (fi >= max) max = fi + 1;
    var wrap = el('div', 'ik-fixg-l');
    fixed.slice(0, max).forEach(function (c, i) { wrap.appendChild(voiceCard(c, i)); });
    g.appendChild(wrap);
    if (fixed.length > max) {
      var more = action('ik-fixg-more', 'ほかに ' + (fixed.length - max) + ' 件', function () {
        fixed.slice(max).forEach(function (c, i) { wrap.appendChild(voiceCard(c, i)); });
        more.remove();
      });
      g.appendChild(more);
    }
    return g;
  }

  function voiceCard(c, i) {
      var v = el('article', 'ik-voice ' + (c.kind || '') + (c.hidden ? ' hid' : '') + (c.state ? ' st-' + c.state : '') + (c.pinnedAt ? ' pinned' : ''));
      v.dataset.voice = c.id;
      v.tabIndex = -1;
      v.style.animationDelay = RM ? '0s' : Math.min(i, 5) * 0.035 + 's';
      var hd = el('div', 'ik-vh');
      if (c.pinnedAt) {
        var flag = el('span', 'ik-fixed', '固定');
        flag.prepend(svg(line('M14 3l7 7-2 2-2-1-5 6 1 3-9-9 3 1 6-5-1-2zM8 16l-5 5')));
        hd.appendChild(flag);
      }
      hd.appendChild(el('span', 'ik-vk', KIND[c.kind] || '声'));
      if (c.state === 'done') {
        // 改善した声：印と日時 → もとの声（引用・控えめ）→ 運営の言葉（主役）
        v.classList.add('ik-fx');
        var top = el('div', 'ik-fx-top');
        var pill = el('span', 'ik-fx-pill');
        pill.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>';
        pill.appendChild(document.createTextNode('改善しました'));
        top.appendChild(pill);
        if (c.reply_at) top.appendChild(el('small', null, ago(c.reply_at)));
        var q = el('blockquote', 'ik-fx-q');
        q.append(el('p', null, c.body), el('cite', null, who(c.by) + '・' + (KIND[c.kind] || '声')));
        v.append(top, q, el('p', 'ik-fx-r', c.reply || 'この声をもとに、改善しました。'));
      } else {
      if (c.state) hd.appendChild(el('span', 'ik-vs ' + c.state, VST[c.state]));
      v.append(hd, authorLine(c, c.staff), el('p', 't', c.body));
      }
      if (c.reply && c.state !== 'done') {
        var rp = el('aside', 'ik-reply'), title = el('b', null, '運営からの返事');
        title.prepend(svg(ICON.lantern));
        rp.appendChild(title);
        if (c.reply_at) rp.appendChild(el('small', null, ago(c.reply_at)));
        rp.appendChild(el('p', null, c.reply));
        v.appendChild(rp);
      }
      var m = el('div', 'ik-vm');
      var ag = el('button', 'ik-agree' + (c.agreed ? ' on' : ''));
      ag.type = 'button';
      ag.innerHTML = ICON.agree;
      var n = el('span', null, 'わかる ' + c.agrees); ag.appendChild(n);
      ag.setAttribute('aria-pressed', c.agreed ? 'true' : 'false');
      ag.onclick = function () {
        if (!S.me) { toast('「わかる」を押すには、Discord でログインしてください。', true); return; }
        var on = !c.agreed;
        c.agreed = on; c.agrees += on ? 1 : -1;
        ag.classList.toggle('on', on); ag.setAttribute('aria-pressed', on ? 'true' : 'false'); n.textContent = 'わかる ' + c.agrees;
        if (on && !RM) { var p = el('span', 'ik-plus', '+1'); ag.appendChild(p); setTimeout(p.remove.bind(p), 850); }
        ag.disabled = true;
        api('/api/agree', { comment: c.id, on: on }).then(function (r) { c.agrees = r.agrees; n.textContent = 'わかる ' + r.agrees; })
          .catch(function (e) { toast(e.message, true); loadVoices(); }).finally(function () { ag.disabled = false; });
      };
      if (!c.hidden) {
        m.appendChild(ag);
        v.appendChild(m);
        // 古い受け取り役を使っている間は未対応のボタンを出さない。
        if (typeof c.replies === 'number') community(v, m, c);
      }
      if (S.me && S.me.admin) {
        var controls = opButtons([
          [c.reply || c.state ? '公式回答を編集' : '公式回答を書く', function () { replyBox(v, c); }],
          [c.hidden ? '戻す' : '非表示', function () { act('/api/hide', { kind: 'comment', id: c.id, hidden: !c.hidden }, function () { load(); loadVoices(); }); }]
        ]);
        if (!c.hidden && typeof c.replies === 'number' && (c.staff || c.reply)) {
          var pin = action('ik-pin', c.pinnedAt ? '固定を解除' : '先頭に固定', function () {
            pin.disabled = true;
            api('/api/comment/pin', {comment:c.id, on:!c.pinnedAt}).then(function () {
              toast(c.pinnedAt ? '固定を解除しました。' : 'この遊びの先頭に固定しました。');
              if (v.isConnected) loadVoices();
            }).catch(function (e) { pin.disabled = false; toast(e.message, true); });
          });
          pin.setAttribute('aria-pressed', String(!!c.pinnedAt));
          controls.insertBefore(pin, controls.lastChild);
        }
        v.appendChild(controls);
      }
      return v;
  }

  // 公式の返事は常に声の直下。会話は開いたときだけ取得する。
  function community(card, actions, c) {
    var group = el('section', 'ik-conversation'), stream = el('div', 'ik-messages');
    var note = el('p', 'ik-thread-note'), pending = false, loaded = false;
    group.id = 'conversation-' + c.id;
    group.hidden = true;
    group.setAttribute('aria-label', 'みんなの返信');
    note.setAttribute('role', 'status');
    var more = action('ik-earlier', '前の返信を読む', function () { read(Number(stream.firstElementChild.dataset.reply)); });
    more.hidden = true;
    var show = action('ik-show-replies', '', function () { toggle(group.hidden); });
    var compose = action('ik-respond', '返信する', function () {
      toggle(true);
      if (!form) makeForm();
      form.hidden = false;
      var field = form.querySelector('textarea,button');
      field.focus({preventScroll:true});
      form.scrollIntoView({block:'nearest', behavior:'instant'});
    });
    function label() {
      show.textContent = group.hidden ? '返信 ' + c.replies + '件' : '閉じる';
      show.setAttribute('aria-label', group.hidden ? '返信' + c.replies + '件を読む' : '返信を閉じる');
      show.hidden = !c.replies && group.hidden;
      show.setAttribute('aria-expanded', String(!group.hidden));
    }
    function toggle(open) {
      group.hidden = !open;
      label();
      if (open && !loaded && c.replies) read();
    }
    label();
    show.setAttribute('aria-controls', group.id);
    compose.setAttribute('aria-controls', group.id);
    compose.prepend(svg(line('M10 6l-7 6 7 6v-4c6 0 9 1 11 5-1-7-4-10-11-10z')));
    actions.appendChild(show);
    if (!S.closed) actions.appendChild(compose);
    group.append(more, stream, note);
    card.appendChild(group);
    function message(r) {
      var item = el('article', 'ik-message' + (r.hidden ? ' hidden-reply' : ''));
      item.dataset.reply = r.id;
      item.append(authorLine(r), el('p', null, r.body));
      if (S.me && S.me.admin) {
        var hide = action('ik-moderate', r.hidden ? '返信を戻す' : '返信を非表示', function () {
          hide.disabled = true;
          api('/api/hide', {kind:'reply', id:r.id, hidden:!r.hidden}).then(function () {
            r.hidden = !r.hidden;
            item.replaceWith(message(r));
            toast(r.hidden ? '返信を非表示にしました。' : '返信を戻しました。');
          }).catch(function (e) { hide.disabled = false; toast(e.message, true); });
        });
        item.appendChild(hide);
      }
      return item;
    }
    function read(before) {
      if (pending) return;
      pending = true;
      more.disabled = true;
      note.textContent = '返信を読み込み中…';
      api('/api/comment/replies?comment=' + c.id + (before ? '&before=' + before : '')).then(function (page) {
        var frag = document.createDocumentFragment();
        page.replies.forEach(function (r) {
          if (!stream.querySelector('[data-reply="' + r.id + '"]')) frag.appendChild(message(r));
        });
        stream.prepend(frag);
        loaded = true;
        more.hidden = !page.more;
        note.textContent = stream.children.length ? '' : '表示できる返信はありません。';
      }).catch(function () {
        note.replaceChildren(action('ik-retry', '返信を読み直す', function () { read(before); }));
      }).finally(function () { pending = false; more.disabled = false; });
    }
    var form;
    function makeForm() {
      form = el('form', 'ik-member-form');
      group.appendChild(form);
      if (!S.me) {
        var loginBtn = discordBtn();
        loginBtn.onclick = function () {
          sessionStorage.setItem('iken_view', 'voice/' + sheet.id + '/' + c.id);
          location.href = API + '/auth/login?back=' + encodeURIComponent(location.origin + location.pathname + location.search);
        };
        form.append(el('p', null, '返信するには灯原の Discord でログインしてください。'), loginBtn);
        return;
      }
      var ta = el('textarea', 'ik-in'), counter = el('small'), head = el('label');
      ta.id = 'ik-reply-' + c.id;
      ta.rows = 3;
      ta.maxLength = 400;
      ta.required = true;
      ta.placeholder = '思ったことや、自分の体験を書こう';
      ta.value = replyDrafts.get(c.id) || '';
      head.htmlFor = ta.id;
      head.append('この声に返信', counter);
      var send = el('button', 'ik-go', '返信を送る'), footer = el('div', 'ik-sendline');
      var status = el('p', 'ik-thread-note');
      status.setAttribute('role', 'status');
      var cancel = action('ik-cancel', 'やめる', function () {
        form.hidden = true;
        if (!c.replies) toggle(false);
        compose.focus({preventScroll:true});
      });
      send.type = 'submit';
      footer.append(cancel, send);
      form.append(head, ta, anonSwitch(), footer, status);
      ta.oninput = function () {
        if (ta.value) replyDrafts.set(c.id, ta.value); else replyDrafts.delete(c.id);
        var size = Array.from(ta.value).length;
        counter.textContent = size + ' / 200';
        counter.classList.toggle('over', size > 200);
        send.disabled = !ta.value.trim() || size > 200;
        status.textContent = '';
      };
      ta.oninput();
      form.onsubmit = function (e) {
        e.preventDefault();
        if (send.disabled) return;
        var anon = form.elements.anon;
        ta.readOnly = cancel.disabled = send.disabled = anon.disabled = true;
        send.textContent = '送信中…';
        status.textContent = '';
        api('/api/comment/reply', {comment:c.id, body:ta.value, anon:anon.checked}).then(function (r) {
          if (!stream.querySelector('[data-reply="' + r.reply.id + '"]')) stream.appendChild(message(r.reply));
          c.replies++;
          if (loaded) note.textContent = '';
          loaded = loaded || c.replies === 1;
          label();
          ta.value = '';
          ta.oninput();
          form.hidden = true;
          if (stream.isConnected && !group.hidden) {
            stream.lastElementChild.tabIndex = -1;
            stream.lastElementChild.focus({preventScroll:true});
            stream.lastElementChild.scrollIntoView({block:'nearest'});
          }
          toast('返信しました。');
        }).catch(function (e) {
          status.textContent = '送信できませんでした。' + e.message;
          send.disabled = false;
        }).finally(function () {
          ta.readOnly = cancel.disabled = anon.disabled = false;
          send.textContent = '返信を送る';
        });
      };
    }
  }

  // 運営だけ：声への返事と進み（よい所は「改善しました」だけ）
  function replyBox(v, c) {
    var old = v.querySelector('.ik-replyform');
    if (old) { old.remove(); return; }
    var fm = el('form', 'ik-replyform');
    var ta = el('textarea'); ta.maxLength = 200; ta.rows = 2; ta.value = c.reply || '';
    var title = el('label', null, '運営からの返事');
    ta.id = 'official-' + c.id;
    title.htmlFor = ta.id;
    fm.appendChild(title);
    ta.placeholder = c.kind === 'good' ? '例：うれしいです。これからも灯りを足していきます' : '例：次の入れかえで、〇〇を分かりやすくします';
    fm.appendChild(ta);
    var row = el('div', 'ik-replyrow');
    var sel = null;
    {
      sel = el('select');
      [['', '進みなし']].concat(Object.keys(VST).filter(function (k) { return c.kind !== 'good' || k === 'done'; }).map(function (k) { return [k, VST[k]]; })).forEach(function (x) {
        var o = el('option', null, x[1]); o.value = x[0]; if ((c.state || '') === x[0]) o.selected = true; sel.appendChild(o);
      });
      sel.setAttribute('aria-label', '進み');
      row.appendChild(sel);
    }
    var go = el('button', 'ik-go sm', '公式回答を保存'); go.type = 'submit'; row.appendChild(go);
    if (c.reply || c.state) {
      var del = el('button', 'ik-ghost sm', '回答を消す'); del.type = 'button';
      del.onclick = function () { if (!confirm('運営の返事と進みを消しますか？')) return; act('/api/comment/answer', { comment: c.id, reply: '', state: '', clear: true }, function () { load(); loadVoices(); }); };
      row.appendChild(del);
    }
    fm.appendChild(row);
    fm.onsubmit = function (e) {
      e.preventDefault();
      go.disabled = true;
      api('/api/comment/answer', { comment: c.id, reply: ta.value, state: sel ? sel.value : '' })
        .then(function () { toast(sel && sel.value === 'done' ? '「改善しました」にしました。' : '返事しました。'); load(); loadVoices(); })
        .catch(function (er) { toast(er.message, true); go.disabled = false; });
    };
    v.appendChild(fm);
    ta.focus({preventScroll:true});
    fm.scrollIntoView({block:'nearest'});
  }

  function writeBox(f) {
    var w = el('div', 'ik-write');
    if (S.closed) { w.appendChild(el('p', 'ik-login', 'しめきりました。')); return w; }
    if (!S.me) {
      var l = el('div', 'ik-login');
      l.appendChild(el('div', null, '声を書くには、Discord でログイン（灯原の Discord に入っている人だけ）。'));
      l.appendChild(discordBtn());
      w.appendChild(l);
      return w;
    }
    w.appendChild(el('h4', null, f.title + 'への声を書く'));
    var ks = el('div', 'ik-kinds'); ks.setAttribute('role', 'group'); ks.setAttribute('aria-label', '声の種類');
    ['good', 'bad', 'wish'].forEach(function (k) {
      var b = el('button', k, KIND[k]); b.type = 'button';
      b.setAttribute('aria-pressed', sheet.write === k ? 'true' : 'false');
      b.onclick = function () { sheet.write = k; $$('button', ks).forEach(function (y) { y.setAttribute('aria-pressed', y === b ? 'true' : 'false'); }); ta.placeholder = PH[k]; if (ta.oninput) ta.oninput(); };
      ks.appendChild(b);
    });
    w.appendChild(ks);
    var PH = { good: '例：つないだ光の道を見るのが好き', bad: '例：〇〇のとき、△△が分かりにくい', wish: '例：〇〇ができるようになるとうれしい' };
    var ta = el('textarea', 'ik-in'); ta.maxLength = 400; ta.placeholder = PH[sheet.write]; ta.setAttribute('aria-label', '声');
    w.appendChild(ta);
    var cnt = el('i', 'ik-cnt', '0 / 200'); w.appendChild(cnt);
    var row = el('div', 'ik-wrow');
    row.appendChild(anonSwitch());
    var go = el('button', 'ik-go', '声を送る'); go.type = 'button'; go.disabled = true;
    row.appendChild(go);
    w.appendChild(row);
    var saved = drafts[f.id];
    if (saved) {
      ks.querySelector('.' + saved.kind).click();
      ta.value = saved.value;
    }
    ta.oninput = function () {
      if (ta.value) drafts[f.id] = {value:ta.value, kind:sheet.write};
      else delete drafts[f.id];
      var n = Array.from(ta.value).length;
      cnt.textContent = n + ' / 200'; cnt.classList.toggle('over', n > 200);
      go.disabled = !ta.value.trim() || n > 200;
    };
    ta.oninput();
    go.onclick = function () {
      if (go.disabled) return;
      var kind = sheet.write;
      go.disabled = true;
      ta.readOnly = true;
      api('/api/comment', { target: 'feat:' + f.id, kind: sheet.write, body: ta.value, anon: row.querySelector('input').checked }).then(function () {
        ta.value = ''; ta.oninput();
        f.voices[kind]++; S.voices++;
        sparks(go, 12);
        toast('声を送りました。ありがとうございます。');
        renderStats(); renderFeats(); if (sheet.id === f.id) { renderSheetTop(); loadVoices(); }
      }).catch(function (e) { toast(e.message, true); go.disabled = false; }).finally(function () { ta.readOnly = false; });
    };
    return w;
  }

  // ───────── みんなの案 ─────────
  function renderIdeas() {
    var box = $('.ik-ideas');
    if (box.contains(document.activeElement) && /^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName)) return; // 書いている途中は描きなおさない
    box.textContent = '';
    var list = S.ideas.slice();
    if (isort === 'official') list = list.filter(function (i) { return i.official; });
    list.sort(isort === 'new' ? function (a, b) { return b.at - a.at; } : function (a, b) { return b.official - a.official || b.lights - a.lights || b.at - a.at; });
    if (!list.length) {
      var e = el('div', 'ik-empty', isort === 'official' ? 'まだ公式の印がついた案はありません。' : 'まだ案はありません。最初の灯りをともしてください。');
      if (isort !== 'official') { var b = el('button', 'ik-go', '案を出す'); b.type = 'button'; b.style.marginTop = '14px'; b.onclick = function () { setView('new', { scroll: true, focus: true }); }; e.appendChild(el('br')); e.appendChild(b); }
      box.appendChild(e);
      return;
    }
    var rank = isort === 'lights' ? list.filter(function (i) { return !i.hidden && i.lights > 0; }).slice(0, 3) : [];
    list.forEach(function (it, k) {
      var c = el('article', 'ik-idea' + (it.hidden ? ' hid' : '') + (it.official ? ' off st-' + (it.stage || 'think') : '') + (it.id === fresh ? ' fresh' : ''));
      c.setAttribute('data-id', it.id);
      if (it.official) adorn(c, it.stage || 'think');
      c.style.animationDelay = RM ? '0s' : Math.min(k, 10) * 0.045 + 's';
      var ri = rank.indexOf(it);
      if (ri >= 0) c.appendChild(el('span', 'ik-rk', (ri + 1) + '位'));
      var lamp = el('button', 'ik-lamp' + (it.lit ? ' lit' : ''));
      lamp.type = 'button';
      lamp.innerHTML = LAMP;
      lamp.appendChild(el('b', null, String(it.lights)));
      lamp.appendChild(el('small', null, it.lit ? '灯した' : '灯す'));
      lamp.setAttribute('aria-pressed', it.lit ? 'true' : 'false');
      lamp.setAttribute('aria-label', '「' + it.title + '」に灯す');
      lamp.onclick = function () { if (it.mineOwn) { toast('自分の案には灯せません。', true); return; } light(it, lamp); };
      if (it.mineOwn) lamp.classList.add('own');
      c.appendChild(lamp);
      var w = el('div');
      var h = el('h4', null, it.title);
      if (it.official) h.appendChild(el('span', 'ik-tag blue', '公式'));
      if (it.withdrawn) h.appendChild(el('span', 'ik-tag mute', '取り下げ'));
      if (it.hidden) h.appendChild(el('span', 'ik-tag mute', '隠されています'));
      w.appendChild(h);
      if (it.body) w.appendChild(el('p', 'b', it.body));
      if (it.official) w.appendChild(ideaTrack(it.stage || 'think'));
      if (it.reply) {
        var rp = el('aside', 'ik-reply'), rt = el('b', null, '運営からの返事');
        rt.prepend(svg(ICON.lantern));
        rp.appendChild(rt);
        if (it.replyAt) rp.appendChild(el('small', null, ago(it.replyAt)));
        rp.appendChild(el('p', null, it.reply));
        w.appendChild(rp);
      }
      var m = el('div', 'ik-meta');
      m.appendChild(avatar(it.by, true));
      m.appendChild(el('span', null, who(it.by) + ' ・ ' + ago(it.at)));
      if (S.me && S.me.admin) m.appendChild(opButtons([
        [it.hidden ? '戻す' : '隠す', function () { act('/api/hide', { kind: 'idea', id: it.id, hidden: !it.hidden }, load); }],
        [it.official ? '公式を外す' : '公式にする', function () { act('/api/official', { idea: it.id, on: !it.official }, load); }],
        [it.reply ? '返事を直す' : '返事を書く', function () { ideaReplyBox(w, it); }],
      ]));
      if (it.mineOwn && !it.official && !it.withdrawn) {
        var wd = el('button', 'ik-wd', '取り下げる');
        wd.type = 'button';
        wd.onclick = function () {
          if (!wd.classList.contains('sure')) { wd.classList.add('sure'); wd.textContent = 'もう一度押すと取り下げます'; setTimeout(function () { wd.classList.remove('sure'); wd.textContent = '取り下げる'; }, 4000); return; }
          act('/api/withdraw', { idea: it.id }, load);
        };
        m.appendChild(wd);
      }
      w.appendChild(m);
      c.appendChild(w);
      c.appendChild(threadToggle('idea:' + it.id, it.comments));
      box.appendChild(c);
    });
    if (fresh) setTimeout(function () { fresh = 0; }, 3000);
  }

  // 採用された案の飾り：まわりを走る光・印・（入った案は）舞う火の粉
  function adorn(c, st) {
    c.appendChild(el('span', 'ik-adopt-ring'));
    c.appendChild(el('span', 'ik-adopt-glow'));
    var seal = el('span', 'ik-seal');
    seal.appendChild(el('b', null, st === 'done' ? '実現' : '採用'));
    seal.appendChild(el('small', null, st === 'done' ? '灯原に入った' : '公式の案'));
    c.appendChild(seal);
    if (st === 'done' || st === 'ready') {
      var sky = el('span', 'ik-adopt-sky');
      for (var i = 0; i < (st === 'done' ? 14 : 7); i++) {
        var s = el('i');
        s.style.left = (4 + Math.random() * 92) + '%';
        s.style.animationDelay = (Math.random() * 6).toFixed(2) + 's';
        s.style.animationDuration = (4.5 + Math.random() * 3.5).toFixed(2) + 's';
        s.style.setProperty('--dx', (Math.random() * 40 - 20).toFixed(0) + 'px');
        s.style.setProperty('--sz', (2 + Math.random() * 3).toFixed(1) + 'px');
        sky.appendChild(s);
      }
      c.appendChild(sky);
    }
  }

  // 公式の案の進みのバー（不具合の報告と同じ形）：考え中 → 作っている → できた → 入った
  var ISTEPS = ['think', 'make', 'ready', 'done'];
  var ISTEP = { think: '考え中', make: '作っている', ready: 'できた', done: '入った' };
  var ISTEP_D = { think: '運営が考えています。', make: '灯原に入れるために作っています。', ready: 'できました。次の入れかえで灯原に入ります。', done: '灯原に入りました。' };
  function ideaTrack(st) {
    var at = Math.max(0, ISTEPS.indexOf(st));
    var t = el('div', 'ik-track s-' + ISTEPS[at]);
    t.setAttribute('role', 'img');
    t.setAttribute('aria-label', '進み：' + ISTEP[ISTEPS[at]] + '（4つのうち ' + (at + 1) + ' つ目）');
    t.style.setProperty('--p', at / (ISTEPS.length - 1));
    var bar = el('div', 'ik-track-bar'); bar.appendChild(el('i')); t.appendChild(bar);
    var ol = el('ol');
    ISTEPS.forEach(function (k, i) {
      var li = el('li', i < at ? 'past' : i === at ? 'now' : '');
      li.appendChild(el('i'));
      li.appendChild(el('span', null, ISTEP[k]));
      ol.appendChild(li);
    });
    t.appendChild(ol);
    t.appendChild(el('p', 'ik-track-d', ISTEP_D[ISTEPS[at]]));
    return t;
  }

  // 運営だけ：案への返事（公式でなくても書ける。書いた人に Discord で知らせが届く）
  function ideaReplyBox(w, it) {
    var old = w.querySelector('.ik-replyform');
    if (old) { old.remove(); return; }
    var fm = el('form', 'ik-replyform');
    var ta = el('textarea'); ta.maxLength = 200; ta.rows = 2; ta.value = it.reply || '';
    ta.id = 'idea-reply-' + it.id;
    var title = el('label', null, '運営からの返事（書いた人に知らせが届きます）');
    title.htmlFor = ta.id;
    ta.placeholder = '例：すてきな案です！ 次の入れかえで入れられるか考えています';
    fm.append(title, ta);
    var row = el('div', 'ik-replyrow');
    var go = el('button', 'ik-go sm', '返事を保存'); go.type = 'submit'; row.appendChild(go);
    if (it.reply) {
      var del = el('button', 'ik-ghost sm', '返事を消す'); del.type = 'button';
      del.onclick = function () { if (!confirm('この案への運営の返事を消しますか？')) return; act('/api/idea/answer', { idea: it.id, reply: '', clear: true }, load); };
      row.appendChild(del);
    }
    fm.appendChild(row);
    fm.onsubmit = function (e) {
      e.preventDefault();
      go.disabled = true;
      api('/api/idea/answer', { idea: it.id, reply: ta.value })
        .then(function () { toast('返事しました。'); load(); })
        .catch(function (er) { toast(er.message, true); go.disabled = false; });
    };
    w.appendChild(fm);
    ta.focus({preventScroll:true});
    fm.scrollIntoView({block:'nearest'});
  }

  /** 案の番号の場所へ（Discord の知らせ・チャンネルの札から）。見つからなければ、みんなの案の頭へ。 */
  function focusIdea(id) {
    if (!S) return;
    setView('ideas', {});
    if (isort === 'official' && !S.ideas.some(function (i) { return i.id === id && i.official; })) { isort = 'lights'; chips('isort', isort, onIsort); }
    fresh = id;
    renderIdeas();
    var c = $('.ik-ideas').querySelector('.ik-idea[data-id="' + id + '"]');
    (c || $('#p-ideas')).scrollIntoView({ behavior: RM ? 'instant' : 'smooth', block: c ? 'center' : 'start' });
    if (!c) toast('この案は、いまは見られません（取り下げ・非表示）。', true);
  }

  function light(it, lamp) {
    if (!S.me) { toast('灯すには、Discord でログインしてください。', true); return; }
    lamp.disabled = true;
    var on = !it.lit;
    it.lit = on;
    it.lights += on ? 1 : -1;
    lamp.classList.toggle('lit', on);
    pop(lamp, 'bump');
    lamp.querySelector('b').textContent = it.lights;
    lamp.querySelector('small').textContent = on ? '灯した' : '灯す';
    lamp.setAttribute('aria-pressed', on ? 'true' : 'false');
    if (on && !RM) for (var i = 0; i < 6; i++) {
      var s = el('i', 'ik-ember');
      s.style.setProperty('--x', (Math.random() * 30 - 15) + 'px');
      s.style.animationDelay = i * 0.06 + 's';
      lamp.appendChild(s);
      setTimeout(s.remove.bind(s), 1300);
    }
    api('/api/light', { idea: it.id, on: on }).then(function (r) {
      it.lights = r.lights;
      lamp.querySelector('b').textContent = r.lights;
      renderStats();
    }).catch(function (e) {
      it.lit = !on;
      it.lights += on ? -1 : 1;
      toast(e.message, true);
      renderIdeas();
    }).finally(function () { lamp.disabled = false; });
  }

  // 案へのひとこと
  function threadToggle(target, count) {
    var wrap = el('div', 'ik-replies');
    var b = el('button', 'ik-more');
    b.type = 'button';
    b.innerHTML = ICON.chat;
    b.appendChild(el('span', null, 'ひとこと ' + count));
    b.setAttribute('aria-expanded', 'false');
    var th = el('div', 'ik-thread');
    var inner = el('div');
    th.appendChild(inner);
    b.onclick = function () {
      var open = !th.classList.contains('open');
      th.classList.toggle('open', open);
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
      openThreads[target] = open;
      if (open) loadThread(target, inner, b);
    };
    wrap.appendChild(b);
    wrap.appendChild(th);
    if (openThreads[target]) setTimeout(function () { b.onclick(); }, 0);
    return wrap;
  }

  function loadThread(target, inner, btn) {
    if (!inner.children.length) inner.appendChild(el('p', 'ik-cm ik-cmn', '読みこみ中…'));
    api('/api/comments?target=' + encodeURIComponent(target)).then(function (r) {
      inner.textContent = '';
      if (!r.comments.length) inner.appendChild(el('p', 'ik-cm ik-cmn', 'まだありません。最初のひとことをどうぞ。'));
      r.comments.forEach(function (c) {
        var row = el('div', 'ik-cm' + (c.hidden ? ' hid' : ''));
        row.appendChild(avatar(c.by, true));
        var w = el('div', 'w');
        w.appendChild(el('div', 'n', who(c.by) + ' ・ ' + ago(c.at) + (c.hidden ? ' ・ 隠されています' : '')));
        w.appendChild(el('div', 't', c.body));
        if (S.me && S.me.admin) w.appendChild(opButtons([[c.hidden ? '戻す' : '隠す', function () { act('/api/hide', { kind: 'comment', id: c.id, hidden: !c.hidden }, function () { loadThread(target, inner, btn); }); }]]));
        row.appendChild(w);
        inner.appendChild(row);
      });
      if (S.me && !S.closed) {
        var say = el('form', 'ik-say');
        var i = el('input', 'ik-in');
        i.maxLength = 120;
        i.placeholder = 'ひとこと（120字まで）';
        i.setAttribute('aria-label', 'ひとこと');
        var go = el('button', 'ik-go', '送る');
        say.appendChild(i); say.appendChild(go); say.appendChild(anonSwitch());
        say.onsubmit = function (e) {
          e.preventDefault();
          if (go.disabled || !i.value.trim()) return;
          go.disabled = true;
          i.readOnly = true;
          api('/api/comment', { target: target, body: i.value, anon: say.querySelector('[name=anon]').checked }).then(function () {
            var it = S.ideas.find(function (x) { return 'idea:' + x.id === target; });
            if (it) { it.comments++; btn.querySelector('span').textContent = 'ひとこと ' + it.comments; }
            loadThread(target, inner, btn);
          }).catch(function (er) { toast(er.message, true); go.disabled = false; i.readOnly = false; });
        };
        inner.appendChild(say);
      } else if (!S.me && !S.closed) {
        inner.appendChild(el('p', 'ik-cm ik-cmn', '書くには Discord でログイン。'));
      }
    }).catch(function (e) { inner.textContent = ''; inner.appendChild(el('p', 'ik-cm ik-cmn', e.message)); });
  }

  function opButtons(list) {
    var o = el('div', 'ik-op');
    list.forEach(function (x) { var b = el('button', null, x[0]); b.type = 'button'; b.onclick = x[1]; o.appendChild(b); });
    return o;
  }
  function act(path, body, then) {
    api(path, body).then(function () { toast('しました。'); then(); }).catch(function (e) { toast(e.message, true); });
  }

  // ───────── 案を出す ─────────
  function setupCompose() {
    var f = $('.ik-compose');
    var ti = f.querySelector('[name=title]'), bo = f.querySelector('[name=body]'), go = f.querySelector('.ik-go');
    var pending = false, feedback = f.querySelector('.pl-feedback');
    f.querySelector('.ik-anon-slot').replaceWith(anonSwitch());
    function count() {
      [[ti, 20], [bo, 200]].forEach(function (x) {
        var n = Array.from(x[0].value).length, c = f.querySelector('.ik-cnt[data-for="' + x[0].name + '"]');
        c.textContent = n + ' / ' + x[1];
        c.classList.toggle('over', n > x[1]);
      });
      go.disabled = pending || !S || S.closed || !ti.value.trim() || Array.from(ti.value).length > 20 || Array.from(bo.value).length > 200;
      go.querySelector('span').textContent = pending ? '投稿中…' : S && !S.me ? 'ログインして投稿' : '案を投稿する';
    }
    function saveIdea() {
      try {
        if (ti.value || bo.value) sessionStorage.setItem('iken_draft', JSON.stringify({t:ti.value,b:bo.value}));
        else sessionStorage.removeItem('iken_draft');
      } catch (_) {}
    }
    ti.oninput = bo.oninput = function () {
      feedback.textContent = '';
      saveIdea();
      count();
    };
    f.onsubmit = function (e) {
      e.preventDefault();
      if (go.disabled) return;
      if (!S.me) { saveIdea(); login(); return; }
      pending = true;
      ti.readOnly = bo.readOnly = true;
      feedback.textContent = '';
      count();
      api('/api/idea', { title: ti.value, body: bo.value, anon: f.querySelector('[name=anon]').checked }).then(function (r) {
        fly(go);
        ti.value = ''; bo.value = '';
        saveIdea();
        fresh = r.id;
        isort = 'new';
        chips('isort', isort, onIsort);
        toast('案を灯しました。ありがとうございます。');
        return load().then(function () { setTimeout(function () { setView('ideas', { scroll: true, force: true }); }, RM ? 0 : 650); });
      }).catch(function (er) {
        feedback.textContent = '投稿できませんでした。' + er.message;
      }).finally(function () {
        pending = false;
        ti.readOnly = bo.readOnly = false;
        count();
      });
    };
    try { var d = JSON.parse(sessionStorage.getItem('iken_draft') || 'null'); if (d) { ti.value = d.t || ''; bo.value = d.b || ''; } } catch (_) { /* なし */ }
    root.addEventListener('iken:state', count);
    count();
  }
  function fly(from) {
    if (RM) return;
    var r = from.getBoundingClientRect();
    var l = el('div', 'ik-fly');
    l.innerHTML = LAMP;
    l.classList.add('ik-lamp', 'lit');
    l.style.left = (r.left + r.width / 2) + 'px';
    l.style.top = (r.top + r.height / 2) + 'px';
    l.style.setProperty('--dx', (Math.random() * 60 - 30) + 'px');
    document.body.appendChild(l);
    setTimeout(l.remove.bind(l), 1400);
  }
  function onIsort(v) { isort = v; if (S) renderIdeas(); }

  // ───────── 夜空の火の粉 ─────────
  function embers() {
    var c = document.querySelector('.ik-embers');
    if (!c || RM || !c.getContext) return;
    var x = c.getContext('2d'), ps = [], W = 0, H = 0, dpr = Math.min(2, devicePixelRatio || 1), on = true;
    function size() { W = c.clientWidth; H = c.clientHeight; c.width = W * dpr; c.height = H * dpr; x.setTransform(dpr, 0, 0, dpr, 0, 0); }
    function spawn(y) { return { x: Math.random() * W, y: y == null ? H + 10 : y, r: .6 + Math.random() * 1.8, vy: .15 + Math.random() * .45, vx: (Math.random() - .5) * .2, ph: Math.random() * 6.28, a: .25 + Math.random() * .6 }; }
    size();
    for (var i = 0; i < Math.round(W / 22); i++) ps.push(spawn(Math.random() * H));
    addEventListener('resize', size);
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { on = es[0].isIntersecting; if (on) requestAnimationFrame(step); }).observe(c);
    var t = 0;
    function step() {
      if (!on || document.hidden) { if (!document.hidden) return; setTimeout(function () { requestAnimationFrame(step); }, 500); return; }
      t += 1;
      x.clearRect(0, 0, W, H);
      ps.forEach(function (p, i) {
        p.y -= p.vy; p.x += p.vx + Math.sin((t + p.ph * 50) / 60) * .15;
        if (p.y < -10) ps[i] = spawn();
        var fl = .6 + .4 * Math.sin(t / 14 + p.ph);
        var g = x.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 5);
        g.addColorStop(0, 'rgba(255,217,138,' + (p.a * fl) + ')');
        g.addColorStop(1, 'rgba(242,181,68,0)');
        x.fillStyle = g;
        x.beginPath(); x.arc(p.x, p.y, p.r * 5, 0, 6.283); x.fill();
      });
      requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  // ───────── はじめる ─────────
  function load() {
    return api('/api/state').then(function (d) {
      S = d;
      $('.pl-error').hidden = true;
      root.classList.add('ready');
      render();
    }).catch(function (e) {
      if (!S) {
        $('.pl-error').hidden = false;
        if ($('.ik-wait')) $('.ik-wait').hidden = true;
      }
    });
  }

  setupTabs();
  setView(view, { first: true });
  embers();
  $('#ik-sort').onchange = function () { fsort = this.value; if (S) renderFeats(); };
  $('#ik-find').oninput = filterFeats;
  $('.pl-none button').onclick = function () { $('#ik-find').value = ''; filterFeats(); $('#ik-find').focus(); };
  $('.pl-error button').onclick = function () { load(); };
  chips('isort', isort, onIsort);
  if (!API) {
    $('.ik-wait').textContent = 'ただいま準備中です。もう少しお待ちください。';
    return;
  }
  setupCompose();
  load().then(function () {
    var ref = /^#voice\/([a-zA-Z0-9_-]+)\/([0-9]+)$/.exec(location.hash);
    if (S && ref && S.features.some(function (f) { return f.id === ref[1]; })) openSheet(ref[1], false, Number(ref[2]));
    var iref = /^#idea\/([0-9]+)$/.exec(location.hash);
    if (S && iref) { focusIdea(Number(iref[1])); return; }
    if (S && location.hash === '#' + view && !scrollY) $('.ik-bar').scrollIntoView({block:'start', behavior:'instant'});
  });
  // ほかの人の★や案も、ときどき取りこむ（開いているあいだ・1分ごと）
  setInterval(function () { if (!document.hidden && S && !$('.ik-sheet').open && !root.querySelector('.ik-thread textarea, .ik-thread input[type=text], .ik-say')) load(); }, 60000);
})();
