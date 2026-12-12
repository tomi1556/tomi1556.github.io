// 広場（hiroba.html）・自分の帳面（techo.html）・掲示板（board.html）。受け取り役（意見の広場と同じ）と話す。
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
  var CAT = { nakama: '仲間さがし', baibai: '売り買い', hitokoto: 'ひとこと' };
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
  function logout() { localStorage.removeItem(KEY); location.reload(); }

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
  function reveal(nodes) {
    nodes.forEach(function (n, i) {
      if (RM) { n.classList.add('in'); return; }
      n.style.transitionDelay = Math.min(i, 10) * 45 + 'ms';
      requestAnimationFrame(function () { requestAnimationFrame(function () { n.classList.add('in'); }); });
    });
  }

  // ───────── 絵（線の絵。色は文字の色） ─────────
  function line(d) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>'; }
  var ICON = {
    quill: line('M20 4c-6 0-11 4-13 11l-2 5 5-2c7-2 10-8 10-14zM7 15c2-1 5-3 7-6M4 20.5h16'),
    chat: line('M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12zM8.5 12h.01M12 12h.01M15.5 12h.01'),
    book: line('M4 4.5h6a2 2 0 0 1 2 2V20a2 2 0 0 0-2-2H4zM20 4.5h-6a2 2 0 0 0-2 2V20a2 2 0 0 1 2-2h6z'),
    house: line('M3 11l9-7.5 9 7.5M5.5 9.5V20h13V9.5M10 20v-5h4v5'),
    link: line('M10 14a4.5 4.5 0 0 0 6.4 0l3.2-3.2a4.5 4.5 0 0 0-6.4-6.4L12 5.6M14 10a4.5 4.5 0 0 0-6.4 0l-3.2 3.2a4.5 4.5 0 0 0 6.4 6.4l1.2-1.2'),
    out: line('M14 4h5v16h-5M10 8l-4 4 4 4M6 12h10'),
    check: line('M5 12.5l4.5 4.5L19 7.5'),
    wait: line('M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2'),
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
      b.innerHTML = ICON.link;
      b.appendChild(el('span', null, 'Discord でログイン'));
      b.addEventListener('click', login);
      add(box, add(el('div', 'hb-me-l'), el('b', null, 'ログインすると'), el('span', null, note || '書く・灯す・自分の帳面を見る ができます。')), b);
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
  function hub() {
    var who = token() ? api('/api/me').then(function (d) { return d; }, function () { return null; }) : Promise.resolve(null);
    who.then(function (d) {
      meBar(d && d.me);
      var k = $('[data-k="techo"]');
      if (d && k) k.textContent = 'お礼 ' + d.rewards.length + '・灯り ' + d.reacts;
    });
    $$('.hb-door').forEach(function (n) { n.addEventListener('pointermove', function (e) { var r = n.getBoundingClientRect(); n.style.setProperty('--mx', e.clientX - r.left + 'px'); n.style.setProperty('--my', e.clientY - r.top + 'px'); }); });
    reveal($$('.hb-door'));
    reveal($$('.hb-tier'));
    api('/api/state').then(function (s) {
      var k = $('[data-k="iken"]');
      if (k) k.textContent = '声 ' + s.voices + '・案 ' + s.ideas.length;
    }, function () {});
    api('/api/board').then(function (b) {
      var k = $('[data-k="board"]');
      if (k) k.textContent = 'いまの札 ' + b.posts.length;
    }, function () {});
    api('/api/wall').then(function (w) {
      var box = $('[data-wall]');
      box.textContent = '';
      if (!w.makers.length) { box.appendChild(el('p', 'hb-empty', 'まだだれもいません。最初の一人は、あなたかもしれません。')); return; }
      w.makers.forEach(function (m) {
        var c = add(el('div', 'hb-maker'), avatar({ name: m.name, avatar: m.avatar, anon: m.anon }), add(el('div'), el('b', null, m.name), el('small', null, '「' + m.title + '」')));
        box.appendChild(c);
      });
      reveal($$('.hb-maker'));
    }, function () { $('[data-wall]').textContent = '読みこめませんでした。'; });
  }

  // ───────── 自分の帳面 ─────────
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
      // 数
      box.appendChild(add(el('div', 'hb-nums'),
        add(el('div', 'hb-num'), el('b', null, String(d.posts)), el('span', null, '出した声と案')),
        add(el('div', 'hb-num'), el('b', null, String(d.reacts)), el('span', null, '集まった灯り')),
        add(el('div', 'hb-num'), el('b', null, String(d.rewards.length)), el('span', null, '届いたお礼'))));
      // 段
      var steps = el('ol', 'hb-steps');
      d.steps.forEach(function (s, i) {
        var li = el('li', 'hb-step' + (s.done ? ' done' : '') + (i === 2 ? ' gold' : ''));
        var bar = el('i', 'hb-bar');
        var fill = el('i');
        bar.appendChild(fill);
        add(li, el('span', 'hb-step-n disp', ['一', '二', '三'][i]), add(el('div'), el('b', null, s.title), el('small', null, s.done ? 'とどいた' : 'あと ' + (s.need - s.have) + ' の' + s.unit)), bar);
        steps.appendChild(li);
        requestAnimationFrame(function () { fill.style.transform = 'scaleX(' + Math.min(1, s.have / s.need) + ')'; });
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
        if (i.official) tags.appendChild(el('span', 'hb-tag gold', '公式'));
        if (i.anon) tags.appendChild(el('span', 'hb-tag', '名を伏せて'));
        if (i.hidden) tags.appendChild(el('span', 'hb-tag err', '隠された'));
        var a = el('a', 'hb-item link');
        a.href = 'iken.html#ideas';
        il.appendChild(add(a, add(el('div'), el('b', null, i.title), el('small', null, ago(i.at) + '・灯り ' + i.lights + '・ひとこと ' + i.comments)), tags));
      });
      box.appendChild(add(el('section', 'hb-block'), el('h2', 'disp', '出した案'), il));
      // 声
      var vl = el('ul', 'hb-list');
      if (!d.voices.length) vl.appendChild(el('li', 'hb-empty', 'まだ声はありません。'));
      d.voices.forEach(function (v) {
        var a = el('a', 'hb-item link');
        a.href = 'iken.html#feat';
        var tags = el('div', 'hb-tags');
        tags.appendChild(el('span', 'hb-tag k-' + v.kind, KIND[v.kind] || ''));
        if (v.anon) tags.appendChild(el('span', 'hb-tag', '名を伏せて'));
        if (v.hidden) tags.appendChild(el('span', 'hb-tag err', '隠された'));
        vl.appendChild(add(a, add(el('div'), el('b', null, v.featName), el('p', null, v.body), el('small', null, ago(v.at) + '・わかる ' + v.agrees)), tags));
      });
      box.appendChild(add(el('section', 'hb-block'), el('h2', 'disp', 'いまの機能への声'), vl));
      // 掲示板
      var bl = el('ul', 'hb-list');
      if (!d.board.length) bl.appendChild(el('li', 'hb-empty', 'まだ札はありません。'));
      d.board.forEach(function (p) {
        var a = el('a', 'hb-item link');
        a.href = 'board.html#p' + p.id;
        var tags = el('div', 'hb-tags');
        tags.appendChild(el('span', 'hb-tag', CAT[p.cat] || ''));
        if (p.old) tags.appendChild(el('span', 'hb-tag', '下がった'));
        if (p.hidden) tags.appendChild(el('span', 'hb-tag err', '隠された'));
        bl.appendChild(add(a, add(el('div'), el('b', null, p.title), el('small', null, ago(p.at) + '・返事 ' + p.replies)), tags));
      });
      box.appendChild(add(el('section', 'hb-block'), el('h2', 'disp', '掲示板に出した札'), bl));
      reveal($$('.hb-block, .hb-link, .hb-nums'));
    }, function (e) {
      if (e.status === 401) { meBar(null, '自分の帳面は、ログインした人だけが見られます。'); box.textContent = ''; return; }
      box.textContent = '';
      box.appendChild(el('p', 'hb-empty', '読みこめませんでした。少しあとでもう一度。'));
    });
  }

  // ───────── 掲示板 ─────────
  function board() {
    var cat = '', fcat = 'nakama', me = null;
    var form = $('[data-form]');
    function load() {
      return api('/api/board' + (cat ? '?cat=' + cat : '')).then(function (b) {
        me = b.me;
        meBar(me, '札を出す・返事をする ができます。');
        draw(b.posts);
      }, function () { $('[data-posts]').textContent = '読みこめませんでした。'; });
    }
    function draw(posts) {
      var box = $('[data-posts]');
      box.textContent = '';
      if (!posts.length) { box.appendChild(el('p', 'hb-empty', 'まだ札はありません。最初の一枚をどうぞ。')); return; }
      posts.forEach(function (p) {
        var c = el('article', 'hb-post c-' + p.cat + (p.hidden ? ' hid' : ''));
        c.id = 'p' + p.id;
        var head = add(el('header', 'hb-post-h'), avatar(p.by), add(el('div'), el('b', null, p.by.name), el('small', null, ago(p.at))), el('span', 'hb-tag c-' + p.cat, CAT[p.cat] || ''));
        add(c, head, el('h3', null, p.title));
        if (p.body) c.appendChild(el('p', 'hb-post-b', p.body));
        var foot = el('div', 'hb-post-f');
        var rb = el('button', 'hb-link-btn', '返事 ' + p.replies);
        rb.type = 'button';
        rb.setAttribute('aria-expanded', 'false');
        foot.appendChild(rb);
        if (p.hidden) foot.appendChild(el('span', 'hb-tag err', '隠されています'));
        if (me && me.admin) {
          var hb = el('button', 'hb-link-btn', p.hidden ? '戻す' : '隠す');
          hb.type = 'button';
          hb.addEventListener('click', function () {
            api('/api/hide', { kind: 'post', id: p.id, hidden: !p.hidden }).then(load, function (e) { toast(e.message, true); });
          });
          foot.appendChild(hb);
        }
        c.appendChild(foot);
        var th = el('div', 'hb-thread');
        th.hidden = true;
        c.appendChild(th);
        rb.addEventListener('click', function () {
          var open = th.hidden;
          th.hidden = !open;
          rb.setAttribute('aria-expanded', String(open));
          if (open) thread(p, th, rb);
        });
        box.appendChild(c);
      });
      reveal($$('.hb-post'));
      var h = location.hash.slice(1);
      if (/^p\d+$/.test(h)) {
        var t = document.getElementById(h);
        if (t) { t.classList.add('focus'); t.scrollIntoView({ block: 'center', behavior: RM ? 'auto' : 'smooth' }); }
      }
    }
    function thread(p, th, rb) {
      th.textContent = '';
      th.appendChild(el('p', 'hb-wait', '読みこみ中…'));
      api('/api/comments?target=post:' + p.id).then(function (d) {
        th.textContent = '';
        d.comments.forEach(function (c) {
          th.appendChild(add(el('div', 'hb-reply' + (c.hidden ? ' hid' : '')), avatar(c.by), add(el('div'), add(el('div', 'hb-reply-h'), el('b', null, c.by.name), el('small', null, ago(c.at))), el('p', null, c.body))));
        });
        if (!me) {
          var lb = el('button', 'hb-link-btn', 'ログインして返事をする');
          lb.type = 'button';
          lb.addEventListener('click', login);
          th.appendChild(lb);
          return;
        }
        var f = el('form', 'hb-reply-f');
        var inp = el('input', 'hb-in');
        inp.maxLength = 240;
        inp.placeholder = '返事（120字まで・名前つき）';
        inp.setAttribute('aria-label', '返事');
        var go = el('button', 'hb-btn sm', '送る');
        go.type = 'submit';
        add(f, inp, go);
        f.addEventListener('submit', function (e) {
          e.preventDefault();
          if (!inp.value.trim()) return;
          go.disabled = true;
          api('/api/comment', { target: 'post:' + p.id, body: inp.value }).then(function () {
            p.replies++;
            rb.textContent = '返事 ' + p.replies;
            thread(p, th, rb);
          }, function (er) { toast(er.message, true); go.disabled = false; });
        });
        th.appendChild(f);
      }, function () { th.textContent = '読みこめませんでした。'; });
    }
    $$('.hb-board-top [data-cat]').forEach(function (b) {
      b.addEventListener('click', function () {
        cat = b.getAttribute('data-cat');
        $$('.hb-board-top [data-cat]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        load();
      });
    });
    $$('[data-fcat] [data-cat]').forEach(function (b) {
      b.addEventListener('click', function () {
        fcat = b.getAttribute('data-cat');
        $$('[data-fcat] [data-cat]').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      });
    });
    $('[data-new]').addEventListener('click', function () {
      if (!token()) { login(); return; }
      form.hidden = !form.hidden;
      if (!form.hidden) form.querySelector('input').focus();
    });
    $('[data-cancel]').addEventListener('click', function () { form.hidden = true; });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var go = form.querySelector('[type=submit]');
      go.disabled = true;
      api('/api/post', { cat: fcat, title: form.elements.title.value, body: form.elements.body.value }).then(function () {
        form.reset();
        form.hidden = true;
        toast('札を出しました。');
        go.disabled = false;
        load();
      }, function (er) { toast(er.message, true); go.disabled = false; });
    });
    load();
  }

  if (PAGE === 'hub') hub();
  else if (PAGE === 'techo') techo();
  else if (PAGE === 'board') board();
})();
