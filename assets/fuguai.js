// 不具合の報告（fuguai.html）。受け取り役（Cloudflare Workers）と話す。書いた字はすべて textContent で出す（HTML として読まない）。
// ログインは意見の広場と同じ（localStorage の iken_token）。
(function () {
  'use strict';
  var root = document.getElementById('fuguai');
  if (!root) return;
  var API = root.getAttribute('data-api') || '';
  var q = new URLSearchParams(location.search);
  if (q.get('api') && /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(q.get('api'))) API = q.get('api'); // 手元で試すときだけ
  var RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var KEY = 'iken_token', DRAFT = 'fg_draft', SEEN = 'fg_seen';
  var VIEWS = ['send', 'list', 'mine'];
  var S = null, view = 'send', filter = 'all', place = '', word = '', step = 1, lastId = 0;
  var openCards = {};

  // 進みと答え。色は fuguai.css の .s-<名前>
  var ST = {
    new: { t: '届いた', d: '運営が見るのを待っています' },
    look: { t: '調べている', d: '起きるかどうか確かめています' },
    fix: { t: '直している', d: '原因がわかり、直しています' },
    done: { t: '直した', d: '直しました。次の入れかえで灯原に入ります' },
    live: { t: '直った', d: '灯原に入りました。もう起きません' },
    spec: { t: '仕様です', d: 'わざとこうしている所です' },
    dup: { t: '同じ報告があります', d: 'そちらでまとめて進めます' },
    more: { t: 'もう少し教えてください', d: '運営から質問があります' },
    idea: { t: '案として受け取りました', d: '不具合ではなく、新しい案として考えます' },
    desk: { t: '相談所へどうぞ', d: '運営と直接話すほうが早いことです' },
    out: { t: '灯原では直せません', d: 'マイクラ本体や統合版のしくみによるものです' },
  };
  var STEPS = ['new', 'look', 'fix', 'done', 'live'];
  var OPEN = ['new', 'look', 'fix'], FIXED = ['done', 'live'];
  var OFTEN = { always: '毎回', some: 'ときどき', once: '一度だけ', unknown: 'わからない' };
  var ED = { java: 'Java 版', bedrock: '統合版', both: 'どちらも' };

  // ───────── ログインから戻ったとき ─────────
  (function () {
    var h = location.hash;
    if (h.indexOf('#iken_token=') === 0) localStorage.setItem(KEY, decodeURIComponent(h.slice(12)));
    if (h.indexOf('#iken_err=') === 0) {
      var e = h.slice(10);
      setTimeout(function () { toast(e === 'not_member' ? '灯原の Discord に入っている人だけ書けます。先に Discord に入ってください。' : e === 'cancel' ? 'ログインをやめました。' : 'ログインできませんでした。もう一度どうぞ。', true); }, 300);
    }
    var back = sessionStorage.getItem('fg_view');
    if (h.indexOf('#iken_') === 0) { history.replaceState(null, '', location.pathname + location.search + (back ? '#' + back : '')); sessionStorage.removeItem('fg_view'); }
    var v = location.hash.slice(1);
    if (VIEWS.indexOf(v) >= 0) view = v;
    if (/^b\d+$/.test(v)) view = 'list';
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
        if (!r.ok) { var e = new Error(d.error || 'うまくいきませんでした。'); e.status = r.status; throw e; }
        return d;
      });
    });
  }
  function login() {
    saveDraft();
    sessionStorage.setItem('fg_view', view);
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
    var t = document.querySelector('.fg-toast') || document.body.appendChild(el('div', 'fg-toast'));
    t.setAttribute('role', 'status');
    t.textContent = msg;
    t.classList.toggle('err', !!err);
    t.classList.add('show');
    clearTimeout(tt);
    tt = setTimeout(function () { t.classList.remove('show'); }, 3400);
  }
  function ago(sec) {
    var d = Math.max(0, Date.now() / 1000 - sec);
    if (d < 60) return 'いま';
    if (d < 3600) return Math.floor(d / 60) + '分前';
    if (d < 86400) return Math.floor(d / 3600) + '時間前';
    if (d < 30 * 86400) return Math.floor(d / 86400) + '日前';
    var x = new Date(sec * 1000);
    return (x.getMonth() + 1) + '/' + x.getDate();
  }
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
    check: line('M4.5 12.5l5 5 10-11'),
    same: line('M7 11v9H4v-9zM7 11l4-7c1.5 0 2.5 1 2.5 2.5L13 10h5.5a2 2 0 0 1 2 2.3l-1.2 6A2 2 0 0 1 17.3 20H7'),
    lock: line('M6 10.5h12V21H6zM8.5 10.5V7.5a3.5 3.5 0 0 1 7 0v3M12 14.5v3'),
    ask: line('M9.2 9a3 3 0 1 1 4.3 2.7c-.9.4-1.5 1.2-1.5 2.2v.6M12 18h.01M12 21.5a9.5 9.5 0 1 0 0-19 9.5 9.5 0 0 0 0 19z'),
    info: line('M12 21.5a9.5 9.5 0 1 0 0-19 9.5 9.5 0 0 0 0 19zM12 11v6M12 7.5h.01'),
    link: line('M10 14a4.5 4.5 0 0 0 6.4 0l3-3a4.5 4.5 0 0 0-6.4-6.4l-1 1M14 10a4.5 4.5 0 0 0-6.4 0l-3 3a4.5 4.5 0 0 0 6.4 6.4l1-1'),
  };
  function icon(n) { return svg(ICON[n] || ICON.dots); }
  function placeOf(id) {
    var p = S && S.places.filter(function (x) { return x.id === id; })[0];
    return p || { id: id, title: 'そのほか', icon: 'dots' };
  }

  // ───────── 文字のくらべ（よくある仕様・同じ報告を先に見せる） ─────────
  function norm(s) {
    return String(s || '').normalize('NFKC').toLowerCase().replace(/[ァ-ヶ]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0x60); }).replace(/[\s、。・！？!?,.「」（）()]/g, '');
  }
  function grams(s) { var t = norm(s), o = {}; for (var i = 0; i < t.length - 1; i++) o[t.substr(i, 2)] = 1; return o; }
  function near(a, b) {
    var A = grams(a), B = grams(b), n = 0, m = 0, k;
    for (k in A) { m++; if (B[k]) n++; }
    for (k in B) if (!A[k]) m++;
    return m ? n / m : 0;
  }
  function maybes() {
    var f = form(), text = norm(f.saw + ' ' + f.did);
    if (text.length < 4) return { known: [], same: [] };
    var known = (S.known || []).map(function (k) {
      var hit = k.words.filter(function (w) { return text.indexOf(norm(w)) >= 0; }).length;
      return { k: k, score: hit + (hit && k.place === f.place ? 0.5 : 0) };
    }).filter(function (x) { return x.score >= 1; }).sort(function (a, b) { return b.score - a.score; }).slice(0, 2).map(function (x) { return x.k; });
    var same = S.list.filter(function (b) { return b.title && !b.mine && b.s !== 'dup' && OPEN.concat(FIXED).indexOf(b.s) >= 0; })
      .map(function (b) { return { b: b, score: near(f.saw, b.title) + (b.place === f.place ? 0.12 : 0) + (b.place === f.place && b.kind && b.kind === f.kind ? 0.25 : 0) }; })
      .filter(function (x) { return x.score >= 0.3; }).sort(function (a, b) { return b.score - a.score; }).slice(0, 3).map(function (x) { return x.b; });
    return { known: known, same: same };
  }

  // ───────── 読む ─────────
  function load(quiet) {
    return api('/api/bugs').then(function (d) {
      S = d;
      $('.pl-error').hidden = true;
      $('.fg-wait') && ($('.fg-wait').hidden = true);
      render();
    }).catch(function (e) {
      if (!quiet) $('.pl-error').hidden = false;
      if (!quiet) { var w = $('.fg-wait'); if (w) { w.hidden = false; w.textContent = '読みこめませんでした。少しあとで開き直してください。'; } }
      throw e;
    });
  }

  function render() {
    stats();
    who();
    places();
    cheer();
    fixedRow();
    lists();
    if (step === 3) showMaybe();
  }

  function count(el2, to) {
    var from = Number(el2.getAttribute('data-v') || 0);
    el2.setAttribute('data-v', to);
    if (RM || from === to) { el2.textContent = to; return; }
    var t0 = performance.now();
    (function tick(t) {
      var p = Math.min(1, (t - t0) / 900), e = 1 - Math.pow(1 - p, 3);
      el2.textContent = Math.round(from + (to - from) * e);
      if (p < 1) requestAnimationFrame(tick);
    })(t0);
  }
  function stats() {
    var c = S.counts;
    $$('.fg-stat b[data-k]', document).forEach(function (b) { count(b, c[b.getAttribute('data-k')] || 0); });
    $$('[data-c]').forEach(function (e) { e.textContent = c[e.getAttribute('data-c')] || 0; });
    var mine = S.list.filter(function (b) { return b.mine; }).length;
    var m = $('[data-n="mine"]');
    m.textContent = mine ? mine : '';
    var ask = S.list.filter(function (b) { return b.mine && b.s === 'more'; }).length;
    m.classList.toggle('ask', !!ask);
  }

  function who() {
    var w = $('.fg-who');
    w.textContent = '';
    if (S.me) {
      var av = el('span', 'fg-av');
      if (S.me.avatar) av.style.backgroundImage = 'url("' + S.me.avatar.replace(/"/g, '') + '")'; else av.textContent = (S.me.name || '?').slice(0, 1);
      w.appendChild(av);
      w.appendChild(el('b', null, S.me.name));
      if (S.me.admin) w.appendChild(el('span', 'fg-tag op', '運営'));
    } else {
      var b = el('button', 'fg-login', 'Discord でログイン'); b.classList.add('dc'); b.insertAdjacentHTML('afterbegin', '<svg aria-hidden="true" viewBox="0 0 24 24"><use href="#discord-logo"/></svg>');
      b.type = 'button';
      b.addEventListener('click', login);
      w.appendChild(b);
    }
  }

  // 最初の2段：押すと一覧が出る札（場所・種類）
  var placesDone = false;
  function places() {
    if (placesDone) return;
    placesDone = true;
    F.querySelectorAll('.fg-pick-btn').forEach(function (b) { b.disabled = false; });
    picker('place', S.places.map(function (p) { return { id: p.id, t: p.title, icon: p.icon }; }));
    picker('kind', (S.kinds || []).map(function (k) { return { id: k.id, t: k.t, sub: k.sub, icon: KIND_IC[k.id] || 'dots', secret: k.secret }; }));
    var sel = $('.fg-find select');
    S.places.forEach(function (p) { var o = el('option', null, p.title); o.value = p.id; sel.appendChild(o); });
    restoreDraft();
    gate();
  }
  var KIND_IC = { work: 'dots', stay: 'cycle', item: 'box', count: 'coin', skip: 'stairs', look: 'book', stop: 'info', other: 'ask' };
  var PICK = {};
  function picker(name, items) {
    var wrap = $('.fg-pick[data-pick="' + name + '"]'), btn = wrap.querySelector('.fg-pick-btn'), list = wrap.querySelector('.fg-pick-list');
    var p = PICK[name] = { items: items, btn: btn, list: list, wrap: wrap };
    items.forEach(function (it) {
      var o = el('button', 'fg-opt'); o.type = 'button'; o.setAttribute('role', 'option'); o.setAttribute('data-id', it.id);
      var ic = el('span', 'fg-opt-ic'); ic.appendChild(icon(it.icon)); o.appendChild(ic);
      var tx = el('span', 'fg-opt-t'); tx.appendChild(el('b', null, it.t)); if (it.sub) tx.appendChild(el('small', null, it.sub)); o.appendChild(tx);
      o.addEventListener('click', function () { choose(name, it.id, true); });
      list.appendChild(o);
    });
    btn.addEventListener('click', function () { openPick(name, list.hidden); });
    list.addEventListener('keydown', function (e) {
      var os = $$('.fg-opt', list), i = os.indexOf(document.activeElement);
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); var n = os[Math.max(0, Math.min(os.length - 1, i + (e.key === 'ArrowDown' ? 1 : -1)))]; if (n) n.focus(); }
      if (e.key === 'Escape') { e.preventDefault(); openPick(name, false); btn.focus(); }
    });
  }
  function openPick(name, on) {
    var p = PICK[name];
    if (!p) return;
    p.list.hidden = !on;
    p.btn.setAttribute('aria-expanded', on ? 'true' : 'false');
    p.wrap.classList.toggle('open', on);
    if (on) {
      var cur = p.list.querySelector('.fg-opt[aria-selected="true"]') || p.list.querySelector('.fg-opt');
      if (cur) setTimeout(function () { if (p.list.hidden) return; cur.focus({ preventScroll: true }); cur.scrollIntoView({ block: 'nearest' }); }, 30);
    }
  }
  function choose(name, id, advance) {
    var p = PICK[name], it = p && p.items.filter(function (x) { return x.id === id; })[0];
    if (!it) return;
    F.elements[name].value = id;
    $$('.fg-opt', p.list).forEach(function (o) { o.setAttribute('aria-selected', o.getAttribute('data-id') === id ? 'true' : 'false'); });
    var ic = p.wrap.querySelector('.fg-pick-ic'); ic.textContent = ''; ic.appendChild(icon(it.icon));
    var t = p.wrap.querySelector('.fg-pick-t'); t.textContent = ''; t.appendChild(el('b', null, it.t)); t.appendChild(el('small', null, 'ほかを選ぶときは、もう一度押す'));
    p.wrap.classList.add('chosen');
    openPick(name, false);
    if (name === 'kind' && it.secret && advance && !secretTouched) F.elements.secret.checked = true;
    gate();
    saveDraft();
    if (advance) {
      var n = name === 'place' ? 1 : 2;
      setTimeout(function () { if (step === n && !why(n)) goStep(n + 1, true); }, RM ? 0 : 200);
    }
  }
  var secretTouched = false;
  document.addEventListener('click', function (e) {
    Object.keys(PICK).forEach(function (k) { if (!PICK[k].list.hidden && !PICK[k].wrap.contains(e.target)) openPick(k, false); });
  });

  // ───────── 直った知らせ（自分の報告） ─────────
  function seen() { try { return JSON.parse(localStorage.getItem(SEEN) || '{}'); } catch (_) { return {}; } }
  function cheer() {
    var box = $('.fg-cheer');
    box.textContent = '';
    if (!S.me) { box.hidden = true; return; }
    var sn = seen();
    var fixed = S.list.filter(function (b) { return b.mine && FIXED.indexOf(b.s) >= 0 && sn[b.id] !== b.s; });
    var asks = S.list.filter(function (b) { return b.mine && b.s === 'more'; });
    if (!fixed.length && !asks.length) { box.hidden = true; return; }
    box.hidden = false;
    if (fixed.length) {
      var c = el('div', 'fg-cheer-c ok');
      var seal = el('span', 'fg-seal'); seal.appendChild(icon('check')); c.appendChild(seal);
      var tx = el('div', 'fg-cheer-t');
      tx.appendChild(el('b', null, fixed.length === 1 ? 'あなたの報告が直りました' : 'あなたの報告が ' + fixed.length + ' つ直りました'));
      var ul = el('ul');
      fixed.forEach(function (b) {
        var li = el('li');
        var a = el('a', null, '#' + b.id + ' ' + (b.title || '伏せた報告'));
        a.href = '#b' + b.id;
        a.addEventListener('click', function (e) { e.preventDefault(); go('mine', b.id); });
        li.appendChild(a);
        li.appendChild(el('span', 'fg-pill-s s-' + b.s, ST[b.s].t));
        ul.appendChild(li);
      });
      tx.appendChild(ul);
      tx.appendChild(el('p', null, '知らせてくれて、ありがとうございました。'));
      c.appendChild(tx);
      var ok = el('button', 'fg-ghost', 'たしかに見た'); ok.type = 'button';
      ok.addEventListener('click', function () {
        var s2 = seen(); fixed.forEach(function (b) { s2[b.id] = b.s; });
        localStorage.setItem(SEEN, JSON.stringify(s2));
        c.classList.add('bye');
        setTimeout(cheer, RM ? 0 : 420);
      });
      c.appendChild(ok);
      box.appendChild(c);
      if (!RM) burst(seal);
    }
    if (asks.length) {
      var a2 = el('div', 'fg-cheer-c ask');
      var s3 = el('span', 'fg-seal'); s3.appendChild(icon('ask')); a2.appendChild(s3);
      var t2 = el('div', 'fg-cheer-t');
      t2.appendChild(el('b', null, '運営から質問が来ています'));
      t2.appendChild(el('p', null, '書き足すと、報告がもう一度「届いた」に戻ります。'));
      a2.appendChild(t2);
      var gb = el('button', 'fg-ghost', '答えに行く'); gb.type = 'button';
      gb.addEventListener('click', function () { go('mine', asks[0].id); });
      a2.appendChild(gb);
      box.appendChild(a2);
    }
  }
  function burst(node) {
    for (var i = 0; i < 14; i++) {
      var s = el('i', 'fg-spark');
      var a = (i / 14) * Math.PI * 2, r = 34 + Math.random() * 26;
      s.style.setProperty('--x', Math.cos(a) * r + 'px');
      s.style.setProperty('--y', Math.sin(a) * r + 'px');
      s.style.animationDelay = (Math.random() * 120) + 'ms';
      node.appendChild(s);
      setTimeout(s.remove.bind(s), 1200);
    }
  }

  function fixedRow() {
    var sec = $('.fg-fixed'), row = $('.fg-fixed-row');
    var list = S.list.filter(function (b) { return FIXED.indexOf(b.s) >= 0 && b.title; }).sort(function (a, b) { return b.s_at - a.s_at; }).slice(0, 6);
    sec.hidden = !list.length;
    row.textContent = '';
    list.forEach(function (b, i) {
      var c = el('button', 'fg-fx s-' + b.s);
      c.type = 'button';
      c.style.setProperty('--i', i);
      var sl = el('span', 'fg-fx-ic'); sl.appendChild(icon('check')); c.appendChild(sl);
      var tx = el('span', 'fg-fx-t');
      tx.appendChild(el('b', null, b.title));
      tx.appendChild(el('small', null, ST[b.s].t + (b.ref ? '・' + b.ref : '') + '・' + ago(b.s_at)));
      c.appendChild(tx);
      c.addEventListener('click', function () { go('list', b.id); });
      row.appendChild(c);
    });
  }

  // ───────── 一覧 ─────────
  function lists() {
    if (!S) return;
    var all = S.list.slice();
    var w = norm(word);
    var shown = all.filter(function (b) {
      if (filter === 'open' && OPEN.indexOf(b.s) < 0) return false;
      if (filter === 'fixed' && FIXED.indexOf(b.s) < 0) return false;
      if (filter === 'answered' && OPEN.concat(FIXED).indexOf(b.s) >= 0) return false;
      if (place && b.place !== place) return false;
      if (w && norm((b.title || '') + placeOf(b.place).title + '#' + b.id).indexOf(w) < 0) return false;
      return !b.hidden || (S.me && S.me.admin);
    });
    fill($('[data-list="list"]'), shown, filter === 'all' && !place && !w ? 'まだ報告はありません。見つけたら、いちばんに知らせてください。' : '合うものがありません。');
    var mine = all.filter(function (b) { return b.mine; });
    var mb = $('[data-list="mine"]');
    if (!S.me) {
      mb.textContent = '';
      var e = el('div', 'fg-empty');
      e.appendChild(el('p', null, 'ログインすると、自分の報告の進みが見られます。'));
      var b = el('button', 'fg-go sm', 'Discord でログイン'); b.classList.add('dc'); b.insertAdjacentHTML('afterbegin', '<svg aria-hidden="true" viewBox="0 0 24 24"><use href="#discord-logo"/></svg>'); b.type = 'button'; b.addEventListener('click', login);
      e.appendChild(b);
      mb.appendChild(e);
    } else fill(mb, mine, 'まだ報告していません。おかしな所を見つけたら「報告する」から。');
  }

  function fill(box, list, empty) {
    box.textContent = '';
    if (!list.length) { box.appendChild(el('p', 'fg-empty', empty)); return; }
    list.forEach(function (b, i) { var c = card(b); c.style.setProperty('--i', Math.min(i, 12)); box.appendChild(c); });
    reveal(box);
  }

  function card(b) {
    var fixed = FIXED.indexOf(b.s) >= 0, answered = !fixed && OPEN.indexOf(b.s) < 0;
    var c = el('article', 'fg-card s-' + b.s + (fixed ? ' is-fixed' : '') + (b.mine ? ' is-mine' : '') + (b.hidden ? ' is-hidden' : ''));
    c.setAttribute('data-id', b.id);
    // 上の行
    var top = el('header', 'fg-card-top');
    top.appendChild(el('span', 'fg-no dot', '#' + b.id));
    var pl = placeOf(b.place);
    var tag = el('span', 'fg-tag'); tag.appendChild(icon(pl.icon)); tag.appendChild(document.createTextNode(pl.title));
    top.appendChild(tag);
    if (b.urgent) top.appendChild(el('span', 'fg-tag hot', '急ぎ'));
    if (b.mine) top.appendChild(el('span', 'fg-tag me', 'あなた'));
    if (b.secret) { var lk = el('span', 'fg-tag lock'); lk.appendChild(icon('lock')); lk.appendChild(document.createTextNode('伏せた報告')); top.appendChild(lk); }
    if (b.hidden) top.appendChild(el('span', 'fg-tag op', '隠した'));
    top.appendChild(el('time', 'fg-ago', ago(b.at)));
    c.appendChild(top);
    var h = el('h3', 'fg-title', b.title || '悪用できそうなため、中身を伏せています');
    if (!b.title) h.classList.add('veil');
    c.appendChild(h);

    if (fixed) {
      var seal = el('div', 'fg-stamp');
      seal.appendChild(icon('check'));
      seal.appendChild(el('b', null, ST[b.s].t));
      c.appendChild(seal);
    }
    if (!answered) c.appendChild(track(b));
    else c.appendChild(answer(b));
    if (!answered && b.note) c.appendChild(note(b));

    // 下の行
    var foot = el('footer', 'fg-card-foot');
    if (!b.mine && S.me && !b.secret) {
      var sm = el('button', 'fg-same' + (b.sameMine ? ' on' : ''));
      sm.type = 'button';
      sm.setAttribute('aria-pressed', b.sameMine ? 'true' : 'false');
      sm.appendChild(icon('same'));
      sm.appendChild(el('span', null, 'わたしも'));
      sm.appendChild(el('em', null, b.same || ''));
      sm.addEventListener('click', function () { same(b, sm); });
      foot.appendChild(sm);
    } else if (b.same) {
      var sc = el('span', 'fg-same ro'); sc.appendChild(icon('same')); sc.appendChild(el('span', null, 'わたしも')); sc.appendChild(el('em', null, b.same));
      foot.appendChild(sc);
    } else if (!S.me && !b.secret) {
      var lg = el('button', 'fg-same'); lg.type = 'button'; lg.appendChild(icon('same')); lg.appendChild(el('span', null, 'わたしも'));
      lg.addEventListener('click', function () { toast('「わたしも」はログインしてから押せます。'); });
      foot.appendChild(lg);
    }
    var sp = el('span', 'fg-sp'); foot.appendChild(sp);
    var cp = el('button', 'fg-link'); cp.type = 'button'; cp.appendChild(icon('link')); cp.appendChild(el('span', null, 'リンク'));
    cp.addEventListener('click', function () {
      var u = location.origin + location.pathname + '#b' + b.id;
      (navigator.clipboard ? navigator.clipboard.writeText(u) : Promise.reject()).then(function () { toast('#' + b.id + ' のリンクを写しました。'); }, function () { toast(u); });
    });
    foot.appendChild(cp);
    if (b.did != null) {
      var more = el('button', 'fg-open'); more.type = 'button';
      more.setAttribute('aria-expanded', openCards[b.id] ? 'true' : 'false');
      more.appendChild(el('span', null, 'くわしく'));
      foot.appendChild(more);
      var det = detail(b);
      det.hidden = !openCards[b.id];
      more.addEventListener('click', function () {
        openCards[b.id] = !openCards[b.id];
        det.hidden = !openCards[b.id];
        more.setAttribute('aria-expanded', openCards[b.id] ? 'true' : 'false');
      });
      c.appendChild(foot);
      c.appendChild(det);
    } else c.appendChild(foot);
    return c;
  }

  function track(b) {
    var at = STEPS.indexOf(b.s);
    var t = el('div', 'fg-track s-' + b.s);
    t.setAttribute('role', 'img');
    t.setAttribute('aria-label', '進み：' + ST[b.s].t + '（5つのうち ' + (at + 1) + ' つ目）');
    t.style.setProperty('--p', at / (STEPS.length - 1));
    var bar = el('div', 'fg-track-bar'); bar.appendChild(el('i')); t.appendChild(bar);
    var ol = el('ol');
    STEPS.forEach(function (k, i) {
      var li = el('li', i < at ? 'past' : i === at ? 'now' : '');
      li.appendChild(el('i'));
      li.appendChild(el('span', null, ST[k].t));
      ol.appendChild(li);
    });
    t.appendChild(ol);
    var d = el('p', 'fg-track-d', ST[b.s].d + (b.added ? '（書き足しが届きました）' : ''));
    if (b.ref && FIXED.indexOf(b.s) >= 0) { d.appendChild(document.createTextNode(' ')); d.appendChild(el('code', null, b.ref)); }
    t.appendChild(d);
    return t;
  }

  function note(b) {
    var n = el('div', 'fg-note');
    n.appendChild(el('span', 'fg-note-by', '運営より'));
    n.appendChild(el('p', null, b.note));
    return n;
  }

  function answer(b) {
    var a = el('div', 'fg-ans');
    var ic = el('span', 'fg-ans-ic');
    ic.appendChild(icon(b.s === 'more' ? 'ask' : b.s === 'dup' ? 'same' : b.s === 'idea' ? 'spark' : b.s === 'desk' ? 'chat' : 'info'));
    a.appendChild(ic);
    var tx = el('div', 'fg-ans-t');
    tx.appendChild(el('b', null, ST[b.s].t));
    tx.appendChild(el('p', 'fg-ans-d', b.note || ST[b.s].d));
    var go2 = null;
    if (b.s === 'dup' && b.dup) { go2 = el('a', 'fg-ans-go', '#' + b.dup + ' を見る →'); go2.href = '#b' + b.dup; go2.addEventListener('click', function (e) { e.preventDefault(); go('list', b.dup); }); }
    if (b.s === 'idea') { go2 = el('a', 'fg-ans-go', '意見の広場で見る →'); go2.href = 'iken.html#ideas'; }
    if (b.s === 'desk') tx.appendChild(el('p', 'fg-ans-d sub', 'ゲームで /ticket、または Discord の相談所から。'));
    if (go2) tx.appendChild(go2);
    a.appendChild(tx);
    if (b.s === 'more' && b.mine) a.appendChild(addMore(b));
    return a;
  }

  function addMore(b) {
    var f = el('form', 'fg-addmore');
    var ta = el('textarea', 'fg-in'); ta.maxLength = 300; ta.placeholder = '質問への答えを書いてください'; ta.setAttribute('aria-label', '書き足す');
    var bt = el('button', 'fg-go sm', '書き足す'); bt.type = 'submit';
    f.appendChild(ta); f.appendChild(bt);
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      bt.disabled = true;
      api('/api/bug/more', { bug: b.id, body: ta.value }).then(function () { toast('書き足しました。もう一度、運営が見ます。'); return load(true); })
        .catch(function (er) { toast(er.message, true); bt.disabled = false; });
    });
    return f;
  }

  function detail(b) {
    var d = el('div', 'fg-detail');
    var dl = el('dl');
    function row(k, v) { if (!v) return; dl.appendChild(el('dt', null, k)); var dd = el('dd', null, v); dl.appendChild(dd); return dd; }
    row('起きたこと', b.saw);
    row('その前に', b.did);
    row('どうなるはず', b.want);
    row('回数', OFTEN[b.often]);
    row('版', ED[b.ed]);
    row('ゲームの名前', b.game);
    if (b.pic) {
      dl.appendChild(el('dt', null, '画面の写し'));
      var dd = el('dd'); var a = el('a', null, b.pic); a.href = b.pic; a.target = '_blank'; a.rel = 'noopener noreferrer nofollow'; dd.appendChild(a); dl.appendChild(dd);
    }
    row('書き足し', b.more);
    if (b.name) row('書いた人', b.name);
    d.appendChild(dl);
    if (b.mine && b.s === 'new' && !b.added) {
      var w = el('button', 'fg-ghost sm', '取り下げる'); w.type = 'button';
      w.addEventListener('click', function () {
        if (!confirm('#' + b.id + ' を取り下げますか？')) return;
        api('/api/bug/withdraw', { bug: b.id }).then(function () { toast('取り下げました。'); return load(true); }).catch(function (er) { toast(er.message, true); });
      });
      d.appendChild(w);
    }
    if (S.me && S.me.admin) d.appendChild(adminBox(b));
    return d;
  }

  function adminBox(b) {
    var f = el('form', 'fg-admin');
    f.appendChild(el('p', 'fg-admin-h', '運営：進みと答え'));
    var sel = el('select', 'fg-in sm'); sel.setAttribute('aria-label', '進み');
    Object.keys(ST).forEach(function (k) { var o = el('option', null, ST[k].t); o.value = k; if (k === b.s) o.selected = true; sel.appendChild(o); });
    var nt = el('input', 'fg-in sm'); nt.maxLength = 120; nt.placeholder = 'ひとこと（プレイヤーに見えます）'; nt.value = b.note || ''; nt.setAttribute('aria-label', 'ひとこと');
    var rf = el('input', 'fg-in sm'); rf.maxLength = 60; rf.placeholder = '版・PR・同じ報告の番号'; rf.value = b.ref || ''; rf.setAttribute('aria-label', '版や番号');
    var sv = el('button', 'fg-go sm', '決める'); sv.type = 'submit';
    var hd = el('button', 'fg-ghost sm', b.hidden ? '見せる' : '隠す'); hd.type = 'button';
    [sel, nt, rf, sv, hd].forEach(function (x) { f.appendChild(x); });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      api('/api/bug/mark', { bug: b.id, s: sel.value, note: nt.value, ref: rf.value }).then(function () { toast('#' + b.id + ' を「' + ST[sel.value].t + '」にしました。'); return load(true); }).catch(function (er) { toast(er.message, true); });
    });
    hd.addEventListener('click', function () {
      api('/api/bug/hide', { bug: b.id, hidden: !b.hidden }).then(function () { return load(true); }).catch(function (er) { toast(er.message, true); });
    });
    return f;
  }

  function same(b, btn) {
    var on = !b.sameMine;
    btn.disabled = true;
    return api('/api/bug/same', { bug: b.id, on: on }).then(function (d) {
      b.sameMine = on; b.same = d.same;
      btn.classList.toggle('on', on);
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      btn.querySelector('em').textContent = d.same || '';
      if (on && !RM) { btn.classList.remove('pop'); void btn.offsetWidth; btn.classList.add('pop'); }
      btn.disabled = false;
      return true;
    }).catch(function (e) { toast(e.message, true); btn.disabled = false; return false; });
  }

  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -6% 0px' }) : null;
  function reveal(box) { $$('.fg-card', box).forEach(function (c) { if (io && !RM) io.observe(c); else c.classList.add('in'); }); }

  // ───────── 知らせる（4つの段） ─────────
  var F = $('.fg-form');
  function form() {
    var g = function (n) { var e = F.elements[n]; return e ? (e.value || '').trim() : ''; };
    var r = function (n) { var e = F.querySelector('input[name="' + n + '"]:checked'); return e ? e.value : ''; };
    return { place: g('place'), kind: g('kind'), did: g('did'), saw: g('saw'), often: r('often'), ed: r('ed'), game: g('game'), urgent: F.elements.urgent.checked, secret: F.elements.secret.checked };
  }
  function len(s) { return Array.from(s).length; }
  function why(n) {
    var f = form();
    if (n === 1 && !f.place) return '場所を1つ選んでください';
    if (n === 2 && !f.kind) return '種類を1つ選んでください';
    if (n === 3) {
      if (len(f.saw) < 5) return '不具合の内容を5字以上で入力してください';
      if (f.game && !/^\.?[A-Za-z0-9_]{3,16}$/.test(f.game)) return 'ゲームの名前は英数字と _ の3〜16字';
    }
    return '';
  }
  function gate() {
    var w = why(step);
    var firstMissing = [1,2,3].find(function (n) { return why(n); }) || 4;
    $$('.fg-rail li button').forEach(function (b, i) { b.disabled = i + 1 > firstMissing; });
    if (step === 3 && form().game && !/^[.]?[a-zA-Z0-9_]{3,16}$/.test(form().game)) $('.fg-extra').open = true;
    $('.fg-next span').textContent = step === 3 ? '内容を確認する' : '次へ';
    $('.fg-next').hidden = step === 4 || (step <= 2 && !!w);
    F.querySelector('.fg-go span').textContent = S && S.me ? '報告を送る' : 'ログインして送る';
    $('.fg-next').disabled = !!w;
    $('.fg-why').textContent = step === 3 ? w : '';
    $$('.fg-cnt').forEach(function (c) {
      var n = c.getAttribute('data-for'), e = F.elements[n], mx = Number(e.getAttribute('maxlength'));
      c.textContent = len(e.value) + ' / ' + mx;
    });
  }
  function goStep(n, focus) {
    if (F.getAttribute('aria-busy') === 'true') return;
    step = n;
    $$('.fg-step').forEach(function (s) {
      var k = Number(s.getAttribute('data-step'));
      s.hidden = k !== n;
      if (k === n && !RM) { s.classList.remove('enter'); void s.offsetWidth; s.classList.add('enter'); }
    });
    $$('.fg-rail li').forEach(function (li) {
      var k = Number(li.getAttribute('data-step'));
      li.className = k < n ? 'past' : k === n ? 'now' : '';
      if (k === n) li.setAttribute('aria-current', 'step'); else li.removeAttribute('aria-current');
    });
    $('.fg-rail').style.setProperty('--p', (n - 1) / 3);
    F.dataset.step = n;
    var chosen = ['place','kind'].slice(0, n - 1).map(function (key) {
      return F.querySelector('[data-pick="' + key + '"] .fg-pick-t b').textContent;
    });
    $('.fg-context').hidden = n === 1 || n === 4;
    $('.fg-context').textContent = chosen.join('　／　');
    $('.pl-feedback').textContent = '';
    $('.fg-back').hidden = n === 1;
    $('.fg-next').hidden = n === 4;
    F.querySelector('.fg-go').hidden = n !== 4;
    if (n === 3) showMaybe();
    if (n === 4) review();
    if (n !== 1) openPick('place', false);
    if (n !== 2) openPick('kind', false);
    gate();
    saveDraft();
    if (focus) {
      var first = $('.fg-step[data-step="' + n + '"] textarea, .fg-step[data-step="' + n + '"] .fg-pick-btn');
      if (first) first.focus({ preventScroll: true });
      else $('.fg-legend').focus({preventScroll:true});
      var top = F.getBoundingClientRect().top + scrollY - 150;
      if (scrollY > top || F.getBoundingClientRect().top > 185) scrollTo({ top: Math.max(0, top), behavior:'instant' });
    }
  }

  var mt;
  function showMaybe() {
    if (!S) return;
    var box = $('.fg-maybe');
    var m = maybes();
    box.textContent = '';
    if (!m.known.length && !m.same.length) return;
    m.known.forEach(function (k) {
      var c = el('div', 'fg-mb known s-' + k.s);
      var ic = el('span', 'fg-mb-ic'); ic.appendChild(icon('info')); c.appendChild(ic);
      var tx = el('div', 'fg-mb-t');
      tx.appendChild(el('span', 'fg-mb-k', k.s === 'out' ? 'もしかして：灯原では直せないこと' : 'もしかして：よくある仕様'));
      tx.appendChild(el('b', null, k.t));
      tx.appendChild(el('p', null, k.a));
      var row = el('div', 'fg-mb-row');
      var yes = el('button', 'fg-go sm', 'これでした（送らない）'); yes.type = 'button';
      yes.addEventListener('click', function () { clearForm(); toast('解決してよかったです。また何かあれば、いつでもどうぞ。'); });
      var no = el('button', 'fg-ghost sm', 'ちがう。続ける'); no.type = 'button';
      no.addEventListener('click', function () { c.classList.add('bye'); setTimeout(function () { c.remove(); }, RM ? 0 : 300); });
      row.appendChild(yes); row.appendChild(no);
      tx.appendChild(row);
      c.appendChild(tx);
      box.appendChild(c);
    });
    if (m.same.length) {
      var s = el('div', 'fg-mb same');
      s.appendChild(el('span', 'fg-mb-k', 'もしかして：もう届いている報告'));
      m.same.forEach(function (b) {
        var r = el('div', 'fg-mb-same');
        var t = el('div');
        t.appendChild(el('b', null, '#' + b.id + ' ' + b.title));
        t.appendChild(el('small', 'fg-pill-s s-' + b.s, ST[b.s].t));
        r.appendChild(t);
        if (S.me) {
          var bt = el('button', 'fg-same' + (b.sameMine ? ' on' : '')); bt.type = 'button';
          bt.appendChild(icon('same')); bt.appendChild(el('span', null, b.sameMine ? 'わたしも済み' : 'これと同じ')); bt.appendChild(el('em', null, b.same || ''));
          bt.addEventListener('click', function () {
            if (b.sameMine) return;
            same(b, bt).then(function (ok) {
              if (!ok) return;
              toast('#' + b.id + ' に「わたしも」を足しました。');
              clearForm();
              lists();
              go('list', b.id);
            });
          });
          r.appendChild(bt);
        }
        s.appendChild(r);
      });
      s.appendChild(el('p', 'fg-help', '同じなら「これと同じ」を。ちがうなら、そのまま続けてください。'));
      box.appendChild(s);
    }
  }

  function review() {
    var f = form(), box = $('.fg-review');
    box.textContent = '';
    var c = el('div', 'fg-rv');
    var top = el('div', 'fg-rv-top');
    var pl = placeOf(f.place);
    var tg = el('span', 'fg-tag'); tg.appendChild(icon(pl.icon)); tg.appendChild(document.createTextNode(pl.title)); top.appendChild(tg);
    if (f.urgent) top.appendChild(el('span', 'fg-tag hot', '急ぎ'));
    if (f.secret) { var lk = el('span', 'fg-tag lock'); lk.appendChild(icon('lock')); lk.appendChild(document.createTextNode('ほかの人には伏せる')); top.appendChild(lk); }
    c.appendChild(top);
    var kd = PICK.kind && PICK.kind.items.filter(function (x) { return x.id === f.kind; })[0];
    c.appendChild(el('h3', 'fg-title', kd ? kd.t : ''));
    var dl = el('dl');
    [['起きたこと', f.saw], ['その前に', f.did], ['起こせるか', OFTEN[f.often]], ['版', ED[f.ed]], ['ゲームの名前', f.game]].forEach(function (x) {
      if (!x[1]) return; dl.appendChild(el('dt', null, x[0])); dl.appendChild(el('dd', null, x[1]));
    });
    c.appendChild(dl);
    var edit = el('div', 'fg-rv-edit');
    [['場所', 1], ['種類', 2], ['内容', 3]].forEach(function (x) {
      var b = el('button', 'fg-ghost sm', x[0] + 'を直す'); b.type = 'button';
      b.addEventListener('click', function () { goStep(x[1], true); });
      edit.appendChild(b);
    });
    c.appendChild(edit);
    box.appendChild(c);
    if (!f.secret) box.appendChild(el('p', 'fg-help', '報告の内容は一覧に公開されます。個人情報を書いていないか確認してください。'));
    if (!S || !S.me) box.appendChild(el('p', 'fg-help strong', '送るときに Discord でログインします（書いたものは残ります）。'));
  }

  function send(e) {
    e.preventDefault();
    if (step !== 4 || F.querySelector('.fg-go').disabled) return;
    for (var n = 1; n < 4; n++) if (why(n)) { goStep(n, true); return; }
    if (!S || !S.me) { login(); return; }
    var go3 = F.querySelector('.fg-go');
    go3.disabled = true;
    go3.classList.add('busy');
    F.setAttribute('aria-busy','true');
    $('.pl-feedback').textContent = '送信中…';
    api('/api/bug', form()).then(function (d) {
      lastId = d.id;
      clearForm(true);
      receipt(d.id);
      return load(true).catch(function () {
        $('.pl-error').hidden = false;
      });
    }).catch(function (er) {
      $('.pl-feedback').textContent = er.status === 401 ? 'ログインし直してください。内容は残ります。' :
        '送信できませんでした。' + (er.status ? er.message : '接続を確認して、もう一度お試しください。');
      if (er.status === 401) setTimeout(login, 900);
    }).finally(function () { F.removeAttribute('aria-busy'); go3.disabled = false; go3.classList.remove('busy'); });
  }

  function receipt(id) {
    var b = S.list.filter(function (x) { return x.id === id; })[0];
    var box = $('.fg-done');
    box.textContent = '';
    box.hidden = false;
    F.hidden = true;
    var c = el('div', 'fg-rc');
    var seal = el('span', 'fg-seal big'); seal.appendChild(icon('check')); c.appendChild(seal);
    c.appendChild(el('p', 'fg-kicker dot', 'RECEIVED'));
    c.appendChild(el('h3', 'disp', '#' + id + ' を受け取りました'));
    c.appendChild(el('p', 'fg-rc-d', '知らせてくれて、ありがとうございます。進みはこのページの「自分の報告」に出ます。直ったら、ここに灯りがともります。'));
    if (b) c.appendChild(track(b));
    var row = el('div', 'fg-rc-row');
    var m = el('button', 'fg-go', '自分の報告を見る'); m.type = 'button'; m.addEventListener('click', function () { go('mine', id); });
    var n = el('button', 'fg-ghost', 'もう一つ知らせる'); n.type = 'button';
    n.addEventListener('click', function () { box.hidden = true; F.hidden = false; goStep(1, true); });
    row.appendChild(m); row.appendChild(n);
    c.appendChild(row);
    box.appendChild(c);
    if (!RM) burst(seal);
    box.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' });
  }

  function saveDraft() {
    try { sessionStorage.setItem(DRAFT, JSON.stringify({ f: form(), step: step })); } catch (_) { /* だめなら残さない */ }
  }
  function restoreDraft() {
    var d;
    try { d = JSON.parse(sessionStorage.getItem(DRAFT) || 'null'); } catch (_) { d = null; }
    if (!d || !d.f) { goStep(1); return; }
    var f = d.f;
    ['did', 'saw', 'game'].forEach(function (n) { if (F.elements[n] && f[n]) F.elements[n].value = f[n]; });
    ['often', 'ed'].forEach(function (n) { var e = f[n] && F.querySelector('input[name="' + n + '"][value="' + f[n] + '"]'); if (e) e.checked = true; });
    if (f.place) choose('place', f.place, false);
    if (f.kind) choose('kind', f.kind, false);
    $('.fg-extra').open = !!(f.did || f.ed || f.often || f.game);
    F.elements.secret.checked = !!f.secret;
    F.elements.urgent.checked = !!f.urgent;
    var n = Math.max(1, Math.min(4, d.step || 1));
    for (var k = 1; k < n; k++) if (why(k)) { n = k; break; }
    goStep(n);
  }
  function clearForm(keep) {
    F.reset();
    F.elements.place.value = ''; F.elements.kind.value = ''; secretTouched = false;
    Object.keys(PICK).forEach(function (k) {
      var p = PICK[k];
      p.wrap.classList.remove('chosen');
      $$('.fg-opt', p.list).forEach(function (o) { o.setAttribute('aria-selected', 'false'); });
      p.wrap.querySelector('.fg-pick-ic').textContent = '';
      var t = p.wrap.querySelector('.fg-pick-t'); t.textContent = ''; t.appendChild(el('b', null, k === 'place' ? '場所を選ぶ' : '種類を選ぶ')); t.appendChild(el('small', null, '一覧から選ぶと次に進みます'));
    });
    try { sessionStorage.removeItem(DRAFT); } catch (_) {}
    $('.fg-extra').open = false;
    $('.fg-maybe').textContent = '';
    if (!keep) goStep(1, true); else { step = 1; }
  }

  F.addEventListener('input', function (e) {
    gate();
    saveDraft();
    if (e.target.name === 'saw' || e.target.name === 'did') { clearTimeout(mt); mt = setTimeout(showMaybe, 220); }
  });
  F.addEventListener('change', function (e) {
    if (e.target.name === 'secret') secretTouched = true;
    gate();
    saveDraft();
  });
  F.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && e.target.tagName === 'INPUT' && e.target.type !== 'radio' && e.target.type !== 'checkbox') {
      e.preventDefault();
      if (step < 4 && !why(step)) goStep(step + 1, true);
    }
  });
  $('.fg-next').addEventListener('click', function () { if (!why(step)) goStep(step + 1, true); });
  $('.fg-back').addEventListener('click', function () { goStep(Math.max(1, step - 1), true); });
  $$('.fg-rail li').forEach(function (li) {
    li.addEventListener('click', function () {
      if (!S) return;
      var k = Number(li.getAttribute('data-step'));
      for (var i = 1; i < k; i++) if (why(i)) return;
      goStep(k, true);
    });
  });
  F.addEventListener('submit', send);

  // ───────── 場所（知らせる・みんな・自分） ─────────
  function setView(v, push) {
    view = v;
    $$('.fg-panel').forEach(function (p) { p.hidden = p.getAttribute('data-view') !== v; });
    var segs = $$('.fg-seg button');
    segs.forEach(function (b) { b.setAttribute('aria-current', b.getAttribute('data-view') === v ? 'true' : 'false'); });
    if (push) history.replaceState(null, '', '#' + v);
    if (push && $('#fg-p-' + v).getBoundingClientRect().top < 90) $('#fg-p-' + v).scrollIntoView({behavior:'instant'});
  }
  function go(v, id) {
    setView(v, false);
    history.replaceState(null, '', id ? '#b' + id : '#' + v);
    if (!id) return;
    if (v === 'list') { filter = 'all'; place = ''; word = ''; $('.fg-find select').value = ''; $('.fg-find input').value = ''; chips(); lists(); }
    var c = $('#fg-p-' + v + ' .fg-card[data-id="' + id + '"]');
    if (!c) return;
    c.classList.add('in');
    if (c.querySelector('.fg-detail')) { openCards[id] = true; c.querySelector('.fg-detail').hidden = false; var o = c.querySelector('.fg-open'); if (o) o.setAttribute('aria-expanded', 'true'); }
    setTimeout(function () {
      c.scrollIntoView({ behavior: RM ? 'auto' : 'smooth', block: 'center' });
      c.classList.remove('flash'); void c.offsetWidth; c.classList.add('flash');
    }, 60);
  }
  $$('.fg-seg button').forEach(function (b) { b.addEventListener('click', function () { setView(b.getAttribute('data-view'), true); }); });

  addEventListener('hashchange', function () {
    var v = location.hash.slice(1);
    if (VIEWS.indexOf(v) >= 0) setView(v, true);
    else if (S && /^b[0-9]+$/.test(v)) go('list', Number(v.slice(1)));
  });

  function chips() { $$('.fg-chips button').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-f') === filter ? 'true' : 'false'); }); }
  $$('.fg-chips button').forEach(function (b) { b.addEventListener('click', function () { filter = b.getAttribute('data-f'); chips(); lists(); }); });
  $('.fg-find select').addEventListener('change', function (e) { place = e.target.value; lists(); });
  var st;
  $('.fg-find input').addEventListener('input', function (e) { clearTimeout(st); st = setTimeout(function () { word = e.target.value; lists(); }, 160); });

  // ───────── はじめ ─────────
  $('.pl-error button').onclick = function () { load().catch(function () {}); };
  $('.fg-legend').tabIndex = -1;
  F.querySelectorAll('.fg-pick-btn').forEach(function (b) { b.disabled = true; });
  gate();
  setView(view, false);
  load().then(function () {
    var h = location.hash.slice(1);
    if (h === view && !scrollY) $('.fg-bar').scrollIntoView({block:'start', behavior:'instant'});
    if (/^b\d+$/.test(h)) go(S.list.some(function (b) { return b.mine && b.id === Number(h.slice(1)); }) && view === 'mine' ? 'mine' : 'list', Number(h.slice(1)));
  }).catch(function () { /* 読みこめなかった：ページに出してある */ });
  // 開いたままなら、ときどき新しくする（直ったらすぐ灯るように）
  setInterval(function () {
    var a = document.activeElement;
    if (document.hidden || !S || (a && a.closest && a.closest('.fg-list, .fg-form'))) return; // 書いている途中は描き直さない
    load(true).catch(function () {});
  }, 90000);
})();
