// Wiki は1項目ずつ。本文と従来のアンカーはすべて静的 HTML に残す。
(() => {
  const book = document.querySelector('.chapter-reader');
  if (!book) return;
  const links = [...book.querySelectorAll('.topics-links a')];
  const pages = links.map(link => document.getElementById(link.hash.slice(1)));
  if (!pages.length || pages.some(page => !page)) return;
  const mode = book.querySelector('.read-mode');
  const select = book.querySelector('select[aria-label="項目を選ぶ"]');
  const steps = book.querySelector('.read-step');
  let current = 0;
  let full = false;

  function mark(index) {
    current = index;
    links.forEach((a, i) => {
      if (i === index) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
    select.selectedIndex = index;
    Array.from(steps.children).forEach((a, n) => {
      const next = index + (n ? 1 : -1);
      a.hidden = !links[next];
      if (links[next]) {
        a.href = links[next].hash;
        const label = select.options[next].text.split('　').pop();
        a.textContent = n ? label + '　›' : '‹　' + label;
      }
    });
  }

  function render(index) {
    book.classList.toggle('one-topic', !full);
    pages.forEach((page, i) => page.hidden = !full && i !== index);
    mode.setAttribute('aria-pressed', String(full));
    mode.textContent = full ? '1項目ずつ読む' : '全文を表示';
    steps.hidden = full;
    mark(index);
  }

  function showHash(initial) {
    const target = document.getElementById(location.hash.slice(1));
    const section = target && target.closest('section.stratum');
    const index = pages.indexOf(section);
    render(Math.max(0, index));
    if (index < 0) return;
    if (target !== section || full) {
      if (target.closest('details')) target.closest('details').open = true;
      target.scrollIntoView({behavior:'instant', block:'start'});
    } else {
      window.scrollTo({top:0, behavior:'instant'});
    }
    if (!initial && steps.contains(document.activeElement)) {
      const heading = pages[current].querySelector('h2');
      heading.tabIndex = -1;
      heading.focus({preventScroll:true});
    }
  }

  function move(hash) {
    if (location.hash === hash) showHash(false);
    else location.hash = hash;
  }
  select.addEventListener('change', () => move('#' + select.value));
  mode.addEventListener('click', () => {
    full = !full;
    render(current);
    if (full) pages[current].scrollIntoView({behavior:'instant'});
    else window.scrollTo({top:0,behavior:'instant'});
  });
  book.addEventListener('click', event => {
    const a = event.target.closest('a');
    if (!a || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    if (a.hash && a.hash === location.hash && a.pathname === location.pathname) {
      event.preventDefault();
      showHash(false);
    }
  });
  let queued = false;
  window.addEventListener('scroll', () => {
    if (!full || queued) return;
    queued = true;
    requestAnimationFrame(() => {
      queued = false;
      if (!full) return;
      const line = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) + 35;
      let at = 0;
      pages.forEach((page,i) => { if (page.getBoundingClientRect().top <= line) at = i; });
      if (innerHeight + scrollY >= document.documentElement.scrollHeight - 2) {
        const wanted = pages.findIndex(page => page.id === location.hash.slice(1));
        at = wanted >= 0 && pages[wanted].getBoundingClientRect().top > 0 ? wanted : pages.length - 1;
      }
      if (at !== current) mark(at);
    });
  }, {passive:true});
  window.addEventListener('hashchange', () => showHash(false));
  mode.hidden = select.hidden = false;
  book.classList.add('book-ready');
  showHash(true);
})();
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
