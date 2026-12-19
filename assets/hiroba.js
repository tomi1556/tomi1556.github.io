// 広場（hiroba.html）・自分の帳面（techo.html）。受け取り役（意見の広場と同じ）と話す。
// 書いた字はすべて textContent で出す（HTML として読まない）。ログインの合言葉は意見の広場と同じ（iken_token）。
(function () {
  'use strict';
  var root = document.getElementById('hiroba');
  if (!root) return;
  var PAGE = root.getAttribute('data-page');
  var API = root.getAttribute('data-api') || '';
  var q = new URLSearchParams(location.search);
  if (q.get('api') && /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(q.get('api'))) API = q.get('api'); // 手元で試すときだけ
  var RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var KEY = 'iken_token';
  var STAGE = { think: '考え中', make: '作っている', ready: 'できた', done: '入った' };
  var KIND = { good: 'よい所', bad: '困った所', wish: 'こうしてほしい' };

  // ───────── ログインから戻ったとき ─────────
  (function () {
    var h = location.hash;
    if (h.indexOf('#iken_token=') === 0) localStorage.setItem(KEY, decodeURIComponent(h.slice(12)));
    if (h.indexOf('#iken_err=') === 0) {
      var e = h.slice(10);
      setTimeout(function () {
        toast(e === 'not_member' ? '灯原の Discord に入っている人だけ使えます。先に Discord に入ってください。' : e === 'cancel' ? 'ログインをやめました。' : 'ログインできませんでした。もう一度どうぞ。', true);
      }, 300);
    }
    if (h.indexOf('#iken_') === 0) history.replaceState(null, '', location.pathname + location.search);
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
        if (!r.ok) { var er = new Error(d.error || 'うまくいきませんでした。'); er.status = r.status; throw er; }
        return d;
      });
    });
  }
  function login() { location.href = API + '/auth/login?back=' + encodeURIComponent(location.origin + location.pathname + location.search); }
  function logout() { localStorage.removeItem(KEY); sessionStorage.removeItem('iken_draft'); sessionStorage.removeItem('fg_draft'); location.reload(); }

  // ───────── 小さな道具 ─────────
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function add(p) { for (var i = 1; i < arguments.length; i++) if (arguments[i]) p.appendChild(arguments[i]); return p; }
  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || root).querySelectorAll(s)); };
  var tt;
  function toast(msg, err) {
    var t = document.querySelector('.hb-toast') || document.body.appendChild(el('div', 'hb-toast'));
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
  function avatar(by) {
    var a = el('span', 'hb-av');
    if (by && by.avatar) a.style.backgroundImage = 'url("' + by.avatar.replace(/"/g, '') + '")';
    else if (by && by.anon) a.innerHTML = ICON.flame;
    else a.textContent = by && by.name ? Array.from(by.name)[0] : '？';
    a.setAttribute('aria-hidden', 'true');
    return a;
  }
  // ───────── 見えたら出す・灯す ─────────
  // 画面に入ったものから順に出す（同じときに入ったものは少しずつずらす）。出たときに、帯をのばし数を数える。
  var IO = !RM && 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    var k = 0;
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      IO.unobserve(e.target);
      show(e.target, Math.min(k++, 8) * 70);
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 }) : null;
  function show(n, delay) {
    n.style.transitionDelay = delay ? delay + 'ms' : '';
    n.classList.add('in');
    setTimeout(function () { kick(n); }, (delay || 0) + 120);
  }
  function reveal(nodes, now) {
    nodes.forEach(function (n) {
      if (n.classList.contains('in')) return;
      if (!IO || now) { n.classList.add('in'); kick(n); return; }
      IO.observe(n);
    });
    trailLayout();
  }
  function kick(n) {
    $$('[data-to]', n).forEach(function (f) { f.style.transform = 'translateX(' + (Number(f.getAttribute('data-to')) * 100 - 100) + '%)'; });
    $$('[data-n]', n).concat(n.hasAttribute('data-n') ? [n] : []).forEach(count);
  }
  /** 数え上げ（0 から目の数まで、はじめ速く終わりゆっくり）。 */
  function count(b) {
    var to = Number(b.getAttribute('data-n'));
    b.removeAttribute('data-n');
    if (RM || !(to > 0)) { b.textContent = to.toLocaleString(); return; }
    var t0 = performance.now(), dur = Math.min(1400, 600 + to * 8);
    (function step(t) {
      var x = Math.min(1, (t - t0) / dur), v = Math.round(to * (1 - Math.pow(2, -10 * x)));
      b.textContent = (x >= 1 ? to : v).toLocaleString();
      if (x < 1) requestAnimationFrame(step);
    })(t0);
  }
  /** 数を数え上げで出す札：はじめは 0 を見せ、出たときに数える。 */
  function num(tag, cls, n) {
    var b = el(tag, cls, RM ? Number(n).toLocaleString() : '0');
    if (!RM) b.setAttribute('data-n', String(n));
    return b;
  }

  // ───────── 火の粉（押したところから舞い上がる） ─────────
  function embers(x, y, n) {
    if (RM || !document.body.animate) return;
    for (var i = 0; i < (n || 12); i++) {
      var e = document.body.appendChild(el('i', 'hb-ember'));
      var dx = (Math.random() - 0.5) * 70, dy = -50 - Math.random() * 70, s = 0.6 + Math.random() * 0.9;
      var a = e.animate([
        { transform: 'translate(' + x + 'px,' + y + 'px) scale(' + s + ')', opacity: 1 },
        { transform: 'translate(' + (x + dx * 0.6) + 'px,' + (y + dy * 0.7) + 'px) scale(' + s * 0.9 + ')', opacity: 0.9, offset: 0.55 },
        { transform: 'translate(' + (x + dx) + 'px,' + (y + dy) + 'px) scale(.2)', opacity: 0 },
      ], { duration: 650 + Math.random() * 450, easing: 'cubic-bezier(.16,1,.3,1)' });
      a.onfinish = drop(e);
    }
  }
  function drop(node) { return function () { if (node.parentNode) node.parentNode.removeChild(node); }; }

  // ───────── 灯の道（見出しをつなぐ光の筋） ─────────
  var TR = null;
  function trail() {
    var heads = $$('.hb-ph, .hb-block > h2').map(function (h) { return h.classList.contains('hb-ph') ? h : h.parentNode; });
    if (!TR) {
      TR = { box: el('div', 'hb-trail'), line: el('i', 'hb-trail-line'), fill: el('i', 'hb-trail-fill'), nodes: [], heads: [], ys: [] };
      TR.box.setAttribute('aria-hidden', 'true');
      TR.line.appendChild(TR.fill);
      TR.box.appendChild(TR.line);
      root.insertBefore(TR.box, root.firstChild);
      var tick = false;
      addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(function () { tick = false; trailMove(); }); } }, { passive: true });
      addEventListener('resize', trailLayout);
      if ('ResizeObserver' in window) new ResizeObserver(trailLayout).observe(root);
    }
    TR.heads = heads;
    while (TR.nodes.length < heads.length) TR.nodes.push(TR.box.appendChild(el('i', 'hb-node')));
    while (TR.nodes.length > heads.length) { var x = TR.nodes.pop(); x.parentNode.removeChild(x); }
    trailLayout();
  }
  var lay = false;
  function trailLayout() {
    if (!TR || lay) return;
    lay = true;
    requestAnimationFrame(function () {
      lay = false;
      var rr = root.getBoundingClientRect(), ys = [], x = 0;
      TR.heads.forEach(function (h, i) {
        var hr = (h.querySelector('.hb-kicker') || h.firstElementChild || h).getBoundingClientRect();
        var gap = hr.left - rr.left;
        x = gap >= 64 ? gap - 34 : gap / 2;
        ys.push(hr.top - rr.top + hr.height / 2);
        TR.nodes[i].style.transform = 'translate(' + x + 'px,' + ys[i] + 'px)';
      });
      TR.ys = ys;
      var ok = ys.length > 1 && x >= 24; // 狭い画面では線を出さず、見出しだけ灯す
      TR.box.hidden = !ok;
      if (ok) TR.line.style.cssText = 'left:' + x + 'px;top:' + ys[0] + 'px;height:' + (ys[ys.length - 1] - ys[0]) + 'px';
      trailMove();
    });
  }
  function trailMove() {
    if (!TR || !TR.ys.length) return;
    var top = root.getBoundingClientRect().top, probe = innerHeight * 0.62 - top, ys = TR.ys;
    var p = RM ? 1 : Math.max(0, Math.min(1, (probe - ys[0]) / Math.max(1, ys[ys.length - 1] - ys[0])));
    if (innerHeight + scrollY >= document.documentElement.scrollHeight - 4) p = 1; // いちばん下まで来たら全部
    TR.fill.style.transform = 'scaleY(' + p + ')';
    var lastY = ys[0] + p * (ys[ys.length - 1] - ys[0]);
    ys.forEach(function (y, i) {
      if (TR.nodes[i].classList.contains('lit')) return;
      if (y > lastY + 1 && !(i === 0 && probe >= y)) return;
      TR.nodes[i].classList.add('lit');
      TR.heads[i].classList.add('lit');
    });
  }

  // ───────── 絵（線の絵。色は文字の色） ─────────
  function line(d) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>'; }
  var ICON = {
    bug: line('M8.5 8.5a3.5 3.5 0 0 1 7 0M7 10.5h10v4a5 5 0 0 1-10 0zM12 10.5V19.5M4 12h3M17 12h3M4.5 17.5l2.6-1.3M19.5 17.5l-2.6-1.3M5 7l2.4 2M19 7l-2.4 2'),
    quill: line('M20 4c-6 0-11 4-13 11l-2 5 5-2c7-2 10-8 10-14zM7 15c2-1 5-3 7-6M4 20.5h16'),
    chat: line('M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12zM8.5 12h.01M12 12h.01M15.5 12h.01'),
    book: line('M4 4.5h6a2 2 0 0 1 2 2V20a2 2 0 0 0-2-2H4zM20 4.5h-6a2 2 0 0 0-2 2V20a2 2 0 0 1 2-2h6z'),
    house: line('M3 11l9-7.5 9 7.5M5.5 9.5V20h13V9.5M10 20v-5h4v5'),
    link: line('M10 14a4.5 4.5 0 0 0 6.4 0l3.2-3.2a4.5 4.5 0 0 0-6.4-6.4L12 5.6M14 10a4.5 4.5 0 0 0-6.4 0l-3.2 3.2a4.5 4.5 0 0 0 6.4 6.4l1.2-1.2'),
    out: line('M14 4h5v16h-5M10 8l-4 4 4 4M6 12h10'),
    check: line('M5 12.5l4.5 4.5L19 7.5'),
    wait: line('M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2'),
    path: line('M7 21c0-4 3-5 5-7s3-4 1-7M8 6.5h.01M5 10h.01M17 4h.01M18 17.5h.01M15 20.5h.01'),
    people: line('M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM2.5 20c.6-3.5 3.2-5.5 6.5-5.5s5.9 2 6.5 5.5M16 4.5a3.5 3.5 0 0 1 0 6.5M18 14.5c2 .6 3.2 2.5 3.5 5.5'),
    lantern: line('M9 3h6M12 3v2M7 5h10l-1 13H8zM9 21h6M12 18v3M12 9c1.6 1.9 2.1 3.1 2.1 4.1a2.1 2.1 0 0 1-4.2 0c0-1 .5-2.2 2.1-4.1z'),
    moon: line('M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z'),
    fest: line('M4 21V8l8-5 8 5v13M4 12h16M9 21v-5h6v5'),
    quill: line('M20 4c-6 0-11 4-13 11l-2 5 5-2c7-2 10-8 10-14zM7 15c2-1 5-3 7-6M4 20.5h16'),
    flame: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 22c3.9 0 6.5-2.7 6.5-6.3 0-2.9-1.7-4.9-2.9-6.6-.7 1.7-1.7 2.6-2.7 2.6 0-2.9-1-5.6-3.6-8.2 0 3.9-4.3 6.6-4.3 11.6C5 18.8 8.1 22 12 22z"/></svg>',
  };
  $$('[data-ic]').forEach(function (n) { n.innerHTML = ICON[n.getAttribute('data-ic')] || ''; });

  // ───────── 自分（上の帯） ─────────
  function meBar(me, note) {
    var box = $('[data-me]');
    if (!box) return;
    box.textContent = '';
    if (!me) {
      var b = el('button', 'hb-btn dc');
      b.type = 'button';
      b.innerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24"><use href="#discord-logo"/></svg>';
      b.appendChild(el('span', null, 'Discord でログイン'));
      b.addEventListener('click', login);
      add(box, add(el('div', 'hb-me-l'), el('b', null, 'ログインすると'), el('span', null, note || '運営の問いに回答でき、自分の帳面を開けます。')), b);
      return;
    }
    var out = el('button', 'hb-btn ghost sm');
    out.type = 'button';
    out.innerHTML = ICON.out;
    out.appendChild(el('span', null, 'ログアウト'));
    out.addEventListener('click', logout);
    add(box, add(el('div', 'hb-me-l'), avatar(me), add(el('div'), el('b', null, me.name), el('span', null, me.admin ? '運営' : 'ログイン中'))), out);
  }

  // ───────── 広場 ─────────
  var ME = null;
  function hub() {
    var who = token() ? api('/api/me').then(function (d) { return d; }, function () { return null; }) : Promise.resolve(null);
    who.then(function (d) {
      ME = d && d.me;
      meBar(ME);

      loadPolls();
      loadRoad();
    });
    reveal($$('.hb-tier'));
    trail();
    loadWorld();
    api('/api/wall').then(function (w) {
      var box = $('[data-wall]');
      box.textContent = '';
      if (!w.makers.length) { box.appendChild(el('p', 'hb-empty', 'まだだれもいません。最初の一人は、あなたかもしれません。')); return; }
      w.makers.forEach(function (m) {
        box.appendChild(add(el('div', 'hb-maker'), avatar({ name: m.name, avatar: m.avatar, anon: m.anon }), add(el('div'), el('b', null, m.name), el('small', null, '「' + m.title + '」'))));
      });
      reveal($$('.hb-maker'));
    }, function () { $('[data-wall]').textContent = '読みこめませんでした。'; });
  }

  // 灯原のいま
  var RK = { week: '今週の点', akashi: '実績の点', waza: '技', fish: '灯魚の図鑑', sato: '里の大きさ' };
  function loadWorld() {
    api('/api/world').then(function (w) {
      var box = $('[data-world]');
      box.textContent = '';
      var g = w.game, h = w.hiroba || {};
      var tiles = el('div', 'hb-tiles');
      // 札は「印と名前」の行・大きな数（折り返さない）・小さな説明の3段
      function tile(ic, big, label, sub, cls, unit) {
        var t = el('div', 'hb-tile' + (cls ? ' ' + cls : ''));
        var i = el('span', 'hb-tile-ic');
        i.innerHTML = ICON[ic] || '';
        var v = add(el('div', 'hb-tile-v'), typeof big === 'number' ? num('b', null, big) : el('b', null, big), unit ? el('em', null, unit) : null);
        add(t, add(el('div', 'hb-tile-h'), i, el('span', null, label)), v, sub ? el('small', null, sub) : null);
        tiles.appendChild(t);
      }
      if (g) {
        tile('people', g.online || 0, '遊んでいる人', g.max ? g.max + ' 人まで入れます' : '', '', '人');
        if (g.night) {
          var n = g.night;
          tile('moon', String(n.number), n.blood ? '朱月の夜' : n.night ? 'いまは夜' : 'いまは昼', (n.night ? '夜明けまで ' : '夜まで ') + n.minutes + ' 分' + (n.blood ? '' : '・朱月まで ' + n.untilBlood + ' 夜'), n.blood ? 't-blood' : n.night ? 't-night' : 't-day', '夜目');
        }
        if (g.lanterns != null) tile('lantern', Number(g.lanterns), 'ともる灯籠', 'みんなが置いた数', '', '基');
        if (g.festival) {
          // 「祭の夜（灯取り合戦・夜明けまで・灯籠かけっこ）」は、大きく日にち、小さく遊びの名前
          var f = g.festival, gm = /^(.*?)（(.*)）$/.exec(f.game || ''), games = gm ? gm[2] : (f.game || '');
          if (f.phase && f.phase !== 'IDLE') tile('fest', 'いま', '夜祭', games, 't-live', '開いています');
          else if (f.next) {
            var d = new Date(f.next * 1000);
            tile('fest', (d.getMonth() + 1) + '/' + d.getDate(), '次の夜祭', games, '', '（' + '日月火水木金土'[d.getDay()] + '）' + d.getHours() + ':' + String(d.getMinutes()).padStart(2, '0'));
          } else tile('fest', '–', '次の夜祭', games);
        }
      }
      tile('quill', h.ideas || 0, 'みんなの案', '公式 ' + (h.official || 0) + '・入った ' + (h.done || 0), '', 'つ');
      box.appendChild(tiles);
      if (g && g.ranking) {
        var rk = el('div', 'hb-ranks');
        Object.keys(RK).forEach(function (k) {
          var rows = g.ranking[k];
          if (!rows || !rows.length) return;
          var ol = el('ol');
          rows.forEach(function (r) { ol.appendChild(add(el('li'), el('span', null, r.name), el('b', null, String(r.value)))); });
          rk.appendChild(add(el('div', 'hb-rank'), el('h3', null, RK[k]), ol));
        });
        if (rk.childNodes.length) box.appendChild(rk);
      }
      box.appendChild(el('p', 'hb-note', g ? ago(w.at) + 'の灯原。' : 'ゲームからまだ届いていません。'));
      reveal($$('.hb-tile, .hb-rank'));
    }, function () { $('[data-world]').textContent = '読みこめませんでした。'; });
  }

  // 運営からの問い
  var pollsShown = false;
  function loadPolls() {
    api('/api/polls').then(function (d) {
      var box = $('[data-polls]');
      var again = pollsShown;
      pollsShown = true;
      box.textContent = '';
      if (d.admin) box.appendChild(pollForm());
      if (!d.polls.length) { box.appendChild(el('p', 'hb-empty', 'いまは問いがありません。')); return; }
      d.polls.forEach(function (p) {
        var c = el('article', 'hb-poll' + (p.open ? '' : ' closed'));
        var head = add(el('header'), el('h3', null, p.q), el('small', null, p.open ? 'しめきり ' + left(p.closes) + '・' + p.total + ' 人が答えた' : 'しめきった・' + p.total + ' 人が答えた'));
        c.appendChild(head);
        var ul = el('div', 'hb-opts');
        var max = p.counts ? Math.max.apply(null, p.counts.concat([1])) : 1;
        p.opts.forEach(function (o, i) {
          var b = el('button', 'hb-opt' + (p.mine === i ? ' mine' : '') + (p.counts && p.counts[i] === max && p.total ? ' top' : ''));
          b.type = 'button';
          b.disabled = !p.open;
          b.setAttribute('aria-pressed', p.mine === i ? 'true' : 'false');
          var fill = el('i', 'hb-opt-fill');
          add(b, fill, el('span', null, o));
          if (p.counts) {
            var pct = p.total ? Math.round(p.counts[i] * 100 / p.total) : 0;
            b.appendChild(el('b', null, pct + '%'));
            fill.setAttribute('data-to', String(pct / 100));
          }
          b.addEventListener('click', function (ev) {
            if (!token()) { login(); return; }
            var br = b.getBoundingClientRect();
            embers(ev.clientX || br.left + 40, ev.clientY || br.top + br.height / 2);
            if (p.pending) return;
            p.pending = true;
            api('/api/vote', { poll: p.id, choice: i }).then(function () { toast(p.mine == null ? '答えました。' : '選び直しました。'); loadPolls(); }, function (e) { p.pending = false; toast(e.message, true); });
          });
          ul.appendChild(b);
        });
        c.appendChild(ul);
        if (p.open && !p.counts) c.appendChild(el('p', 'hb-note', '答えると、みんなの答えが見られます。'));
        if (d.admin && p.open) {
          var x = el('button', 'hb-link-btn', 'しめきる（運営）');
          x.type = 'button';
          x.addEventListener('click', function () { api('/api/poll/close', { poll: p.id }).then(loadPolls, function (e) { toast(e.message, true); }); });
          c.appendChild(x);
        }
        box.appendChild(c);
      });
      reveal($$('.hb-poll'), again);
    }, function () { $('[data-polls]').textContent = '読みこめませんでした。'; });
  }
  function left(t) {
    var d = t - Date.now() / 1000;
    if (d < 3600) return 'あと ' + Math.max(1, Math.floor(d / 60)) + ' 分';
    if (d < 86400) return 'あと ' + Math.floor(d / 3600) + ' 時間';
    return 'あと ' + Math.floor(d / 86400) + ' 日';
  }
  function pollForm() {
    var f = el('form', 'hb-form hb-pollform');
    var open = el('button', 'hb-btn ghost sm', '問いを出す（運営）');
    open.type = 'button';
    var body = el('div', 'hb-pf');
    body.hidden = true;
    var q = el('input', 'hb-in'); q.maxLength = 120; q.placeholder = '問い（60字まで）'; q.setAttribute('aria-label', '問い');
    var opts = el('textarea', 'hb-in'); opts.placeholder = '答え（1行に1つ・2〜6つ・30字まで）'; opts.setAttribute('aria-label', '答え');
    var days = el('input', 'hb-in'); days.type = 'number'; days.min = 1; days.max = 30; days.value = 7; days.setAttribute('aria-label', '何日'); days.className = 'hb-in short';
    var go = el('button', 'hb-btn sm', '出す'); go.type = 'submit';
    add(body, q, opts, add(el('div', 'hb-row'), add(el('label', 'hb-lab'), el('span', null, '日数 '), days), go));
    add(f, open, body);
    open.addEventListener('click', function () { body.hidden = !body.hidden; if (!body.hidden) q.focus(); });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      go.disabled = true;
      api('/api/poll', { q: q.value, opts: opts.value.split('\n'), days: Number(days.value) }).then(function () { toast('問いを出しました。'); loadPolls(); }, function (er) { toast(er.message, true); go.disabled = false; });
    });
    return f;
  }

  // 案の歩み
  function loadRoad() {
    api('/api/roadmap').then(function (d) {
      var box = $('[data-road]');
      box.textContent = '';
      d.stages.forEach(function (st, si) {
        var col = el('div', 'hb-col st-' + st);
        var list = d.ideas.filter(function (i) { return i.stage === st; });
        col.appendChild(add(el('h3'), el('span', 'hb-col-n disp', String(si + 1)), el('span', null, STAGE[st]), el('em', null, String(list.length))));
        if (!list.length) col.appendChild(el('p', 'hb-empty', st === 'done' ? 'まだありません。' : 'いまはありません。'));
        list.forEach(function (i) {
          var c = el('article', 'hb-card' + (i.mineOwn ? ' mine' : ''));
          add(c, el('h4', null, i.title), i.note ? el('p', 'hb-card-note', i.note) : null, i.reply ? el('p', 'hb-reply', '運営より：' + i.reply) : null,
            add(el('div', 'hb-card-m'), avatar(i.by), el('span', null, i.by.name), el('small', null, '灯り ' + i.lights + '・' + ago(i.stageAt))));
          if (d.admin) {
            var ctl = el('div', 'hb-card-op');
            var note = el('input', 'hb-in sm');
            note.maxLength = 160; note.placeholder = 'ひとこと（80字まで）'; note.value = i.note; note.setAttribute('aria-label', 'ひとこと');
            ctl.appendChild(note);
            d.stages.forEach(function (s2) {
              var b = el('button', 'hb-link-btn' + (s2 === st ? ' on' : ''), STAGE[s2]);
              b.type = 'button';
              b.addEventListener('click', function () { api('/api/stage', { idea: i.id, stage: s2, note: note.value }).then(function () { toast('進めました。'); loadRoad(); }, function (e) { toast(e.message, true); }); });
              ctl.appendChild(b);
            });
            c.appendChild(ctl);
          }
          col.appendChild(c);
        });
        box.appendChild(col);
      });
      reveal($$('.hb-col'));
    }, function () { $('[data-road]').textContent = '読みこめませんでした。'; });
  }

  // ───────── 自分の帳面 ─────────
  /** 灯り・わかる・返信・運営の返事を、Discord の DM で受け取るか。押すとすぐ切りかわる。 */
  function dmRow(on) {
    var row = el('div', 'hb-dm' + (on ? ' on' : ''));
    var sw = el('button', 'hb-sw');
    sw.type = 'button';
    sw.setAttribute('role', 'switch');
    var txt = el('div');
    function draw() {
      row.classList.toggle('on', on);
      sw.setAttribute('aria-checked', on ? 'true' : 'false');
      sw.setAttribute('aria-label', 'Discord の DM で知らせる');
      txt.textContent = '';
      add(txt, el('b', null, on ? 'Discord の DM で知らせます' : 'Discord の DM では知らせません'),
        el('small', null, '自分の案・声・報告に、灯り・わかる・返信・運営の返事がついたとき（1分ごとにまとめて）。'));
    }
    sw.appendChild(el('i'));
    sw.addEventListener('click', function () {
      sw.disabled = true;
      api('/api/dm', { on: !on }).then(function (r) { on = !!r.dm; draw(); toast(on ? 'DM で知らせます。' : 'DM の知らせを止めました。'); },
        function (e) { toast(e.message, true); }).then(function () { sw.disabled = false; });
    });
    draw();
    return add(row, txt, sw);
  }

  function techo() {
    var box = $('[data-techo]');
    if (!token()) {
      meBar(null, '自分の帳面は、ログインした人だけが見られます。');
      box.textContent = '';
      return;
    }
    api('/api/me').then(function (d) {
      meBar(d.me);
      box.textContent = '';
      // つながり
      var link = el('div', 'hb-link' + (d.game ? ' ok' : ''));
      link.innerHTML = d.game ? ICON.check : ICON.link;
      add(link, add(el('div'), el('b', null, d.game ? 'ゲームとつながっています：' + d.game : 'ゲームとまだつながっていません'),
        el('small', null, d.game ? 'お礼はゲームに届きます（入っていないときは、次に入ったときに）。' : 'ゲームの中で /link をすると、お礼を受け取れます。つなぐまで、お礼はここで待っています。')));
      box.appendChild(link);
      // Discord の DM での知らせ（受け取り役 1.11.0〜）
      if (typeof d.me.dm === 'boolean') box.appendChild(dmRow(d.me.dm));
      // ゲームの自分
      if (d.profile) box.appendChild(gameBlock(d.profile));
      // 数
      box.appendChild(add(el('div', 'hb-nums'),
        add(el('div', 'hb-num'), num('b', null, d.posts + d.votes), el('span', null, '声・案・答え')),
        add(el('div', 'hb-num'), num('b', null, d.reacts), el('span', null, '集まった灯り')),
        add(el('div', 'hb-num'), num('b', null, d.rewards.length), el('span', null, '届いたお礼'))));
      // 段
      var steps = el('ol', 'hb-steps');
      d.steps.forEach(function (s, i) {
        var li = el('li', 'hb-step' + (s.done ? ' done' : '') + (i === 2 ? ' gold' : ''));
        var bar = el('i', 'hb-bar');
        var fill = el('i');
        bar.appendChild(fill);
        add(li, el('span', 'hb-step-n disp', ['一', '二', '三'][i]), add(el('div'), el('b', null, s.title), el('small', null, s.done ? 'とどいた' : 'あと ' + (s.need - s.have) + ' の' + s.unit)), bar);
        steps.appendChild(li);
        fill.setAttribute('data-to', String(Math.min(1, s.have / s.need)));
      });
      box.appendChild(add(el('section', 'hb-block'), el('h2', 'disp', 'お礼の段'), steps));
      // お礼
      var rw = el('ul', 'hb-list');
      if (!d.rewards.length) rw.appendChild(el('li', 'hb-empty', 'まだありません。意見の広場で、声か案を一つ出してみてください。'));
      d.rewards.forEach(function (r) {
        var st = el('span', 'hb-tag' + (r.delivered ? ' ok' : ''));
        st.innerHTML = r.delivered ? ICON.check : ICON.wait;
        st.appendChild(el('span', null, r.delivered ? 'ゲームで渡した' : d.game ? 'まもなく届く' : 'つなぐと受け取れる'));
        rw.appendChild(add(el('li', 'hb-item'), add(el('div'), el('b', null, '称号「' + r.title + '」' + (r.coins ? '＋灯銭 ' + r.coins : '')), el('small', null, ago(r.at))), st));
      });
      box.appendChild(add(el('section', 'hb-block'), el('h2', 'disp', '届いたお礼'), rw));
      // 案
      var il = el('ul', 'hb-list');
      if (!d.ideas.length) il.appendChild(el('li', 'hb-empty', 'まだ案はありません。'));
      d.ideas.forEach(function (i) {
        var tags = el('div', 'hb-tags');
        if (i.official) tags.appendChild(el('span', 'hb-tag gold', '公式・' + (STAGE[i.stage] || '考え中')));
        if (i.withdrawn) tags.appendChild(el('span', 'hb-tag', '取り下げた'));
        if (i.anon) tags.appendChild(el('span', 'hb-tag', '名を伏せて'));
        if (i.hidden) tags.appendChild(el('span', 'hb-tag err', '隠された'));
        var a = el('div', 'hb-item');
        if (!i.withdrawn && !i.official) {
          var wd = el('button', 'hb-link-btn sm', '取り下げる');
          wd.type = 'button';
          wd.addEventListener('click', function () {
            if (!wd.classList.contains('sure')) { wd.classList.add('sure'); wd.textContent = 'もう一度押すと取り下げます'; return; }
            api('/api/withdraw', { idea: i.id }).then(function () { toast('取り下げました。'); techo(); }, function (e) { toast(e.message, true); });
          });
          tags.appendChild(wd);
        }
        var tt = el('b', null, i.title);
        if (!i.withdrawn && !i.hidden) { tt = add(el('b'), el('a', 'hb-to', i.title)); tt.firstChild.href = 'iken.html#idea/' + i.id; }
        il.appendChild(add(a, add(el('div'), tt, el('small', null, ago(i.at) + '・灯り ' + i.lights + '・ひとこと ' + i.comments), i.reply ? el('p', 'hb-reply', '運営より：' + i.reply) : null), tags));
      });
      box.appendChild(add(el('section', 'hb-block'), el('h2', 'disp', '出した案'), il));
      // 声
      var vl = el('ul', 'hb-list');
      if (!d.voices.length) vl.appendChild(el('li', 'hb-empty', 'まだ声はありません。'));
      d.voices.forEach(function (v) {
        var a = el('a', 'hb-item link');
        a.href = 'iken.html#voice/' + encodeURIComponent(v.feat) + '/' + v.id;
        var tags = el('div', 'hb-tags');
        tags.appendChild(el('span', 'hb-tag k-' + v.kind, KIND[v.kind] || ''));
        if (v.anon) tags.appendChild(el('span', 'hb-tag', '名を伏せて'));
        if (v.hidden) tags.appendChild(el('span', 'hb-tag err', '隠された'));
        var VST = { look: '考えています', plan: '直します', done: '改善しました', keep: 'このままにします' };
        if (v.state) tags.appendChild(el('span', 'hb-tag' + (v.state === 'done' ? ' ok' : ''), VST[v.state] || ''));
        var inner = add(el('div'), el('b', null, v.featName), el('p', null, v.body));
        if (v.reply) inner.appendChild(el('p', 'hb-reply', '運営より：' + v.reply));
        inner.appendChild(el('small', null, ago(v.at) + '・わかる ' + v.agrees + (v.replies ? '・返信 ' + v.replies + '件' : '')));
        vl.appendChild(add(a, inner, tags));
      });
      box.appendChild(add(el('section', 'hb-block'), el('h2', 'disp', 'いまの機能への声'), vl));
      reveal($$('.hb-block, .hb-link, .hb-nums'));
      trail();
    }, function (e) {
      if (e.status === 401) { meBar(null, '自分の帳面は、ログインした人だけが見られます。'); box.textContent = ''; return; }
      box.textContent = '';
      box.appendChild(el('p', 'hb-empty', '読みこめませんでした。少しあとでもう一度。'));
    });
  }

  /** ゲームの自分（Hiroba が送ったようす）。ある所だけ出す。 */
  function gameBlock(p) {
    var g = el('div', 'hb-game');
    function cell(label, big, sub) { g.appendChild(add(el('div', 'hb-gc'), el('span', null, label), el('b', null, big), sub ? el('small', null, sub) : null)); }
    var ak = p.akashi || {}, wz = p.hiwaza || {}, hm = p.himon || {}, hs = p.hisato || {}, hg = p.higoyomi || {}, tm = p.tomoshibi || {};
    if (ak.rank) cell('位', ak.rank, (ak.points || 0) + ' 点' + (ak.title ? '・称号「' + ak.title + '」' : ''));
    if (tm.lanterns != null) cell('灯籠', tm.lanterns + ' 基', '');
    if (ak.done != null) cell('実績', ak.done + ' / ' + ak.total, '');
    if (wz.topPath) cell('技', wz.topPath + ' Lv' + wz.topLevel, '合計 ' + wz.total);
    if (wz.fish != null) cell('灯魚の図鑑', wz.fish + ' / ' + wz.fishTotal + ' 種', '');
    if (hm.found != null) cell('紋', hm.found + ' / ' + hm.total + ' 種', '');
    if (hs.sato) cell('里', hs.sato, [hs.grade, hs.job].filter(Boolean).join('・'));
    if (hg.week != null) cell('今週の点', hg.week + (hg.cap ? ' / ' + hg.cap : ''), hg.seasonName ? hg.seasonName + ' ' + hg.season + ' 点' : '');
    if (ak.nights != null) cell('越えた夜', ak.nights + ' 夜', ak.playMinutes ? Math.floor(ak.playMinutes / 60) + ' 時間あそんだ' : '');
    return add(el('section', 'hb-block'), add(el('h2', 'disp'), document.createTextNode('ゲームの自分'), el('small', null, ago(p.at) + 'の記録')), g);
  }

  if (PAGE === 'hub') hub();
  else if (PAGE === 'techo') techo();
})();
