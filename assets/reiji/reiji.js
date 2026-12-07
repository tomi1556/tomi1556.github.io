// 零時会：黒塗りをめくる・合言葉
(function () {
  document.querySelectorAll('.rd').forEach(function (b) {
    function lift() {
      if (b.getAttribute('aria-expanded') === 'true') return;
      b.setAttribute('aria-expanded', 'true');
      b.removeAttribute('aria-label');
      b.removeAttribute('role');
      b.removeAttribute('tabindex');
    }
    b.addEventListener('click', lift);
    b.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); lift(); }
    });
  });
  var f = document.getElementById('pw'), inp = document.getElementById('pw-in'), msg = document.getElementById('pw-msg'), last = document.getElementById('last');
  if (!f) return;
  var KEY = 'tomoshibara.reiji.pass';
  function norm(s) {
    s = (s || '').normalize('NFKC').replace(/\s/g, '').replace(/です|だ|。|\.|!|！/g, '');
    return s;
  }
  var OK = ['零時', 'れいじ', 'レイジ', '0時', '00時', '0:00', '00:00', '24:00', '24時', '午前0時', '午前零時', 'じゅうにじ', '12時', '午前12時', 'midnight', 'reiji'];
  function open(first) {
    last.hidden = false;
    if (first) { last.classList.add('show'); last.setAttribute('tabindex', '-1'); last.focus({ preventScroll: true }); last.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
    msg.textContent = '……零時です。おかえりなさい。';
    inp.value = '零時';
  }
  try { if (localStorage.getItem(KEY) === '1') open(false); } catch (e) { /* 覚えられない所 */ }
  var miss = 0;
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var a = norm(inp.value);
    if (!a) { msg.textContent = '答えてください。'; return; }
    if (OK.indexOf(a) >= 0 || OK.indexOf(a.toLowerCase()) >= 0) {
      try { localStorage.setItem(KEY, '1'); } catch (e2) { /* 覚えられない所 */ }
      open(true);
      return;
    }
    miss++;
    msg.textContent = miss < 3 ? 'ちがう。向こうの時計を、思い出して。' : 'ちがう。あなたが渡ってきた、その時刻を。';
  });
})();
