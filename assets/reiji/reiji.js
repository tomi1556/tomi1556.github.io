// 零時会：封・黒塗り・灯で読む・合言葉・紋の錠・零時・底から。七つそろうと、最後の封がほどける。
(function () {
  'use strict';
  var D = document, H = D.documentElement;
  var KEY = 'tomoshibara.reiji.v2';
  var NAMES = ['封を切る', '黒をめくる', '灯で読む', '合言葉', '紋の錠', '零時', '底から'];
  var NIGHT = ['忘れたこと', '帰りたい気持ち', '自分の名', '言葉の半分', '人の顔', '音', '匂い'];
  var NUM = '七六五四三二一';
  var RANK = ['迷い子', '書き手', '書き手', '灯持ち', '灯持ち', '秒針', '分針', '扉の前に立つ者'];
  // 一つ見つけるごとに、一字。
  var G = [24515, 12665, 12716, 12727, 20297, 12728, 12666];
  function glyph(i) { return String.fromCharCode(G[i] ^ 0x1f3); }
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  var st = { f: [0, 0, 0, 0, 0, 0, 0] };
  try {
    var s = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (s && s.f && s.f.length === 7) st = s;
    if (localStorage.getItem('tomoshibara.reiji.pass') === '1') st.f[3] = 1;
  } catch (e) { /* 覚えられない所 */ }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* 同上 */ } }
  function count() { return st.f.reduce(function (a, b) { return a + b; }, 0); }

  var hud = D.getElementById('hud'), book = D.getElementById('book'), toast = D.getElementById('toast');
  var slots = hud ? hud.querySelectorAll('.hud-s') : [];
  var tTimer;
  function paint() {
    for (var i = 0; i < 7; i++) {
      if (slots[i]) { slots[i].textContent = st.f[i] ? glyph(i) : ''; slots[i].classList.toggle('on', !!st.f[i]); }
      var row = book && book.querySelector('[data-s="' + i + '"]');
      if (row) { row.classList.toggle('on', !!st.f[i]); row.querySelector('.bk-c').textContent = st.f[i] ? glyph(i) : ''; }
      var moon = D.querySelector('.nt [data-night="' + (6 - i) + '"]');
      if (moon) moon.classList.toggle('back', !!st.f[i]);
    }
    var n = count();
    var r = D.getElementById('bk-rank'); if (r) r.textContent = RANK[n];
    if (hud) hud.setAttribute('aria-label', '取り戻した夜　' + n + '／7');
  }
  function found(i, quiet) {
    if (st.f[i]) return;
    st.f[i] = 1; save(); paint();
    if (!quiet && toast) {
      toast.innerHTML = '<b>' + glyph(i) + '</b><span>' + NUM[i] + '夜目「' + NIGHT[i] + '」を、取り戻した。</span>';
      toast.classList.add('show');
      clearTimeout(tTimer); tTimer = setTimeout(function () { toast.classList.remove('show'); }, 3600);
    }
    copyCheck();
    if (count() === 7) setTimeout(unseal, quiet ? 0 : 1800);
  }

  // 一　封を切る
  var gate = D.getElementById('gate'), seal = D.getElementById('seal'), cut = D.getElementById('cut');
  function opened() {
    D.body.classList.remove('sealed');
    if (hud) hud.hidden = false;
  }
  if (!st.f[0] && seal && cut) {
    D.body.classList.add('sealed');
    cut.hidden = false;
    var t0 = 0, raf = 0, done = false, HOLD = 1400;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / HOLD);
      seal.style.setProperty('--p', p.toFixed(3));
      if (p >= 1) return finish();
      raf = requestAnimationFrame(step);
    }
    function start(e) { if (done) return; if (e && e.preventDefault) e.preventDefault(); cancelAnimationFrame(raf); t0 = 0; seal.classList.add('hold'); raf = requestAnimationFrame(step); }
    function stop() { if (done) return; cancelAnimationFrame(raf); seal.classList.remove('hold'); seal.style.setProperty('--p', '0'); }
    function finish() {
      done = true; cancelAnimationFrame(raf); seal.classList.remove('hold'); seal.style.setProperty('--p', '1'); gate.classList.add('is-cut'); cut.hidden = true;
      var trace = D.createElement('p'); trace.className = 'zero-b trace'; trace.textContent = '封の下に、前にも破って、糊で戻した跡があった。';
      D.querySelector('.rj-q').after(trace);
      found(0, true);
      setTimeout(function () {
        opened();
        toast && (toast.innerHTML = '<b>' + glyph(0) + '</b><span>七夜目「忘れたこと」を、取り戻した。</span>', toast.classList.add('show'));
        clearTimeout(tTimer); tTimer = setTimeout(function () { toast.classList.remove('show'); }, 3600);
        if (D.activeElement === cut || D.activeElement === D.body) D.getElementById('ledger').focus({ preventScroll: true });
      }, reduce ? 0 : 1100);
    }
    [seal, cut].forEach(function (el) {
      el.addEventListener('pointerdown', start);
      el.addEventListener('pointerup', stop);
      el.addEventListener('pointerleave', stop);
      el.addEventListener('pointercancel', stop);
      el.addEventListener('contextmenu', function (e) { e.preventDefault(); });
    });
    var armed = false, lbl = cut.querySelector('span');
    cut.addEventListener('click', function () {
      if (done) return;
      if (armed) { finish(); return; }
      armed = true; lbl.textContent = '封を切る';
    });
    cut.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && !e.repeat && !armed) start(e); });
    cut.addEventListener('keyup', function (e) { if (e.key === 'Enter' || e.key === ' ') stop(); });
    cut.addEventListener('blur', stop);
  } else {
    opened();
  }

  // 二　黒塗り
  var rds = D.querySelectorAll('.rd');
  function checkRd() { if (D.querySelectorAll('.rd[aria-expanded="false"]').length === 0) found(1); }
  rds.forEach(function (b) {
    function lift() {
      if (b.getAttribute('aria-expanded') === 'true') return;
      b.setAttribute('aria-expanded', 'true');
      ['aria-label', 'role', 'tabindex'].forEach(function (a) { b.removeAttribute(a); });
      checkRd();
    }
    b.addEventListener('click', lift);
    b.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); lift(); } });
  });

  // 三　灯で読む
  var ink = D.getElementById('ink'), inkAll = D.getElementById('ink-all');
  if (ink) {
    var keys = [].slice.call(ink.querySelectorAll('.ink-k')), lit = keys.map(function () { return 0; });
    var last = 0, px = -999, py = -999, on = false;
    function inkDone() { if (keys.every(function (k) { return k.classList.contains('got'); })) found(2); }
    function move(e) {
      var r = ink.getBoundingClientRect();
      px = e.clientX; py = e.clientY - (e.pointerType === 'touch' ? 56 : 0); on = true;
      ink.style.setProperty('--x', (px - r.left) + 'px');
      ink.style.setProperty('--y', (py - r.top) + 'px');
      ink.classList.add('lit');
    }
    function tick(t) {
      var dt = last ? Math.min(100, t - last) : 0; last = t;
      if (on) keys.forEach(function (k, i) {
        if (k.classList.contains('got')) return;
        var r = k.getBoundingClientRect();
        if (px > r.left - 16 && px < r.right + 16 && py > r.top - 20 && py < r.bottom + 20) {
          lit[i] += dt;
          if (lit[i] > 550) { k.classList.add('got'); inkDone(); }
        }
      });
      requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
    ink.addEventListener('pointermove', move);
    ink.addEventListener('pointerdown', move);
    ink.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') { on = false; ink.classList.remove('lit'); } });
    inkAll && inkAll.addEventListener('click', function () {
      ink.classList.add('all'); keys.forEach(function (k) { k.classList.add('got'); });
      inkAll.disabled = true; inkAll.textContent = '灯をともした'; inkDone();
    });
    if (st.f[2]) { ink.classList.add('all'); keys.forEach(function (k) { k.classList.add('got'); }); if (inkAll) { inkAll.disabled = true; inkAll.textContent = '灯をともした'; } }
  }

  // 四　合言葉
  var f = D.getElementById('pw'), inp = D.getElementById('pw-in'), msg = D.getElementById('pw-msg'), lastPg = D.getElementById('last');
  if (f) {
    var OK = ['零時', 'れいじ', 'レイジ', '0時', '00時', '0:00', '00:00', '24:00', '24時', '午前0時', '午前零時', '12時', '午前12時', 'midnight', 'reiji'];
    var norm = function (v) { return (v || '').normalize('NFKC').replace(/\s/g, '').replace(/です|だ|。|\.|!|！/g, '').toLowerCase(); };
    var openLast = function (first) {
      lastPg.hidden = false; msg.textContent = '……零時です。おかえりなさい。'; inp.value = '零時';
      if (first) { lastPg.classList.add('show'); lastPg.setAttribute('tabindex', '-1'); lastPg.focus({ preventScroll: true }); lastPg.scrollIntoView({ block: 'start', behavior: reduce ? 'auto' : 'smooth' }); }
    };
    if (st.f[3]) openLast(false);
    var miss = 0;
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var a = norm(inp.value);
      if (!a) { msg.textContent = '答えてください。'; return; }
      if (OK.indexOf(a) >= 0) { found(3); openLast(true); return; }
      miss++;
      msg.textContent = miss < 3 ? 'ちがう。向こうの時計を、思い出して。' : 'ちがう。時計の針は、まだ重なっている。';
    });
  }

  // 五　紋の錠
  var lock = D.getElementById('lock'), lockOpen = D.getElementById('lock-open');
  if (lock) {
    var ring = lock.querySelector('.lk-ring'), ang = 138, drag = null;
    var setA = function (a, snap) {
      ang = ((a % 360) + 360) % 360;
      var shown = snap ? Math.round(ang / 6) * 6 % 360 : ang;
      ring.style.transform = 'rotate(' + shown + 'deg)';
      lock.setAttribute('aria-valuenow', String(Math.round(ang / 6) * 6 % 360));
      lock.setAttribute('aria-valuetext', shown === 0 ? '零は真上' : '零は真上から' + (Math.round(ang / 6) * 6 % 360) + '度');
      if (snap && Math.round(ang / 6) * 6 % 360 === 0) unlock(true);
    };
    var unlock = function (fresh) {
      lock.classList.add('open'); lockOpen.hidden = false;
      if (fresh) found(4);
    };
    var center = function () { var r = lock.querySelector('svg').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; };
    var angOf = function (e) { var c = center(); return Math.atan2(e.clientY - c[1], e.clientX - c[0]) * 180 / Math.PI; };
    lock.addEventListener('pointerdown', function (e) { drag = { a0: angOf(e), r0: ang }; lock.setPointerCapture(e.pointerId); lock.classList.add('turn'); });
    lock.addEventListener('pointermove', function (e) { if (drag) setA(drag.r0 + angOf(e) - drag.a0, false); });
    var end = function () { if (!drag) return; drag = null; lock.classList.remove('turn'); setA(ang, true); };
    lock.addEventListener('pointerup', end); lock.addEventListener('pointercancel', end);
    lock.addEventListener('keydown', function (e) {
      var k = e.key;
      if (k === 'ArrowRight' || k === 'ArrowUp') { e.preventDefault(); setA(Math.round(ang / 6) * 6 + 6, true); }
      else if (k === 'ArrowLeft' || k === 'ArrowDown') { e.preventDefault(); setA(Math.round(ang / 6) * 6 - 6, true); }
    });
    if (st.f[4]) { setA(0, false); unlock(false); } else setA(138, false);
  }

  // 六　零時
  var banner;
  function zeroCheck() {
    var z = new Date().getHours() === 0;
    H.classList.toggle('zero', z);
    if (z) {
      if (!banner) {
        banner = D.createElement('p'); banner.className = 'zero-b';
        banner.textContent = '零時です。このあいだだけ、帳は裏返る。あなたはいま、継ぎ目の中にいる。';
        D.querySelector('.rj-q').after(banner);
      }
      found(5, D.body.classList.contains('sealed'));
    } else if (banner) { banner.remove(); banner = null; }
  }
  zeroCheck(); setInterval(zeroCheck, 30000);

  // 七　底から
  try {
    var q = new URLSearchParams(location.search);
    if (q.get('from') === 'abyss') {
      var ab = D.createElement('p'); ab.className = 'zero-b abyss-b';
      ab.textContent = '雨の日の、かぶとの内側のにおいがした。';
      D.querySelector('.rj-q').after(ab);
      found(6, D.body.classList.contains('sealed'));
      history.replaceState(null, '', location.pathname + location.hash);
    }
  } catch (e) { /* 古い表示 */ }

  // 昼の人へ：ほかの六つのあと、昨夜の写しを裏返すと「音」が戻る
  var copy = D.getElementById('copy'), copyB = D.getElementById('copy-b');
  function copyCheck() {
    if (!copy) return;
    var six = st.f.every(function (v, i) { return i === 5 || v; });
    copy.hidden = !(six || st.f[5]);
    if (st.f[5]) { copyB.setAttribute('aria-expanded', 'true'); copy.querySelector('.copy-back').hidden = false; copy.classList.add('flip'); }
  }
  copyB && copyB.addEventListener('click', function () {
    copy.classList.add('flip'); copyB.setAttribute('aria-expanded', 'true'); copy.querySelector('.copy-back').hidden = false; found(5);
  });

  // 帳を開く
  if (hud && book) {
    hud.addEventListener('click', function () { if (book.showModal) book.showModal(); else book.setAttribute('open', ''); });
    book.addEventListener('click', function (e) { if (e.target === book) book.close(); });
  }

  // 最後の封
  var unsealed = false;
  function b64(s) { var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  function unseal() {
    if (unsealed) return; unsealed = true;
    var tpl = D.getElementById('sealed'), sec = D.getElementById('truth'), body = D.getElementById('truth-b');
    if (!tpl || !sec) return;
    H.classList.add('t01');
    var clk = D.getElementById('clk'); if (clk) clk.textContent = '00:01';
    if (!(window.crypto && crypto.subtle)) { body.innerHTML = '<p class="rj-note">この画面では封がほどけません。https のページで開いてください。</p>'; sec.hidden = false; return; }
    var word = ''; for (var i = 0; i < 7; i++) word += glyph(i);
    var te = new TextEncoder();
    crypto.subtle.digest('SHA-256', te.encode('零時会/' + word))
      .then(function (k) { return crypto.subtle.importKey('raw', k, 'AES-GCM', false, ['decrypt']); })
      .then(function (key) { return crypto.subtle.decrypt({ name: 'AES-GCM', iv: b64(tpl.dataset.iv) }, key, b64(tpl.innerHTML.trim())); })
      .then(function (pt) {
        body.innerHTML = new TextDecoder().decode(pt);
        if (st.t) H.classList.add('again'); else { st.t = 1; save(); }
        sec.hidden = false;
        var hr = D.createElement('a'); hr.href = '#truth'; hr.className = 'hud-t'; hr.textContent = '零時一分';
        if (hud) hud.after(hr);
      })
      .catch(function () { body.innerHTML = '<p class="rj-note">封がほどけませんでした。</p>'; sec.hidden = false; });
  }

  paint(); copyCheck();
  if (count() === 7) unseal();
})();
