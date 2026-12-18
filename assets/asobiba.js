(() => {
  const byId = id => document.getElementById(id);
  const guide = JSON.parse(byId('aw-data').textContent);
  const normalize = s => s.normalize('NFKC').toLowerCase().trim();
  const sections = [...document.querySelectorAll('.aw-book .aw-sec:not(#ai)')];
  const units = [...document.querySelectorAll('.aw-card,.aw-deal,.aw-panel,.aw-first')];
  const html = units.map(u => u.innerHTML);
  const words = units.map(u => normalize(u.closest('section').querySelector('h2').textContent + ' ' + u.textContent));
  const chipOf = u => u.closest('section').dataset.chip || '';
  const search = byId('q');
  const clear = byId('clear');
  const toc = [...document.querySelectorAll('.aw-toc a')];
  const escapeRe = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  // 見つけた言葉に印をつける（文字のところだけ。絵や札の作りは触らない）。
  function mark(unit, query) {
    const walker = document.createTreeWalker(unit, NodeFilter.SHOW_TEXT);
    const re = new RegExp(escapeRe(query), 'gi');
    const nodes = [];
    while (walker.nextNode()) if (re.test(walker.currentNode.nodeValue)) nodes.push(walker.currentNode);
    nodes.forEach(node => {
      const span = document.createElement('span');
      span.innerHTML = node.nodeValue.replace(/[&<>]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;'})[c])
        .replace(new RegExp(escapeRe(query.replace(/[&<>]/g, '')), 'gi'), m => '<mark class="aw-hl">' + m + '</mark>');
      node.replaceWith(...span.childNodes);
    });
  }
  function apply() {
    const raw = search.value.trim();
    const query = normalize(raw);
    clear.hidden = !raw;
    let total = 0;
    units.forEach((unit, i) => {
      unit.innerHTML = html[i];
      const g = chipOf(unit);
      const hit = (!query || words[i].includes(query)) && (query || !g || unit.dataset.g === g);
      unit.hidden = !hit;
      if (hit) total++;
      if (unit.tagName === 'DETAILS') unit.open = !!query && hit;
      if (query && hit) {
        // 長い札は、見つけた行だけ残す。
        unit.querySelectorAll(':scope>ul>li,.aw-tip,ol>li').forEach(row => {
          if (unit.matches('.aw-deal') || words[i].indexOf(query) < 0) return;
          row.hidden = !normalize(row.textContent).includes(query) && !normalize(unit.querySelector('h3').textContent).includes(query);
        });
        mark(unit, raw);
      }
    });
    sections.forEach(section => {
      const any = !!section.querySelector('.aw-card:not([hidden]),.aw-deal:not([hidden]),.aw-panel:not([hidden]),.aw-first:not([hidden])');
      section.hidden = !!query && !any;
      const chips = section.querySelector('.aw-chips');
      if (chips) chips.hidden = !!query;
      const link = toc.find(a => a.hash === '#' + section.id);
      if (link) link.classList.toggle('dim', !!query && !any);
    });
    byId('hits').textContent = query ? total + '件　見つかりました' : '';
    byId('empty').hidden = !query || total > 0;
  }
  byId('lookup').hidden = false;
  search.addEventListener('input', apply);
  clear.onclick = () => { search.value = ''; apply(); search.focus(); };
  document.querySelectorAll('.aw-chips').forEach(chips => {
    chips.hidden = false;
    chips.addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button) return;
      chips.querySelectorAll('button').forEach(b => b.classList.toggle('on', b === button));
      chips.closest('section').dataset.chip = button.dataset.g;
      apply();
    });
  });
  // 目次や入口から飛ぶときは、しぼりこみを外して全部見せる。
  document.querySelectorAll('.aw-toc a,.aw-door').forEach(link => link.addEventListener('click', () => {
    if (search.value) { search.value = ''; apply(); }
  }));
  // いま読んでいる章を目次で光らせる（スマホは目次の帯をその章まで動かす）。
  const seen = new Map();
  const io = new IntersectionObserver(entries => {
    entries.forEach(e => seen.set(e.target.id, e.isIntersecting));
    const current = [...document.querySelectorAll('.aw-sec')].find(s => seen.get(s.id));
    if (!current) return;
    toc.forEach(a => {
      const on = a.hash === '#' + current.id;
      if (on && !a.classList.contains('on') && a.parentElement.scrollWidth > a.parentElement.clientWidth)
        a.parentElement.scrollTo({left: a.offsetLeft - 14, behavior: 'smooth'});
      a.classList.toggle('on', on);
    });
  }, {rootMargin: '-30% 0px -60% 0px'});
  document.querySelectorAll('.aw-sec').forEach(s => io.observe(s));
  const top = document.querySelector('.aw-top');
  addEventListener('scroll', () => top.classList.toggle('show', scrollY > 900), {passive: true});

  const maker = byId('maker');
  const prompt = byId('prompt');
  const feedback = byId('feedback');
  const manual = byId('manual');
  function prepare() {
    const settings = [...maker.querySelectorAll('select')].map(s => s.name + '　' + s.value);
    const features = [...maker.querySelectorAll(':checked')].filter(el => el.type === 'checkbox').map(el => el.value);
    prompt.value = [
      '灯原の遊び場2.0で作品を一緒に作りたいです。資料末尾の「AIへのお願い」に沿って、まず短い案を二つ出し、私が選んでから詳しい設計図を作ってください。',
      ...settings, '入れたい要素　' + (features.join('、') || 'おまかせ'),
      byId('idea').value.trim(),
      '希望が仕様と合わない場合は理由と代案を教えてください。'
    ].filter(Boolean).join('\n');
    feedback.textContent = '';
    manual.hidden = true;
  }
  maker.hidden = false;
  maker.addEventListener('input', prepare);
  prepare();
  function download(name, parts) {
    const blob = new Blob(parts, {type:'text/markdown;charset=utf-8'});
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  }
  byId('save').onclick = () => download('asobiba-plan.md', ['# 私の希望\n\n', prompt.value, '\n\n', guide]);
  document.querySelector('.aw a[download]').onclick = event => {
    event.preventDefault();
    download('asobiba-ai-guide.md', [guide]);
  };
  document.querySelectorAll('.aw [data-aw-copy]').forEach(button => {
    button.hidden = false;
    const label = button.innerHTML;
    let timer;
    // 押したことがボタンの上で分かるように（スマホでは下の知らせが画面の外になる）。
    const show = (ok, message) => {
      clearTimeout(timer);
      button.classList.toggle('done', ok);
      button.textContent = ok ? '✓ コピーしました' : '下の文章を選んでコピー';
      feedback.textContent = message;
      if (window.tomoToast) window.tomoToast(ok ? 'コピーしました' : '自動でコピーできませんでした', message);
      timer = setTimeout(() => { button.classList.remove('done'); button.innerHTML = label; }, 2400);
    };
    const fallback = text => {
      const area = document.createElement('textarea');
      area.value = text;
      area.setAttribute('readonly', '');
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      let ok = false;
      try { ok = document.execCommand('copy'); } catch (e) {}
      area.remove();
      return ok;
    };
    button.onclick = async () => {
      const spec = button.dataset.awCopy === 'guide';
      const text = spec ? guide : prompt.value;
      const what = (spec ? '仕様をすべて' : 'お願い文を') + 'コピーしました。';
      manual.hidden = true;
      let ok = false;
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) { await navigator.clipboard.writeText(text); ok = true; }
      } catch (e) {}
      if (!ok) ok = fallback(text);
      if (ok) { show(true, what); return; }
      manual.hidden = false;
      manual.value = text;
      manual.scrollIntoView({block: 'center'});
      manual.focus();
      manual.select();
      show(false, '下の文章を全選択してコピーしてください。');
    };
  });
})();
