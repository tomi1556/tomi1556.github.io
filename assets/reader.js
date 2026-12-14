// 章の挿絵はそのまま、ゲーム内画面だけを拡大できるようにする。
(() => {
  const shots = document.querySelectorAll('.chapter-reader .ich-shot img');
  if (!shots.length || typeof HTMLDialogElement === 'undefined') return;

  const viewer = document.createElement('dialog');
  viewer.className = 'read-viewer';
  viewer.setAttribute('aria-label', 'ゲーム画面の拡大表示');
  viewer.innerHTML = '<div><button type="button" class="read-scale">原寸で見る</button>' +
    '<button type="button" class="read-close" autofocus>閉じる ×</button></div>' +
    '<div class="read-photo" tabindex="0"><img alt=""></div><p></p>';
  document.body.append(viewer);
  const photo = viewer.querySelector('.read-photo');
  const image = photo.querySelector('img');
  const scale = viewer.querySelector('.read-scale');
  function setScale(full) {
    photo.classList.toggle('full', full);
    scale.textContent = full ? '全体を見る' : '原寸で見る';
    photo.scrollTo(0, 0);
  }
  scale.addEventListener('click', () => setScale(!photo.classList.contains('full')));
  image.addEventListener('click', () => scale.click());
  viewer.querySelector('.read-close').addEventListener('click', () => viewer.close());
  viewer.addEventListener('click', e => {
    if (e.target === viewer) viewer.close();
  });
  shots.forEach(shot => {
    const trigger = document.createElement('button');
    trigger.type = 'button';
    trigger.className = 'read-zoom';
    trigger.setAttribute('aria-haspopup', 'dialog');
    trigger.setAttribute('aria-label', shot.alt + 'を拡大');
    shot.before(trigger);
    trigger.append(shot);
    trigger.addEventListener('click', () => {
      image.src = shot.currentSrc || shot.src;
      image.alt = shot.alt;
      viewer.querySelector('p').textContent = shot.closest('figure').querySelector('figcaption').textContent;
      viewer.showModal();
      setScale(false);
    });
  });
})();
