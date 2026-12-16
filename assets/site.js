/* 灯原 公式サイト：動きのある部分だけをここで足します。読めなくても本文は読めます。 */
(function () {
  'use strict';
  var ADDRESS = 'tomoshibara.life';
  var SEASON_START = Date.parse('2026-11-07T18:00:00+09:00');
  // 夜祭 3.2「祭の夜」：毎週この順に3つ（Yomatsuri の ROTATION・Rank.night と同じ選び方）
  var GAMES = [
    { name: '色合わせ', desc: '曲が止まったら、言われた色の床へ。ほかの色は消える。' },
    { name: '空島合戦', desc: '空の島で宝箱を開け、橋をかけて戦う。最後の1人まで。' },
    { name: '消える床', desc: '4段の舞台。踏んだ床は消える。羽で跳んで最後まで残れ。' },
    { name: '灯籠づくり', desc: 'お題に合わせて自分の区画に作り、みんなで点をつける。' },
    { name: '釣り大会', desc: '祭の釣り堀で、珍しく大きい魚ほど高い点。' },
    { name: '夜明けまで', desc: '敵の波から生き延びる。倒れても仲間が起こせる。最後に夜の主。' },
    { name: '狐の面', desc: '村にまぎれた狐をさがせ。見回りの弓で射れば村の勝ち。' }
  ];
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var pad = function (n) { return String(n).padStart(2, '0'); };
  var split = function (ms) {
    var t = Math.max(0, Math.floor(ms / 1000));
    return { d: String(Math.floor(t / 86400)), h: pad(Math.floor(t / 3600) % 24), m: pad(Math.floor(t / 60) % 60), s: pad(t % 60) };
  };
  var seed = 11;
  var rnd = function () { seed = (seed * 9301 + 49297) % 233280; return seed / 233280; };

  // ── ヘッダー：スクロールしたら背景をつけ、スマホでは下へ進むと隠して、少し戻すと出す ──
  var hdr = $('.hdr');
  // タップした同じ操作の中で検索欄にフォーカスし、端末のキーボードを開けるようにする。
  var findHere = $('.find-first a[href="#all"]');
  if (findHere) findHere.addEventListener('click', function (e) {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    var input = $('#all + .finder input[type=search]');
    if (!input) return;
    e.preventDefault();
    if (location.hash !== '#all') history.pushState(null, '', '#all');
    input.focus({preventScroll:true});
    $('#all').scrollIntoView({behavior:'instant'});
  });

  // 章内の現在地だけを強調。横に収まらない目次は、表示中の項目を追う。
  var topics = $('.topics');
  if (topics) {
    var strip = $('.topics-links', topics), nextTopics = $('button', topics);
    var topicsLinks = $$('a', strip);
    var targets = topicsLinks.map(function (link) { return document.getElementById(link.hash.slice(1)); });
    var activeTopic = -1, queued = false;
    function showMore() {
      var end = strip.scrollLeft + strip.clientWidth >= strip.scrollWidth - 2;
      nextTopics.classList.toggle('back', end);
      nextTopics.setAttribute('aria-label', end ? '最初の項目に戻る' : '右の項目を表示');
    }
    function trackTopic() {
      queued = false;
      var line = parseFloat(getComputedStyle(hdr).height) + topics.offsetHeight + 32;
      var index = 0;
      targets.forEach(function (el, i) {
        if (el && el.getBoundingClientRect().top <= line) index = i;
      });
      // 短い最終節は画面上端まで来ない。末尾では、表示中の移動先を優先する。
      if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2) {
        var selected = targets.indexOf(document.getElementById(location.hash.slice(1)));
        index = selected >= 0 && targets[selected].getBoundingClientRect().top >= line - 32
          ? selected : targets.length - 1;
      }
      if (index === activeTopic) return;
      if (activeTopic >= 0) topicsLinks[activeTopic].removeAttribute('aria-current');
      activeTopic = index;
      var link = topicsLinks[index];
      link.setAttribute('aria-current', 'location');
      var box = link.getBoundingClientRect(), frame = strip.getBoundingClientRect();
      if (box.left < frame.left || box.right > frame.right) strip.scrollLeft += box.left - frame.left - 12;
    }
    nextTopics.addEventListener('click', function () {
      strip.scrollLeft = nextTopics.classList.contains('back') ? 0 : strip.scrollLeft + strip.clientWidth * .76;
    });
    strip.addEventListener('scroll', showMore, {passive:true});
    window.addEventListener('scroll', function () {
      if (!queued) { queued = true; requestAnimationFrame(trackTopic); }
    }, {passive:true});
    function fitTopics() {
      nextTopics.hidden = true;
      nextTopics.hidden = strip.scrollWidth <= strip.clientWidth + 1;
      showMore();
      activeTopic = -1;
      topicsLinks.forEach(function (el) { el.removeAttribute('aria-current'); });
      trackTopic();
    }
    window.addEventListener('resize', fitTopics);
    window.addEventListener('hashchange', trackTopic);
    if (document.fonts) document.fonts.ready.then(fitTopics);
    fitTopics();
  }

  if (hdr) {
    var lastY = window.scrollY, up = 0, ticking = false;
    var mobile = window.matchMedia('(max-width: 760px)');
    var onScroll = function () {
      ticking = false;
      var y = Math.max(0, window.scrollY), dy = y - lastY;
      hdr.classList.toggle('solid', y > 8);
      if (!mobile.matches || y < 80) { hdr.classList.remove('hide'); up = 0; }
      else if (dy > 0) { up = 0; if (y > 120) hdr.classList.add('hide'); }
      else if (dy < 0) { up -= dy; if (up > 24) hdr.classList.remove('hide'); }
      lastY = y;
    };
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
    hdr.addEventListener('focusin', function () { hdr.classList.remove('hide'); });
    onScroll();
  }

  // ── 灯籠の知らせ（画面の下に、ぽっと灯る） ──
  var toastEl = null, toastT = 0;
  function toast(title, sub) {
    if (!toastEl) {
      toastEl = document.createElement('div');
      toastEl.className = 'toast'; toastEl.setAttribute('role', 'status');
      document.body.appendChild(toastEl);
    }
    toastEl.innerHTML = '<i class="toast-l" aria-hidden="true"></i><span><b>' + title + '</b>' + (sub ? '<small>' + sub + '</small>' : '') + '</span>';
    toastEl.classList.remove('on'); void toastEl.offsetWidth; toastEl.classList.add('on');
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove('on'); }, 2600);
  }
  window.tomoToast = toast;

  // ── アドレスのコピー ──
  $$('[data-copy]').forEach(function (btn) {
    var caption = $('.copy-mark span', btn) || btn;
    var label = caption.innerHTML, timer;
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy') || ADDRESS;
      var done = function (ok) {
        clearTimeout(timer);
        if (ok) {
          toast(text === ADDRESS ? 'アドレスをコピーしました' : text === '5156' ? 'ポートをコピーしました' : 'コピーしました', text);
        } else {
          var value = $('b', btn) || (btn.closest('.addr') && btn.closest('.addr').querySelector('.addr-t b'));
          if (value) {
            var range = document.createRange();
            range.selectNodeContents(value);
            window.getSelection().removeAllRanges();
            window.getSelection().addRange(range);
          }
          toast('自動コピーができませんでした', '文字を選択してコピーしてください。');
        }
        btn.classList.toggle('done', ok);
        if (ok) caption.textContent = caption === btn ? 'コピーしました' : '完了';
        else caption.innerHTML = label;
        timer = setTimeout(function () { btn.classList.remove('done'); caption.innerHTML = label; }, 2200);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); });
      else {
        var ta = document.createElement('textarea'); ta.value = text; ta.style.position = 'fixed'; document.body.appendChild(ta); ta.select();
        var ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
        document.body.removeChild(ta); done(ok);
      }
    });
  });

  // ── 次の夜祭（毎週土曜21時・日本時間）と今週のゲーム ──
  function nextFest(now) {
    var J = 9 * 3600000;
    var j = new Date(now + J); // 日本時間を UTC の入れ物で扱う
    var f = new Date(Date.UTC(j.getUTCFullYear(), j.getUTCMonth(), j.getUTCDate(), 21, 0, 0));
    f.setUTCDate(f.getUTCDate() + ((6 - j.getUTCDay() + 7) % 7));
    if (now + J > f.getTime() + 90 * 60000) f.setUTCDate(f.getUTCDate() + 7);
    var first = Date.UTC(2026, 10, 7, 21, 0, 0); // 最初の夜祭は開幕の夜
    if (f.getTime() < first) f = new Date(first);
    var week = Math.max(0, Math.floor((Date.UTC(f.getUTCFullYear(), f.getUTCMonth(), f.getUTCDate()) - Date.UTC(2026, 0, 5)) / 604800000));
    var idx = [], names = [];
    for (var k = 0; k < 3; k++) { var g = (week * 3 + k) % GAMES.length; idx.push(g); names.push(GAMES[g].name); }
    return { at: f.getTime() - J, month: f.getUTCMonth() + 1, day: f.getUTCDate(), game: { name: names.join('・'), desc: '遊びを3つ続けて、合計の点で順位。最後は櫓の上で表彰。' }, idx: idx, week: week };
  }

  // 残り時間は毎秒、案内文と日付は状態が変わった時だけ更新。
  var lastEvent;
  function tick() {
    if (document.hidden) return;
    var now = Date.now();
    var left = SEASON_START - now;
    var sc = split(left);
    $$('[data-season-short]').forEach(function (el) { el.textContent = left <= 0 ? '開催中' : '開幕まで ' + sc.d + '日 ' + sc.h + ':' + sc.m + ':' + sc.s; });
    $$('[data-season-cd]').forEach(function (el) {
      if (left <= 0) { el.hidden = true; return; }
      ['d', 'h', 'm', 's'].forEach(function (k) { var b = $('[data-u="' + k + '"]', el); if (b) b.textContent = sc[k]; });
    });
    $$('[data-season-live]').forEach(function (el) { el.hidden = left > 0; });
    $$('[data-season-pre]').forEach(function (el) { el.hidden = left <= 0; });
    var f = nextFest(now), fc = split(f.at - now), live = now >= f.at;
    // 開幕の夜がそのまま最初の夜祭のときは、同じ秒読みを2回並べない（シーズンの秒読みがあるページだけ）
    var twin = !live && Math.abs(f.at - SEASON_START) < 60000 && !!$('[data-season-cd]');
    $$('[data-fest-cd]').forEach(function (el) { if (twin && el.closest('[data-twin-hide]')) { el.hidden = true; return; } el.hidden = false; ['d', 'h', 'm', 's'].forEach(function (k) { var b = $('[data-u="' + k + '"]', el); if (b) b.textContent = fc[k]; }); });
    liveBar(f, now);
    var event = [f.at, live, twin].join('/');
    if (event === lastEvent) return;
    lastEvent = event;
    $$('[data-fest-date]').forEach(function (el) {
      el.innerHTML = (live ? '夜祭を開催中 ' : '次の夜祭は ') +
        '<span class="fest-when">' + f.month + '月' + f.day + '日（土）</span><wbr><span class="fest-when">21:00</span>';
    });
    $$('[data-fest-lead]').forEach(function (el) { el.textContent = live ? 'ただいま開催中です。今すぐログインして参加できます。' : twin ? '開幕の夜が、最初の夜祭です。21時の開幕と同時に、120秒の募集が始まります。' : '21時になると、120秒の募集が始まります。何もしなければ参加です。'; });
    $$('[data-fest-game]').forEach(function (el) { el.textContent = f.game.name; });
    $$('[data-fest-desc]').forEach(function (el) { el.textContent = f.game.desc; });
    $$('[data-rot]').forEach(function (el) { el.setAttribute('data-now', f.idx.join(' ')); $$('[data-g]', el).forEach(function (r) { r.classList.toggle('cur', f.idx.indexOf(+r.getAttribute('data-g')) >= 0); }); });
  }
  // ── 夜祭の帯：開始30分前から「まもなく」、開催中は「いま」 ──
  var bar = null, barOff = false;
  try { barOff = sessionStorage.getItem('liveOff') === '1'; } catch (e) {}
  function liveBar(f, now) {
    var left = f.at - now, live = now >= f.at && now < f.at + 90 * 60000, soon = left > 0 && left <= 30 * 60000;
    if (!(live || soon) || barOff) { if (bar) bar.hidden = true; return; }
    if (!bar) {
      bar = document.createElement('div');
      bar.className = 'live';
      bar.innerHTML = '<span class="live-i" aria-hidden="true"></span><span class="live-t"></span><a href="events.html" class="live-a">夜祭について</a><button type="button" class="live-c" data-copy="' + ADDRESS + '">アドレスをコピー</button><button type="button" class="live-x" aria-label="この帯を閉じる">×</button>';
      document.body.appendChild(bar);
      bar.querySelector('.live-x').addEventListener('click', function () { barOff = true; bar.hidden = true; try { sessionStorage.setItem('liveOff', '1'); } catch (e) {} });
      bar.querySelector('.live-c').addEventListener('click', function () {
        if (navigator.clipboard) navigator.clipboard.writeText(ADDRESS).then(function () { toast('アドレスをコピーしました', ADDRESS); });
      });
    }
    bar.hidden = false;
    bar.classList.toggle('now', live);
    var s = split(left);
    bar.querySelector('.live-t').innerHTML = live ? '<b>いま夜祭を開催中</b><span>今夜は「' + f.game.name + '」</span>' : '<b>今夜21時から夜祭</b><span class="dot">あと ' + s.m + ':' + s.s + '</span>';
  }

  tick(); setInterval(tick, 1000);
  document.addEventListener('visibilitychange', tick);

  // ── いまの参加人数（サーバーが動いているときだけ表示） ──
  var on = $('[data-online]');
  if (on && window.fetch) {
    fetch('https://api.mcsrvstat.us/3/' + ADDRESS).then(function (r) { return r.json(); }).then(function (d) {
      if (d && d.online && d.players) { on.querySelector('b').textContent = d.players.online; on.classList.add('on'); }
    }).catch(function () {});
  }

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(pointer: fine)').matches;

  // ── 予告編：再生すると劇場のように、まわりを暗くする ──
  $$('[data-film]').forEach(function (box) {
    var v = $('video', box), btn = $('.film-play', box);
    var exit = function () { document.body.classList.remove('theater'); };
    var play = function () {
      v.controls = true;
      v.play().catch(function () { box.classList.add('on'); });
    };
    // トップからはその場で再生。動画は一つだけにし、閉じたら元の位置へ戻す。
    var link = $('[data-trailer]');
    if (link && window.HTMLDialogElement) {
      var dialog = document.createElement('dialog');
      dialog.className = 'cinema';
      dialog.setAttribute('aria-label', '灯原の予告編');
      dialog.innerHTML = '<div><b>灯原　予告編</b><button class="mk-x" type="button" aria-label="予告編を閉じる">×</button></div>';
      document.body.appendChild(dialog);
      link.addEventListener('click', function (e) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
        e.preventDefault();
        dialog.appendChild(v);
        document.body.classList.add('cinema-open');
        dialog.showModal();
        play();
      });
      dialog.addEventListener('click', function (e) {
        if (e.target.closest('button')) dialog.close();
        if (e.target !== dialog) return;
        var r = dialog.getBoundingClientRect();
        if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close();
      });
      dialog.addEventListener('close', function () {
        v.pause(); exit(); box.prepend(v); box.classList.remove('on'); v.controls = false;
        document.body.classList.remove('cinema-open');
      });
    }
    btn.addEventListener('click', play);
    v.addEventListener('play', function () { if (!box.contains(v)) return; box.classList.add('on'); document.body.classList.add('theater'); });
    v.addEventListener('pause', exit);
    v.addEventListener('ended', function () { if (!box.contains(v)) return; exit(); box.classList.remove('on'); v.controls = false; });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && document.body.classList.contains('theater')) v.pause(); });
    document.addEventListener('click', function (e) { if (document.body.classList.contains('theater') && !box.contains(e.target)) v.pause(); });
  });

  // ── 深さの目盛り（PC）：いま読んでいる地層の Y を右端に ──
  var alt = $('.alt'), depths = $$('.stratum .depth');
  if (alt && depths.length > 1 && 'IntersectionObserver' in window) {
    var altT = $('.alt-t', alt), al = $('.alt-l', alt);
    var secs = depths.map(function (d) { return { el: d.closest('.stratum'), t: d.textContent.trim() }; });
    var pick = function () {
      var y = window.innerHeight * 0.45, cur = null;
      secs.forEach(function (s) { var r = s.el.getBoundingClientRect(); if (r.top < y && r.bottom > y) cur = s; });
      var doc = document.documentElement, p = Math.min(1, Math.max(0, window.scrollY / Math.max(1, doc.scrollHeight - window.innerHeight)));
      al.style.top = altT.style.top = (p * 100).toFixed(2) + '%';
      alt.classList.toggle('on', !!cur);
      if (cur && altT.textContent !== cur.t) { altT.textContent = cur.t; altT.classList.remove('pop'); void altT.offsetWidth; altT.classList.add('pop'); }
    };
    var tk = false;
    window.addEventListener('scroll', function () { if (!tk) { tk = true; requestAnimationFrame(function () { tk = false; pick(); }); } }, { passive: true });
    pick();
  }

  // ── 灯りを持って歩く（PC）：マウスのまわりだけ、ほんのり明るい ──
  var glow = $('.glow');
  if (glow && fine && !reduce) {
    var gx = 0, gy = 0, gt = false;
    window.addEventListener('pointermove', function (e) {
      gx = e.clientX; gy = e.clientY;
      if (!gt) { gt = true; requestAnimationFrame(function () { gt = false; glow.style.transform = 'translate(' + gx + 'px,' + gy + 'px)'; glow.classList.add('on'); }); }
    }, { passive: true });
    document.addEventListener('pointerleave', function () { glow.classList.remove('on'); });
  }

  // 稜線の向こう側。同じ里を対岸から見る。絵は初回のみ描画、流星と天灯はCSSで動かす。
  (function () {
    var sky = $('.hero:not(.hero-top) .sky');
    var ridge = sky && $(':scope > .ridge', sky.parentElement);
    if (!ridge) return;
    var canvas = document.createElement('canvas'), ctx = canvas.getContext('2d');
    if (!ctx) return;
    var w=canvas.width=640, h=canvas.height=174;
    var scene = document.createElement('div');
    scene.className='far-bank';
    scene.setAttribute('aria-hidden','true');
    scene.appendChild(canvas);
    var seed=104, coast=118;
    function random(){seed=seed*16807%2147483647; return seed/2147483647;}
    function box(x,y,width,height,paint){
      ctx.fillStyle=paint;
      ctx.fillRect(Math.round(x),Math.round(y),Math.ceil(width),Math.ceil(height));
    }
    function haze(x,y,r,tint){
      var glow=ctx.createRadialGradient(x,y,0,x,y,r);
      glow.addColorStop(0,tint);glow.addColorStop(1,'transparent');
      box(x-r,y-r,2*r,2*r,glow);
    }
    function pine(x,y,r,col){
      box(x-1,y-r*2,2,r*2,col);
      for(var j=0;j<4;j++) {
        var a=r*(1-.22*j);
        box(x-a,y-r*(1+j*.59),2*a,a*.9+1,col);
      }
    }
    function grove(x,y,size){
      box(x-2,y-size,4,size,'#241834');
      for(var j=0;j<34;j++){
        var angle=random()*Math.PI*2, r=random()*size*.94;
        var u=x+Math.cos(angle)*r, v=y-size+Math.sin(angle)*r*.55;
        box(u-4,v,9,6,v>y-size?'#592752':'#9f4468');
        box(u-4,v,9,2,random()>.5?'#be537d':'#783569');
        box(u-2,v,2,1,'#ff9c97');
      }
    }
    function hall(x,y,r,floors){
      var wood='#381d30', roof='#12152e';
      for(var j=0;j<floors;j++) {
        var tall=Math.round(r*.69);
        box(x-r-2,y-2,2*r+4,3,roof);
        box(x-r,y-tall,2*r,tall-2,wood);
        for(var u=-r+1;u<r-1;u+=3){
          box(x+u,y-tall+1,2,tall-4,random()>.22?'#ffad58':'#bb5435');
          box(x+u,y-tall+1,2,2,'#ffe190');
          box(x+u,y-5,2,1,'#ce673e');
        }
        y-=tall;
        box(x-r-4,y-2,2*r+8,2,'#81373a');
        box(x-r-4,y-1,2*r+8,1,'#ff9957');
        haze(x,y+3,r*1.7,'#ff83277a');
        for(var a=0;a<r+5;a+=3){
          var span=r+6-a;
          box(x-span,y-4,span*2,3,roof);
          box(x-span,y-4,span*2,1,'#41426a');
          y-=2;
        }
        [-1,1].forEach(function(s){
          var cx=x+s*(r+6),cy=y+2*Math.ceil((r+5)/3);
          box(cx-2,cy-6,4,4,roof);box(cx-1,cy-7,2,1,'#f49e6b');
          box(cx-1,cy,2,3,'#ffac5e');haze(cx,cy,6,'#ffa339ae');
        });
        r=Math.max(6,r-2);
      }
      if(floors>1){
        box(x-1,y-16,2,15,roof);
        for(var i=0;i<4;i++) box(x-3,y-4-3*i,6,1,'#da7748');
        box(x-1,y-17,2,2,'#fff3c2');haze(x,y-16,8,'#ffb355aa');
      }
    }
    // 各地の目印。以下は 640×174 の対岸の座標で、最後に水面にも描き込む。
    function gate(x,y){
      var red='#ae3745', dark='#281934';
      [-1,1].forEach(function(d){
        var a=x+d*24;
        box(a-4,y-50,8,51,red);box(a-4,y-50,2,51,'#ff8051');
        box(a+2,y-50,2,51,'#742137');box(a-5,y-9,10,10,dark);
        box(a-6,y-4,12,2,'#574455');
        box(x+d*34-1,y-48,1,14,dark);
        light(x+d*34,y-32);
      });
      box(x-36,y-38,72,4,red);box(x-36,y-38,72,1,'#ff9251');
      box(x-40,y-50,80,5,red);box(x-40,y-46,80,1,'#ff9251');
      box(x-42,y-53,84,4,dark);box(x-42,y-53,84,1,'#8987aa');
      [-1,1].forEach(function(d){
        box(x+d*39-4,y-55,9,5,dark);box(x+d*43-2,y-57,5,4,dark);
      });
      box(x-5,y-47,10,14,'#ffb256');box(x-4,y-46,8,12,'#462039');
      box(x-1,y-44,2,8,'#ffb256');
    }
    function light(x,y){
      box(x-3,y-4,7,9,'#311e30');box(x-4,y-5,9,2,'#1c182e');
      box(x-2,y-3,5,6,'#ffb044');box(x-1,y-2,3,4,'#fff8cb');
      haze(x,y,13,'#ff9d3ccc');
    }
    function mill(x,y){
      hall(x,y,15,1);
      box(x-10,y-41,20,41,'#381f35');
      for(var i=0;i<5;i++) box(x-12+2*i,y-42-3*i,24-4*i,3,'#18213e');
      for(var i=0;i<6;i++) box(x-8+i*3,y-34,2,6,'#fbac55');
      // 羽根の小さなレイヤーだけを回し、山と水面は描き直さない。
      var blades=document.createElement('canvas'), background=ctx;
      blades.className='mill-sails';
      blades.width=blades.height=90;
      blades.style.left=(x/w*100)+'%';
      blades.style.top=((y-42)/h*100)+'%';
      ctx=blades.getContext('2d');
      if (!ctx) { ctx=background; return; }
      ctx.translate(45-x,45-y+42);
      for(var i=0;i<4;i++){
        var a=i*Math.PI/2+.52;
        for(var j=2;j<=38;j++){
          var u=x+Math.cos(a)*j,v=y-42+Math.sin(a)*j;
          if(j>11) for(var m=1;m<9;m++) box(u-Math.sin(a)*m,v+Math.cos(a)*m,2,2,j%7===0?'#8c5642':'#ffd89c');
          box(u-1,v-1,3,3,'#3e2332');
        }
      }
      light(x,y-42);
      ctx=background;
      scene.appendChild(blades);
    }
    function ship(x,y){
      for(var i=0;i<5;i++) box(x-43+i*3,y-13+i*3,86-i*6,3,i===1?'#c65043':'#251a33');
      for(var m=-1;m<2;m++){
        var mast=x+m*23,top=y-75+Math.abs(m)*17;
        box(mast,top,2,y-top-12,'#261731');
        for(var k=0;k<5;k++){
          var width=9+k*3;
          box(mast-width/2,top+6+6*k,width,6,m?'#be4557':'#ff9661');
          box(mast-width/2,top+6+6*k,width,1,'#54223c');
          box(mast-width/2,top+7+6*k,1,4,'#ffcc75');
        }
        box(mast+2,top,10,3,'#ffe58e');
      }
      for(var k=-3;k<=3;k++) light(x+k*11,y-16);
    }
    function observatory(x,y){
      var blue='#172342';
      box(x-23,y-28,46,30,blue);
      for(var j=0;j<12;j++){
        var span=Math.round(24*Math.sqrt(1-j*j/144));
        box(x-span,y-29-j*2,span*2,2,j%4===0?'#6292ab':'#2a5073');
        box(x+4,y-29-j*2,3,2,'#131931');
      }
      for(var j=-3;j<=3;j++) box(x+6*j-1,y-20,3,10,'#f5ae52');
      box(x-27,y-26,54,2,'#fac96c');
      for(var i=0;i<25;i++) box(x+6+i,y-42-i,i>19?10:7,8,i===23?'#e7be74':'#142039');
      light(x+34,y-64);
    }
    function fireworks(x,y,colour){
      var burst=document.createElement('span');
      burst.className='burst';
      burst.style.cssText='left:'+x+'%;top:'+y+'%;color:'+colour;
      var sparks=[];
      for(var i=0;i<48;i++){
        var a=Math.PI*2*i/24,r=i<24?30+random()*13:13+random()*10;
        sparks.push(Math.round(r*Math.cos(a))+'px '+Math.round(r*Math.sin(a))+'px 0 currentColor');
      }
      burst.style.boxShadow=sparks.join(',');
      scene.appendChild(burst);
    }
    var land=document.body.dataset.land;
    var palette={
      gate:['#8539569f','#f99a76'], harbour:['#337fa49c','#ffbe83'],
      stars:['#5244b087','#ac8de9'], mill:['#2483808f','#ffb962'],
      festival:['#ad49888a','#ff9762'], village:['#9c55917d','#ff9568']
    }[land] || ['#9c55917d','#ff9568'];
    var dusk=ctx.createLinearGradient(0,0,0,coast);
    dusk.addColorStop(0,'#44369b00');dusk.addColorStop(.49,palette[0]);dusk.addColorStop(1,palette[1]);
    box(0,0,w,coast,dusk);
    for(var layer=0;layer<3;layer++){
      var colour=['#59477d','#373765','#232653'][layer];
      for(var x=0;x<w;x+=4){
        var y=76+layer*16+Math.sin(x/19+layer)*10+Math.cos(x/8)*3+random()*4;
        box(x,y,4,coast-y,colour);
        if(layer && random()>.45) pine(x,y+6,random()*5,colour);
      }
    }
    for(var x=4;x<w;x+=24+Math.floor(random()*17)) hall(x,coast-2,5+Math.floor(random()*5),1);
    box(0,coast-5,w,5,'#151536');
    hall(414,coast-3,10,2);
    hall(596,coast-2,10,1);
    for(var i=0;i<18;i++) pine(338+random()*314,coast+1,3+random()*4,'#101532');
    if(land==='gate'){
      grove(453,coast,29); grove(581,coast,27);
      gate(516,coast);
    } else if(land==='harbour'){
      ship(516,coast);
      for(var j=0;j<7;j++){
        var gleam=document.createElement('span');
        gleam.className='water-shine';
        gleam.style.cssText='left:'+(62+random()*32)+'%;top:'+(69+random()*8)+'%;animation-delay:'+(-j*.73)+'s';
        scene.appendChild(gleam);
      }
    } else if(land==='mill'){
      mill(520,coast-3);
      pine(480,coast,12,'#101532');pine(563,coast,9,'#101532');
    } else if(land==='stars'){
      observatory(518,coast-2);
      var path=[[410,31],[434,20],[461,30],[475,19],[508,27],[530,16]];
      ctx.strokeStyle='#d9dcff70';
      ctx.beginPath();
      path.forEach(function (a) {
        ctx.lineTo(a[0],a[1]);
        haze(a[0],a[1],8,'#b395ffcc');
        box(a[0]-1,a[1]-1,3,3,'#ffeefd');
      });
      ctx.stroke();
    } else {
      hall(518,coast-6,14,3);
      grove(485,coast,19);grove(552,coast,21);
      if(land==='festival'){
        fireworks(71,28,'#ffb986'); fireworks(90,24,'#ff89bc'); fireworks(62,42,'#87dfff');
      }
    }
    // 折り返した灯りを行ごとにずらし、水面の波にする
    for(var row=0;row<h-coast;row++){
      var offset=Math.round((random()-.5)*(row*.27+2));
      ctx.drawImage(canvas,0,coast-1-row,w,1,offset,coast+row,w,1);
      box(0,coast+row,w,1,'rgba(24,33,72,'+(.32+row*.01)+')');
    }
    for(var j=0;j<170;j++) box(308+random()*335,coast+random()*34,random()*8,1,random()>.67?'#ffa45996':'#626ca084');
    for(var j=0;j<13;j++){
      var lamp=document.createElement('i');
      lamp.style.left=(50+random()*47)+'%';
      lamp.style.bottom=(36+random()*45)+'%';
      lamp.style.setProperty('--drift', (7+random()*8).toFixed(2)+'s');
      lamp.style.animationDelay=(-random()*9)+'s';
      scene.appendChild(lamp);
    }
    sky.parentElement.insertBefore(scene,ridge);
  })();

  // ── 星 ──
  $$('.stars').forEach(function (box) {
    // トップの3Dの夜空と同じ：小さな四角い星を多めに、明るい星だけ少しにじませる
    var n = window.innerWidth < 760 ? 70 : 140, h = '';
    for (var i = 0; i < n; i++) {
      var r0 = rnd(), z = r0 > 0.93 ? 3 : r0 > 0.55 ? 2 : 1, d = 0.4 + rnd() * 1.8, y = Math.pow(rnd(), 1.4) * 72;
      h += '<span class="star' + (z === 3 ? ' big' : '') + '" style="left:' + (rnd() * 100).toFixed(2) + '%;top:' + y.toFixed(2) + '%;width:' + z + 'px;height:' + z + 'px;--o:' + (0.45 + rnd() * 0.5).toFixed(2) + ';animation-delay:' + d.toFixed(2) + 's,' + (d + rnd() * 3).toFixed(2) + 's;animation-duration:1s,' + (2 + rnd() * 4).toFixed(2) + 's"></span>';
    }
    box.innerHTML = h;
  });

  // ── トップの景色（地形・灯籠・灯路） ──
  var scene = $('[data-scene]');
  if (scene) {
    var hills = function (w, h, step, base, amp, f1, f2) {
      var p = '0,' + h;
      for (var x = 0; x < w; x += step) {
        var y = Math.max(4, Math.round((h - (base + amp * Math.sin(x / f1) + amp * 0.55 * Math.sin(x / f2 + 1.3))) / 8) * 8);
        p += ' ' + x + ',' + y + ' ' + (x + step) + ',' + y;
      }
      return p + ' ' + w + ',' + h;
    };
    var at = { 4: 0, 10: 1, 17: 2, 24: 3, 30: 4, 37: 5, 44: 6 }, cols = '', road = [];
    var tpl = $('#tpl-cast'), who = tpl ? $$('.who', tpl.content) : [];
    var put = { 13: who[0], 41: who[1] };
    for (var i = 0; i < 48; i++) {
      var hh = Math.max(3, Math.round(4 + 1.6 * Math.sin(i * 0.42) + 1.2 * Math.sin(i * 0.19 + 2) + (rnd() > 0.8 ? 1 : 0)));
      var li = at[i], has = li !== undefined, d2 = 2.6 + (has ? li : 0) * 0.3;
      cols += '<div class="col" style="height:' + (hh * 26) + 'px">' + (has ? '<div class="lan"><div class="lan-glow" style="animation-delay:' + d2.toFixed(2) + 's,' + (d2 + 0.8).toFixed(2) + 's"></div><div class="lan-cap"></div><div class="lan-head" style="animation-delay:' + d2.toFixed(2) + 's"></div><div class="lan-post"></div></div>' : '') + (put[i] ? put[i].outerHTML : '') + '</div>';
      if (has) road.push(((i + 0.5) * 30).toFixed(0) + ',' + (300 - hh * 26 - 40));
    }
    scene.innerHTML =
      '<div class="layer" style="height:260px"><svg viewBox="0 0 960 250" preserveAspectRatio="none"><polygon points="' + hills(960, 250, 32, 150, 40, 120, 53) + '" fill="#17274E"/></svg></div>' +
      '<div class="layer" style="height:210px"><svg viewBox="0 0 960 200" preserveAspectRatio="none"><polygon points="' + hills(960, 200, 20, 96, 30, 80, 37) + '" fill="#1F3460"/></svg></div>' +
      '<div class="layer" style="height:300px"><div class="terrain">' + cols + '</div><svg class="road" viewBox="0 0 1440 300" preserveAspectRatio="none"><polyline class="road-base" points="' + road.join(' ') + '" pathLength="100"/><polyline class="road-flow" points="' + road.join(' ') + '" pathLength="100"/></svg></div>';
  }

  // ── 夜祭の提灯 ──
  $$('[data-garland]').forEach(function (g) {
    var h = '<svg viewBox="0 0 100 40" preserveAspectRatio="none" style="position:absolute;left:0;top:0;width:100%;height:60px"><path d="M0 2 Q50 40 100 2" fill="none" stroke="rgba(238,234,248,.35)" stroke-width="0.4"/></svg>';
    for (var i = 0; i < 11; i++) {
      var t = (i + 0.5) / 11, sag = 1 - Math.pow(2 * t - 1, 2), pink = i % 2 === 1;
      h += '<div class="gl" style="left:calc(' + (t * 100).toFixed(2) + '% - 11px);animation-delay:' + (-i * 0.37).toFixed(2) + 's"><s style="height:' + (6 + sag * 46 + (i % 3) * 10).toFixed(0) + 'px"></s><u></u><b style="background:' + (pink ? '#F29BB8' : '#F2B544') + ';box-shadow:0 0 22px 6px ' + (pink ? 'rgba(242,155,184,.5)' : 'rgba(242,181,68,.55)') + '"></b></div>';
    }
    g.innerHTML = h;
  });

  // 章・Wiki を移動しても、横に長いナビの現在地を画面内に置く
  function centerLinks() {
    $$('.wsw, .wside').forEach(function (nav) {
      var current = $('a[aria-current]', nav);
      if (!current || nav.scrollWidth <= nav.clientWidth) return;
      var r = current.getBoundingClientRect();
      nav.scrollLeft += r.left - nav.getBoundingClientRect().left + (r.width - nav.clientWidth) / 2;
    });
  }
  if (document.fonts) document.fonts.ready.then(centerLinks);
  else centerLinks();

  // ── 機種の切り替え ──
  $$('[role="tablist"]').forEach(function (list) {
    var tabs = $$('[role="tab"]', list);
    var show = function (tab, focus, clicked) {
      tabs.forEach(function (t) {
        var onNow = t === tab;
        t.setAttribute('aria-selected', onNow ? 'true' : 'false');
        t.tabIndex = onNow ? 0 : -1;
        var p = document.getElementById(t.getAttribute('aria-controls'));
        if (p) p.hidden = !onNow;
      });
      var note = $('[data-device-note]');
      if (note && tab.closest('#join')) note.hidden = true;
      if (focus) tab.focus();
      if (tab.closest('#join') && (focus || clicked)) {
        history.replaceState(null, '', '#' + tab.id.slice(2));
      }
    };
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function (e) { show(t, false, e.isTrusted); });
      t.addEventListener('keydown', function (e) {
        if (list.closest('#join') && mobile.matches && (e.key === 'ArrowDown' || e.key === 'ArrowUp')) {
          e.preventDefault(); show(tabs[(i + 2) % 4], true); return;
        }
        if (e.key === 'Home' || e.key === 'End') { e.preventDefault(); show(tabs[e.key === 'Home' ? 0 : tabs.length - 1], true); }
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); show(tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length], true); }
      });
    });
  });

  // ── #名前 でそのタブを開く（遊び方を選ぶ など） ──
  function openHash() {
    var name = location.hash.slice(1);
    if (!name) return;
    var tab = document.getElementById('t-' + name);
    if (!tab || tab.getAttribute('role') !== 'tab') return;
    tab.click();
    var join = tab.closest('#join');
    if (join) join.scrollIntoView({ behavior: 'instant' });
  }
  openHash(); window.addEventListener('hashchange', openHash);

  // ── はじめる：スマホ・ゲーム機で開いたら、その機種のタブを先に開く ──
  (function () {
    var ua = navigator.userAgent || '';
    var mob = /iPhone|iPad|iPod|Android/i.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
    var con = /Nintendo|PlayStation|Xbox/i.test(ua);
    var id = con ? 't-con' : mob ? 't-mob' : null;
    var t = id && document.getElementById(id);
    if (t && (!location.hash || location.hash === '#join')) t.click();
    if (t && t.getAttribute('aria-selected') === 'true') { var h = document.querySelector('[data-device-note]'); if (h) h.hidden = false; }
  })();

  // ── サイト内を探す（Ctrl+K / ⌘K / 虫めがね） ──
  (function () {
    var limit = 40, IDX = null, pending, box = null, input, list, cur = 0, kind = 'すべて', hits = [];
    // 種類のしぼりこみは、索引にある種類から作る（見つかる種類は、かならず選べる）
    var KINDS = ['すべて'];
    var norm = function (s) {
      return (s || '').toLowerCase().replace(/[Ａ-Ｚａ-ｚ０-９]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0xFEE0); })
        .replace(/[ァ-ヶ]/g, function (c) { return String.fromCharCode(c.charCodeAt(0) - 0x60); });
    };
    function load() {
      if (IDX) return Promise.resolve(IDX);
      if (pending) return pending;
      pending = fetch('assets/search.json').then(function (r) { return r.json(); }).then(function (d) {
        IDX = d.map(function (x) { x._t = norm(x.t); x._s = norm(x.s); x._a = norm(x.a || ''); if (KINDS.indexOf(x.k) < 0) KINDS.push(x.k); return x; }); return IDX;
      }).finally(function () { pending = null; });
      return pending;
    }
    function build() {
      box = document.createElement('dialog');
      box.className = 'qs';
      box.setAttribute('aria-label', 'サイト内を探す');
      box.innerHTML = '<div class="qs-in"><div class="qs-f"><input type="search" autofocus aria-label="ことばで探す" placeholder="例：入れない、灯籠、帰りたい" autocomplete="off" enterkeyhint="go">' +
        '<button class="mk-x" type="button" aria-label="検索を閉じる">×</button></div>' +
        '<div class="qs-k" role="group" aria-label="種類"></div><span class="qs-status" role="status"></span><span class="sr" role="status"></span>' +
        '<ul class="qs-l" aria-label="検索結果"></ul><p class="qs-h mu"><span>↑↓ でえらぶ</span><span>Enter でひらく</span><span>Esc で閉じる</span></p></div>';
      document.body.appendChild(box);
      input = $('input', box); list = $('.qs-l', box);
      input.addEventListener('input', function () { limit = 40; cur = 0; run(); });
      box.addEventListener('close', function () {
        if (!box.open) document.body.classList.remove('qs-open');
      });
      box.addEventListener('click', function (e) {
        if (e.target === box || e.target.closest('.mk-x, a')) { box.close(); return; }
        if (e.target.closest('.qs-more')) {
          var next = hits.length;
          limit += 40; cur = next;
          run(true);
          var first = $('li[data-i="' + next + '"] a', list);
          if (first) first.focus();
          return;
        }
        if (e.target.closest('.qs-reset')) {
          kind = 'すべて'; cur = 0; limit = 40;
          run(); input.focus(); return;
        }
        var k = e.target.closest('[data-k]');
        if (!k) return;
        kind = k.getAttribute('data-k'); limit = 40; cur = 0; run();
        // 再描画で消えた絞り込みボタンへフォーカスを戻す。
        var selected = $('[aria-pressed="true"]', box);
        selected.focus({ preventScroll: true });
        selected.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      });
      list.addEventListener('mousemove', function (e) {
        var li = e.target.closest('li[data-i]');
        if (li && cur !== +li.dataset.i) { cur = +li.dataset.i; mark(); }
      });
      input.addEventListener('keydown', function (e) {
        if (e.isComposing || e.keyCode === 229) return;
        if (e.key === 'Escape') { e.preventDefault(); box.close(); return; }
        if (!hits.length) return;
        if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
          e.preventDefault(); cur = Math.max(0, Math.min(hits.length - 1, cur + (e.key === 'ArrowDown' ? 1 : -1))); mark(true);
        } else if (e.key === 'Enter') { e.preventDefault(); $('li.on a', list).click(); }
      });
    }
    function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
    function score(x, words) {
      var sc = 0;
      for (var i = 0; i < words.length; i++) {
        var w = words[i], a = x._t.indexOf(w), b = x._s.indexOf(w), c = x._a ? x._a.indexOf(w) : -1;
        if (a < 0 && b < 0 && c < 0) return null;
        sc += c >= 0 ? 60 : a === 0 ? 30 : a > 0 ? 15 : 4;
      }
      if (x._t === words.join(' ')) sc += 100;
      return sc - x.t.length * 0.1;
    }
    function kindsRow(all) {
      // その言葉で見つかる種類だけを、数つきで出す（ないときは全部）
      var n = {};
      (all || []).forEach(function (x) { n[x.k] = (n[x.k] || 0) + 1; });
      var ks = all === null ? KINDS : KINDS.filter(function (k) { return k === 'すべて' || n[k] || k === kind; });
      all = all || [];
      box.querySelector('.qs-k').innerHTML = ks.map(function (k) {
        var c = k === 'すべて' ? all.length : (n[k] || 0);
        return '<button type="button" data-k="' + k + '" aria-pressed="' + (k === kind) + '">' + k + (all.length ? ' <small>' + c + '</small>' : '') + '</button>';
      }).join('');
    }
    function run(extend) {
      if (!IDX || !box.open) return;
      var q = norm(input.value.trim()), words = q.split(/\s+/).filter(Boolean);
      var suggest = !words.length && kind === 'すべて';
      var results = words.length ? IDX.map(function (x) {
        var s = score(x, words);
        return s === null ? null : [s, x];
      }).filter(Boolean).sort(function (a, b) { return b[0] - a[0]; }).map(function (a) { return a[1]; }) : IDX;
      if (!extend) kindsRow(words.length ? results : null);
      var filtered = suggest ? results.filter(function (x) { return x.k === '案内'; }).slice(0, 6)
        : results.filter(function (x) { return kind === 'すべて' || x.k === kind; });
      hits = filtered.slice(0, limit);
      var empty = results.length ? '<button type="button" class="qs-reset">すべての種類で探す（' + results.length + '件）</button>'
        : 'ことばを短くするか、<a href="guide.html">遊び方の目次</a>から探せます。';
      var more = hits.length < filtered.length ? '<li><button class="qs-more" type="button">続きを見る（残り' + (filtered.length - hits.length) + '件）</button></li>' : '';
      var offset = list.scrollTop;
      list.innerHTML = hits.length ? hits.map(function (x, i) {
        return '<li data-i="' + i + '"><a href="' + x.u + '" style="--c:' + (x.c || 'var(--amber)') + '"><span class="qs-kd">' + x.k + '</span><b>' + esc(x.t) + '</b><small>' + esc(x.s) + '</small></a></li>';
      }).join('') + more : '<li class="qs-0"><b>見つかりませんでした</b>' + empty + '</li>';
      list.scrollTop = extend ? offset : 0;
      $('.qs-status', box).textContent = suggest ? 'よく使う案内' : filtered.length + '件中 ' + hits.length + '件を表示';
      mark();
    }
    function mark(scroll) {
      list.querySelectorAll('li[data-i]').forEach(function (li) {
        var on = +li.getAttribute('data-i') === cur;
        li.classList.toggle('on', on);
        if (on && scroll) {
          li.scrollIntoView({ block: 'nearest' });
          $('.sr', box).textContent = (cur + 1) + ' / ' + hits.length + ' ' + hits[cur].t;
        }
      });
    }
    var mk = $('#mokuji'), mkb = $('[data-mk]');
    function open() {
      if (!box) build();
      if (box.open) return;
      if (mk && mk.open) mk.close();
      kind = 'すべて'; limit = 40; cur = 0; hits = []; input.value = '';
      $('.qs-k', box).replaceChildren();
      $('.qs-status', box).textContent = '';
      list.innerHTML = '<li class="qs-0">読みこみ中…</li>';
      document.body.classList.add('qs-open');
      box.showModal();
      input.focus({ preventScroll: true });
      load().then(function () { run(); }).catch(function () {
        list.innerHTML = '<li class="qs-0">読みこめませんでした。<a href="guide.html">遊び方へ</a></li>';
      });
    }
    $$('[data-qs]').forEach(function (b) { b.addEventListener('click', open); });
    if (mk && mkb) {
      var path = location.pathname.split('/').pop() || 'index.html';
      $$('a', mk).forEach(function (a) { if (a.getAttribute('href') === path) a.setAttribute('aria-current', 'page'); });
      mkb.addEventListener('click', function () {
        document.body.classList.add('mk-open'); mkb.setAttribute('aria-expanded', 'true');
        mk.showModal(); mk.scrollTop = 0;
      });
      mk.addEventListener('click', function (e) {
        if (e.target === mk || e.target.closest('a, [data-mk-x]')) mk.close();
      });
      mk.addEventListener('close', function () {
        if (mk.open) return;
        document.body.classList.remove('mk-open'); mkb.setAttribute('aria-expanded', 'false');
      });
    }
    document.addEventListener('keydown', function (e) {
      if (!document.body.classList.contains('cinema-open') && (e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k' && !e.isComposing) {
        e.preventDefault(); if (box && box.open) box.close(); else open();
      }
    });
  })();

  // ── 体験：灯籠を置く、夜にする、灯喰いから守る ──
  var demo = $('[data-demo]');
  if (demo) {
    var narrow = window.matchMedia('(max-width: 640px)').matches;
    var W = narrow ? 10 : 16, H = narrow ? 9 : 7, MAX = 10, LINK = 4.3;
    var grid = $('.grid', demo), msg = $('[data-msg]', demo), nightBtn = $('[data-night]', demo), resetBtn = $('[data-reset]', demo);
    var kinds = [];
    var LX = narrow ? 7.4 : 12, LY = narrow ? 6.8 : 4.4;
    for (var y = 0; y < H; y++) for (var x = 0; x < W; x++) { var dx = x - LX, dy = y - LY; kinds.push(dx * dx / 6 + dy * dy / 2.2 < 1.5 ? 'w' : 'g'); }
    var st = { lan: [], night: false, saved: 0, lost: 0, shard: 0, eater: null };
    var START = narrow ? [22, 26, 35] : [34, 38, 53];
    grid.style.gridTemplateColumns = 'repeat(' + W + ', minmax(0, 1fr))';
    var say = function (t) { msg.textContent = t; };
    var X = function (i) { return i % W; }, Y = function (i) { return Math.floor(i / W); };
    var find = function (i) { for (var k = 0; k < st.lan.length; k++) if (st.lan[k].i === i) return st.lan[k]; return null; };
    var edges = function () {
      var out = [], L = st.lan.filter(function (l) { return !l.out; });
      for (var a = 0; a < L.length; a++) for (var b = a + 1; b < L.length; b++) {
        var ddx = X(L[a].i) - X(L[b].i), ddy = Y(L[a].i) - Y(L[b].i);
        if (ddx * ddx + ddy * ddy <= LINK * LINK) out.push([L[a], L[b]]);
      }
      return out;
    };
    var linksOf = function (l, es) { return es.filter(function (e) { return e[0] === l || e[1] === l; }).length; };
    var COLOR = { g: ['#16241A', '#3D5E2C', '#6FA347'], w: ['#0E1930', '#2A4C82', '#4F7FB8'] };
    var COLOR_DAY = { g: ['#5E8E3F', '#67994A', '#6FA347'], w: ['#3F6CA8', '#4775B0', '#4F7FB8'] };
    var tiles = [];
    grid.innerHTML = kinds.map(function (k, i) { return '<button type="button" class="tile" data-i="' + i + '"></button>'; }).join('') + '<svg class="links" viewBox="0 0 ' + W + ' ' + H + '" preserveAspectRatio="none" aria-hidden="true"><path d="M0 0"/></svg>';
    tiles = $$('.tile', grid);
    var path = $('.links path', grid);
    var draw = function () {
      var es = edges(), safe = 0;
      tiles.forEach(function (t, i) {
        var dmin = 99;
        st.lan.forEach(function (l) { if (l.out) return; var d = Math.max(Math.abs(X(l.i) - X(i)), Math.abs(Y(l.i) - Y(i))); if (d < dmin) dmin = d; });
        var lvl = dmin <= 1 ? 2 : dmin === 2 ? 1 : 0, k = kinds[i], l = find(i);
        if (lvl > 0 && k !== 'w') safe++;
        t.style.backgroundColor = (st.night ? COLOR : COLOR_DAY)[k][lvl];
        t.innerHTML = l ? '<span class="mini' + (l.out ? ' out' : '') + '"></span>' : '';
        t.setAttribute('aria-label', (Y(i) + 1) + '行' + (X(i) + 1) + '列、' + (k === 'w' ? '水' : '草地') + (l ? (l.out ? '、消えた灯籠。押すと灯し直す' : '、灯籠あり') : (lvl > 0 ? '、灯りの中' : '、灯りの外')));
      });
      path.setAttribute('d', es.map(function (e) { return 'M' + (X(e[0].i) + 0.5) + ' ' + (Y(e[0].i) + 0.5) + 'L' + (X(e[1].i) + 0.5) + ' ' + (Y(e[1].i) + 0.5); }).join(' ') || 'M0 0');
      $('[data-s="lan"]', demo).textContent = st.lan.length;
      $('[data-s="road"]', demo).textContent = es.length;
      $('[data-s="saved"]', demo).textContent = st.saved;
      $('[data-s="shard"]', demo).textContent = st.shard;
      nightBtn.textContent = st.night ? '朝にする' : '夜にする';
      nightBtn.setAttribute('aria-pressed', st.night ? 'true' : 'false');
    };
    var killEater = function (byPlayer) {
      var e = st.eater; if (!e) return;
      clearInterval(e.timer); e.el.remove(); st.eater = null;
      if (byPlayer) { st.saved++; st.shard++; say('灯喰いを倒して、灯りを守りました。欠片をひとつ手に入れました。欠片を集めると、加護を解放できます。'); draw(); }
    };
    var spawn = function () {
      if (!st.night || st.eater) return;
      var es = edges(), lit = st.lan.filter(function (l) { return !l.out; });
      if (lit.length < 3) { say('灯籠が3基より少ないあいだは、灯喰いは来ません。小さな拠点は狙われないきまりです。'); return; }
      lit.sort(function (a, b) { return linksOf(a, es) - linksOf(b, es); });
      var t = lit[0], n = linksOf(t, es), need = 3200 + n * 1800, t0 = Date.now();
      var el = document.createElement('button');
      el.type = 'button'; el.className = 'eater'; el.setAttribute('aria-label', '灯喰い。押して倒す');
      el.innerHTML = '<span></span><em><b></b></em>';
      el.style.width = (100 / W) + '%';
      el.style.left = ((X(t.i) + (X(t.i) < W - 1 ? 1.5 : -0.5)) / W * 100) + '%';
      el.style.top = ((Y(t.i) + 0.5) / H * 100) + '%';
      grid.appendChild(el);
      var e = { el: el, target: t };
      el.addEventListener('click', function (ev) { ev.stopPropagation(); killEater(true); });
      say('灯喰いが、灯路の少ない端の灯籠を喰いはじめました。灯喰いを押して倒してください。灯路が ' + n + ' 本つながっているので、喰い終わるまで ' + (need / 1000).toFixed(1) + ' 秒です。');
      e.timer = setInterval(function () {
        var p = (Date.now() - t0) / need;
        el.querySelector('b').style.width = Math.min(100, p * 100) + '%';
        if (p >= 1) {
          t.out = true; st.lost++; killEater(false);
          say('灯籠が喰われて、青い冷たい火になりました。そこを通っていた灯路も消えています。青い灯籠を押すと、灯し直せます。');
          draw();
        }
      }, 80);
      st.eater = e;
    };
    grid.addEventListener('click', function (ev) {
      var t = ev.target.closest('.tile'); if (!t) return;
      var i = Number(t.getAttribute('data-i')), l = find(i);
      if (l && l.out) { l.out = false; say('灯し直しました。本番では、他の人の灯籠を灯し直すと経験値がもらえます。'); draw(); return; }
      if (l) {
        if (st.eater && st.eater.target === l) killEater(false);
        st.lan.splice(st.lan.indexOf(l), 1); say('灯籠を取り除きました。'); draw(); return;
      }
      if (kinds[i] === 'w') { say('水の上には灯籠を置けません。'); return; }
      if (st.lan.length >= MAX) { say('この体験では、灯籠は ' + MAX + ' 基までです。どれかを取り除いてください。'); return; }
      var before = edges().length; st.lan.push({ i: i, out: false }); var after = edges().length;
      say(after > before ? '灯路がつながりました。灯路の上は足が速くなり、つながるほど灯喰いに喰われにくくなります。' : '灯籠を置きました。近くにもう1基置くと、灯路でつながります。');
      draw();
    });
    nightBtn.addEventListener('click', function () {
      st.night = !st.night;
      if (!st.night) { killEater(false); say('朝になりました。本番では、夜明けに、つながっている灯籠へ火が戻ります。'); }
      else say('夜になりました。まもなく灯喰いが来ます。');
      draw();
      if (st.night) setTimeout(spawn, 1200);
    });
    resetBtn.addEventListener('click', function () {
      killEater(false);
      st.lan = START.map(function (i) { return { i: i, out: false }; }); st.night = false; st.saved = 0; st.lost = 0; st.shard = 0;
      say('最初の配置に戻しました。'); draw();
    });
    setInterval(function () { if (st.night && !st.eater) spawn(); }, 3800);
    st.lan = START.map(function (i) { return { i: i, out: false }; });
    draw();
  }
})();
// スマホでは、いちばん下のサイトの地図を閉じておく（見出しを押すと開く）
(function () {
  if (!window.matchMedia('(max-width: 760px)').matches) return;
  Array.prototype.forEach.call(document.querySelectorAll('details.fm'), function (d) { d.open = false; });
})();

