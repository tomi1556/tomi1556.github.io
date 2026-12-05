// 深層の章：層の見本の地図。部屋を押すと、その種類の説明を光らせる（JS なしでも説明は全部読める）
(function () {
  var grid = document.querySelector('.dmap-grid');
  if (!grid) return;
  var btns = grid.querySelectorAll('.dmap-r');
  var narrow = window.matchMedia('(max-width: 980px)');
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  function pick(t, scroll) {
    btns.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.t === t ? 'true' : 'false'); });
    document.querySelectorAll('.dmap-leg li').forEach(function (li) { li.classList.toggle('on', li.id === 'dmap-' + t); });
    var li = document.getElementById('dmap-' + t);
    if (scroll && li && narrow.matches) li.scrollIntoView({ block: 'nearest', behavior: calm.matches ? 'auto' : 'smooth' });
  }
  btns.forEach(function (b) {
    b.addEventListener('click', function () { pick(b.dataset.t, true); });
  });
  // 矢印キーで部屋から部屋へ
  grid.addEventListener('keydown', function (e) {
    var keys = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: 5, ArrowUp: -5 };
    if (!(e.key in keys)) return;
    var cells = Array.prototype.slice.call(grid.children);
    var i = cells.indexOf(document.activeElement);
    if (i < 0) return;
    for (var j = i + keys[e.key]; j >= 0 && j < cells.length; j += keys[e.key]) {
      if (cells[j].classList.contains('dmap-r')) { e.preventDefault(); cells[j].focus(); pick(cells[j].dataset.t, false); return; }
      if (Math.abs(keys[e.key]) === 1 && Math.floor(j / 5) !== Math.floor(i / 5)) return;
    }
  });
  pick('start', false);
})();
