// 意見の広場（iken.html）。受け取り役（Cloudflare Workers）と話す。書いた字はすべて textContent で出す（HTML として読まない）。
(function () {
  'use strict';
  var root = document.getElementById('iken');
  if (!root) return;
  var API = root.getAttribute('data-api') || '';
  var q = new URLSearchParams(location.search);
  if (q.get('api') && /^https?:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(q.get('api'))) API = q.get('api'); // 手元で試すときだけ
  var RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var KEY = 'iken_token';
  var S = null; // いまの中身
  var sort = 'lights';
  var openThreads = {};

  // ログインから戻ったとき：#iken_token=… を受け取って、URL から消す
  (function () {
    var h = location.hash;
    if (h.indexOf('#iken_token=') === 0) localStorage.setItem(KEY, decodeURIComponent(h.slice(12)));
    if (h.indexOf('#iken_err=') === 0) {
      var e = h.slice(10);
      setTimeout(function () {
        toast(e === 'not_member' ? '灯原の Discord に入っている人だけ書けます。先に Discord に入ってください。' : e === 'cancel' ? 'ログインをやめました。' : 'ログインできませんでした。もう一度どうぞ。', true);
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
        if (r.status === 401 && t) { localStorage.removeItem(KEY); }
        if (!r.ok) throw new Error(d.error || 'うまくいきませんでした。');
        return d;
      });
    });
  }

  // ───────── 小さな道具 ─────────
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  var $ = function (s) { return root.querySelector(s); };
  var tt;
  function toast(msg, err) {
    var t = document.querySelector('.ik-toast') || document.body.appendChild(el('div', 'ik-toast'));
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
    var a = el('span', 'ik-av' + (small ? ' sm' : ''));
    if (by && by.avatar) a.style.backgroundImage = 'url("' + by.avatar.replace(/"/g, '') + '")';
    else a.textContent = (by && by.name ? Array.from(by.name)[0] : '？');
    a.setAttribute('aria-hidden', 'true');
    return a;
  }
  function tween(node, to, digits) {
    var from = parseFloat(node.getAttribute('data-v') || '0');
    node.setAttribute('data-v', to);
    if (RM || from === to) { node.textContent = to.toFixed(digits); return; }
    var t0 = performance.now(), dur = 700;
    (function step(t) {
      var k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      node.textContent = (from + (to - from) * e).toFixed(digits);
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }
  function sparks(btn) {
    if (RM) return;
    for (var i = 0; i < 8; i++) {
      var s = el('i', 'ik-spark'), a = (Math.PI * 2 * i) / 8, r = 22 + Math.random() * 14;
      s.style.setProperty('--x', Math.cos(a) * r + 'px');
      s.style.setProperty('--y', Math.sin(a) * r + 'px');
      btn.appendChild(s);
      setTimeout(s.remove.bind(s), 750);
    }
  }
  var STAR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5l2.9 6.1 6.6.8-4.9 4.5 1.3 6.6L12 17.2l-5.9 3.3 1.3-6.6L2.5 9.4l6.6-.8z"/></svg>';
  var LAMP = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M12 4h8v3h-8z" fill="currentColor"/><path d="M9 8h14l-1 16H10z" fill="none" stroke="currentColor" stroke-width="2"/><path class="fl" d="M16 11c2.5 3 3.5 5.5 3.5 7.5a3.5 3.5 0 0 1-7 0c0-2 1-4.5 3.5-7.5z"/><path d="M8 25h16v3H8z" fill="currentColor"/></svg>';

  // ───────── 描く ─────────
  function render() {
    renderStats();
    renderBar();
    renderTopics();
    renderIdeas();
  }

  function renderStats() {
    var days = S.deadline ? Math.max(0, Math.ceil((Date.parse(S.deadline + 'T23:59:59+09:00') - Date.now()) / 86400000)) : null;
    var $d = function (s) { return document.querySelector(s); }; // 数は上の夜空（#iken の外）にある
    tween($d('[data-k="people"]'), S.people, 0);
    tween($d('[data-k="ideas"]'), S.ideas.filter(function (i) { return !i.hidden; }).length, 0);
    var d = $d('[data-k="days"]');
    if (S.closed) { d.textContent = '済'; d.nextElementSibling.textContent = 'しめきり'; }
    else if (days != null) tween(d, days, 0);
  }

  function renderBar() {
    var bar = $('.ik-bar');
    bar.textContent = '';
    if (S.me) {
      var w = el('div', 'ik-who');
      w.appendChild(avatar(S.me));
      w.appendChild(el('b', null, S.me.name));
      if (S.me.admin) w.appendChild(el('span', 'ik-tag', '運営'));
      bar.appendChild(w);
      var out = el('button', 'ik-ghost', 'ログアウト');
      out.onclick = function () { localStorage.removeItem(KEY); load(); toast('ログアウトしました。'); };
      bar.appendChild(out);
    } else {
      bar.appendChild(el('p', 'ik-note', S.closed ? 'しめきりました。結果はこのまま見られます。' : '★をつけたり書いたりするには、Discord でログイン（灯原の Discord に入っている人だけ）。'));
      if (!S.closed) {
        var b = el('button', 'ik-discord');
        b.innerHTML = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.3 4.4A19.8 19.8 0 0 0 15.4 3l-.6 1.3a18.4 18.4 0 0 0-5.6 0L8.6 3a19.7 19.7 0 0 0-4.9 1.4C.6 9 -.3 13.6.1 18.1A19.9 19.9 0 0 0 6.2 21l1.3-2.1c-.7-.3-1.4-.6-2-1l.5-.4a14.2 14.2 0 0 0 12 0l.5.4c-.6.4-1.3.7-2 1l1.3 2.1a19.8 19.8 0 0 0 6.1-3c.5-5.2-.9-9.8-3.6-13.7zM8.5 15.4c-1.2 0-2.2-1.1-2.2-2.4s1-2.4 2.2-2.4 2.2 1.1 2.2 2.4-1 2.4-2.2 2.4zm7 0c-1.2 0-2.2-1.1-2.2-2.4s1-2.4 2.2-2.4 2.2 1.1 2.2 2.4-1 2.4-2.2 2.4z"/></svg>';
        b.appendChild(document.createTextNode('Discord でログイン'));
        b.onclick = function () { location.href = API + '/auth/login?back=' + encodeURIComponent(location.origin + location.pathname + location.search); };
        bar.appendChild(b);
      }
    }
  }

  function renderTopics() {
    var grid = $('.ik-grid');
    var ranked = S.topics.slice().filter(function (t) { return t.count > 0; }).sort(function (a, b) { return b.avg - a.avg || b.count - a.count; });
    var first = !grid.children.length;
    S.topics.forEach(function (t, idx) {
      var c = grid.querySelector('[data-id="' + t.id + '"]');
      if (!c) { c = topicCard(t); grid.appendChild(c); }
      c.classList.toggle('voted', t.mine > 0);
      var rk = ranked.indexOf(t);
      var badge = c.querySelector('.ik-rank');
      if (rk >= 0 && rk < 3 && t.count > 0) { badge.hidden = false; badge.textContent = (rk + 1) + '位'; } else badge.hidden = true;
      paintStars(c, t.mine);
      c.querySelector('.ik-fill').style.width = (t.avg / 5 * 100) + '%';
      tween(c.querySelector('.ik-avg'), t.avg, 1);
      c.querySelector('.ik-n').textContent = t.count + '人';
      c.querySelector('.ik-more span').textContent = 'ひとこと ' + t.comments;
      if (first) setTimeout(function () { c.classList.add('in'); }, RM ? 0 : 80 * idx);
    });
  }

  function topicCard(t) {
    var c = el('article', 'ik-card');
    c.setAttribute('data-id', t.id);
    var rk = el('span', 'ik-rank'); rk.hidden = true; c.appendChild(rk);
    var h = el('div', 'ik-head');
    h.appendChild(el('span', 'ik-ic', t.icon || '✦'));
    h.appendChild(el('h3', null, t.title));
    c.appendChild(h);
    c.appendChild(el('p', 'd', t.desc));
    var st = el('div', 'ik-stars');
    st.setAttribute('role', 'radiogroup');
    st.setAttribute('aria-label', t.title + 'の★');
    for (var n = 1; n <= 5; n++) {
      (function (n) {
        var b = el('button', 'ik-star');
        b.innerHTML = STAR;
        b.setAttribute('aria-label', '★' + n);
        b.setAttribute('role', 'radio');
        b.onmouseenter = function () { hover(st, n); };
        b.onfocus = function () { hover(st, n); };
        b.onclick = function () { vote(t.id, n, b); };
        st.appendChild(b);
      })(n);
    }
    st.onmouseleave = function () { hover(st, 0); };
    c.appendChild(st);
    var m = el('div', 'ik-meter');
    var tr = el('div', 'ik-track'); tr.appendChild(el('div', 'ik-fill')); m.appendChild(tr);
    var av = el('b', 'ik-avg', '0.0'); m.appendChild(av);
    m.appendChild(el('span', 'ik-n', '0人'));
    c.appendChild(m);
    c.appendChild(threadToggle('topic:' + t.id, c));
    return c;
  }

  function hover(st, n) {
    Array.prototype.forEach.call(st.children, function (b, i) { b.classList.toggle('hover', i < n); });
  }

  function paintStars(card, mine) {
    var bs = card.querySelectorAll('.ik-star');
    Array.prototype.forEach.call(bs, function (b, i) {
      b.classList.toggle('on', i < mine);
      b.setAttribute('aria-checked', i + 1 === mine ? 'true' : 'false');
      b.disabled = !!S.closed;
    });
  }

  function vote(id, n, btn) {
    if (!S.me) return toast('★をつけるには、上の「Discord でログイン」から。', true);
    var t = S.topics.find(function (x) { return x.id === id; });
    if (t.mine === n) n = 0; // 同じ★をもう一度押すと取り消し
    var card = btn.closest('.ik-card');
    var prev = t.mine;
    t.mine = n;
    paintStars(card, n);
    if (n > 0) {
      card.querySelectorAll('.ik-star').forEach(function (b, i) {
        if (i < n) setTimeout(function () { b.classList.remove('pop'); void b.offsetWidth; b.classList.add('pop'); }, RM ? 0 : i * 60);
      });
      sparks(btn);
    }
    api('/api/star', { topic: id, n: n }).then(function (r) {
      t.count = r.count; t.avg = r.avg;
      if (prev === 0 && n > 0) S.people = Math.max(S.people, 1);
      renderTopics();
      toast(n ? t.title + 'に ★' + n + ' を灯しました' : '★を取り消しました');
    }).catch(function (e) { t.mine = prev; paintStars(card, prev); toast(e.message, true); });
  }

  // ひとこと（カードと案の両方で使う）
  function threadToggle(target, host) {
    var wrap = el('div');
    var b = el('button', 'ik-more');
    b.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>';
    b.appendChild(el('span', null, 'ひとこと'));
    b.setAttribute('aria-expanded', 'false');
    var th = el('div', 'ik-thread');
    var inner = el('div');
    th.appendChild(inner);
    b.onclick = function () {
      var open = !th.classList.contains('open');
      th.classList.toggle('open', open);
      b.setAttribute('aria-expanded', open ? 'true' : 'false');
      openThreads[target] = open;
      if (open) loadThread(target, inner);
    };
    wrap.appendChild(b);
    wrap.appendChild(th);
    if (openThreads[target]) setTimeout(function () { b.onclick(); }, 0);
    return wrap;
  }

  function loadThread(target, inner) {
    inner.textContent = '';
    inner.appendChild(el('p', 'ik-cm', '読みこみ中…'));
    api('/api/comments?target=' + encodeURIComponent(target)).then(function (r) {
      inner.textContent = '';
      if (!r.comments.length) inner.appendChild(el('p', 'ik-cm n', 'まだありません。最初のひとことをどうぞ。'));
      r.comments.forEach(function (c) {
        var row = el('div', 'ik-cm' + (c.hidden ? ' hid' : ''));
        row.appendChild(avatar(c.by, true));
        var w = el('div', 'w');
        var n = el('div', 'n', c.by.name + ' ・ ' + ago(c.at) + (c.hidden ? ' ・ 隠されています' : ''));
        w.appendChild(n);
        w.appendChild(el('div', 't', c.body));
        if (S.me && S.me.admin) w.appendChild(opButtons([[c.hidden ? '戻す' : '隠す', function () { act('/api/hide', { kind: 'comment', id: c.id, hidden: !c.hidden }, function () { loadThread(target, inner); }); }]]));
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
        say.appendChild(i); say.appendChild(go);
        say.onsubmit = function (e) {
          e.preventDefault();
          if (!i.value.trim()) return;
          go.disabled = true;
          api('/api/comment', { target: target, body: i.value }).then(function () {
            bump(target);
            loadThread(target, inner);
          }).catch(function (er) { toast(er.message, true); go.disabled = false; });
        };
        inner.appendChild(say);
      } else if (!S.me && !S.closed) {
        inner.appendChild(el('p', 'ik-cm n', '書くには Discord でログイン。'));
      }
    }).catch(function (e) { inner.textContent = ''; inner.appendChild(el('p', 'ik-cm n', e.message)); });
  }

  function bump(target) {
    if (target.indexOf('topic:') === 0) {
      var t = S.topics.find(function (x) { return 'topic:' + x.id === target; });
      if (t) { t.comments++; renderTopics(); }
    } else {
      var id = +target.slice(5);
      var it = S.ideas.find(function (x) { return x.id === id; });
      if (it) { it.comments++; var n = root.querySelector('.ik-idea[data-id="' + id + '"] .ik-more span'); if (n) n.textContent = 'ひとこと ' + it.comments; }
    }
  }

  function opButtons(list) {
    var o = el('div', 'ik-op');
    list.forEach(function (x) { var b = el('button', null, x[0]); b.onclick = x[1]; o.appendChild(b); });
    return o;
  }

  function act(path, body, then) {
    api(path, body).then(function () { toast('しました。'); then(); }).catch(function (e) { toast(e.message, true); });
  }

  // みんなの案
  function renderIdeas() {
    var box = $('.ik-ideas');
    box.textContent = '';
    var list = S.ideas.slice().sort(sort === 'lights'
      ? function (a, b) { return b.official - a.official || b.lights - a.lights || b.at - a.at; }
      : function (a, b) { return b.at - a.at; });
    if (!list.length) { box.appendChild(el('div', 'ik-empty', 'まだ案はありません。最初の灯りをともしてください。')); return; }
    list.forEach(function (it, k) {
      var c = el('article', 'ik-idea' + (it.hidden ? ' hid' : '') + (it.official ? ' off' : ''));
      c.setAttribute('data-id', it.id);
      c.style.animationDelay = RM ? '0s' : Math.min(k, 10) * 0.04 + 's';
      var lamp = el('button', 'ik-lamp' + (it.lit ? ' lit' : ''));
      lamp.innerHTML = LAMP;
      var n = el('b', null, String(it.lights));
      lamp.appendChild(n);
      lamp.appendChild(el('small', null, it.lit ? '灯した' : '灯す'));
      lamp.setAttribute('aria-pressed', it.lit ? 'true' : 'false');
      lamp.setAttribute('aria-label', '「' + it.title + '」に灯す');
      lamp.onclick = function () { light(it, lamp); };
      c.appendChild(lamp);
      var w = el('div');
      var h = el('h4', null, it.title);
      if (it.official) h.appendChild(el('span', 'ik-tag', '公式'));
      if (it.hidden) h.appendChild(el('span', 'ik-tag', '隠されています'));
      w.appendChild(h);
      if (it.body) w.appendChild(el('p', 'b', it.body));
      var m = el('div', 'meta');
      m.appendChild(avatar(it.by, true));
      m.appendChild(el('span', null, it.by.name + ' ・ ' + ago(it.at)));
      if (S.me && S.me.admin) m.appendChild(opButtons([
        [it.hidden ? '戻す' : '隠す', function () { act('/api/hide', { kind: 'idea', id: it.id, hidden: !it.hidden }, load); }],
        [it.official ? '公式を外す' : '公式にする', function () { act('/api/official', { idea: it.id, on: !it.official }, load); }],
      ]));
      w.appendChild(m);
      var tg = threadToggle('idea:' + it.id, c);
      tg.querySelector('.ik-more span').textContent = 'ひとこと ' + it.comments;
      w.appendChild(tg);
      c.appendChild(w);
      box.appendChild(c);
    });
  }

  function light(it, lamp) {
    if (!S.me) return toast('灯すには、上の「Discord でログイン」から。', true);
    var on = !it.lit;
    it.lit = on;
    it.lights += on ? 1 : -1;
    lamp.classList.toggle('lit', on);
    lamp.classList.remove('bump'); void lamp.offsetWidth; lamp.classList.add('bump');
    lamp.querySelector('b').textContent = it.lights;
    lamp.querySelector('small').textContent = on ? '灯した' : '灯す';
    lamp.setAttribute('aria-pressed', on ? 'true' : 'false');
    api('/api/light', { idea: it.id, on: on }).then(function (r) {
      it.lights = r.lights;
      lamp.querySelector('b').textContent = r.lights;
    }).catch(function (e) { toast(e.message, true); load(); });
  }

  // 案を書く
  function setupCompose() {
    var f = $('.ik-compose');
    var ti = f.querySelector('[name=title]'), bo = f.querySelector('[name=body]'), go = f.querySelector('.ik-go');
    function count() {
      [[ti, 20], [bo, 200]].forEach(function (x) {
        var n = Array.from(x[0].value).length, c = x[0].parentNode.querySelector('.ik-cnt[data-for="' + x[0].name + '"]');
        c.textContent = n + ' / ' + x[1];
        c.classList.toggle('over', n > x[1]);
      });
      go.disabled = !S || !S.me || S.closed || !ti.value.trim() || Array.from(ti.value).length > 20 || Array.from(bo.value).length > 200;
    }
    ti.oninput = bo.oninput = count;
    f.onsubmit = function (e) {
      e.preventDefault();
      go.disabled = true;
      api('/api/idea', { title: ti.value, body: bo.value }).then(function () {
        ti.value = ''; bo.value = '';
        sort = 'new';
        syncTabs();
        toast('案を灯しました。ありがとうございます。');
        return load();
      }).catch(function (er) { toast(er.message, true); }).then(count);
    };
    root.addEventListener('iken:state', count);
    count();
  }

  function syncTabs() {
    root.querySelectorAll('.ik-tabs button').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-sort') === sort ? 'true' : 'false'); });
  }
  root.querySelectorAll('.ik-tabs button').forEach(function (b) {
    b.onclick = function () { sort = b.getAttribute('data-sort'); syncTabs(); renderIdeas(); };
  });

  function load() {
    return api('/api/state').then(function (d) {
      S = d;
      root.classList.add('ready');
      var w = $('.ik-wait'); if (w) w.remove();
      render();
      root.dispatchEvent(new Event('iken:state'));
    }).catch(function (e) {
      var w = $('.ik-wait');
      if (w) w.textContent = '読みこめませんでした（' + e.message + '）。少しあとで開き直してください。';
    });
  }

  if (!API) {
    $('.ik-wait').textContent = 'ただいま準備中です。もう少しお待ちください。';
    return;
  }
  setupCompose();
  load();
  // ほかの人の★や案も、ときどき取りこむ（開いているあいだ・1分ごと）
  setInterval(function () {
    if (document.hidden || !S) return;
    api('/api/state').then(function (d) {
      S = d;
      renderStats(); renderTopics();
      if (!root.querySelector('.ik-ideas').contains(document.activeElement)) renderIdeas(); // 書いている途中は消さない
      root.dispatchEvent(new Event('iken:state'));
    }).catch(function () {});
  }, 60000);
})();
