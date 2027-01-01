/* 灯原の歴史：見えた所まで、道と灯りを灯す。動きを控える設定なら、はじめから全部灯す。 */
(function () {
  var r = document.querySelector('.rk');
  if (!r || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var L = [].slice.call(r.querySelectorAll('.rk-l')), I = [].slice.call(r.querySelectorAll('.rk-i')), q = 0;
  function draw() {
    q = 0;
    var y = innerHeight * .72, end = scrollY + innerHeight >= document.documentElement.scrollHeight - 4;
    L.forEach(function (l) {
      var b = l.getBoundingClientRect();
      l.style.setProperty('--lit', end ? 1 : Math.max(0, Math.min(1, (y - b.top) / b.height)).toFixed(4));
    });
    I.forEach(function (i) { if (end || i.getBoundingClientRect().top + 44 < y) i.classList.add('on'); });
  }
  function ask() { if (!q) q = requestAnimationFrame(draw); }
  r.classList.add('go'); draw();
  addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask);
})();
