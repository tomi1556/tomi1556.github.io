(() => {
  const byId = id => document.getElementById(id);
  const guide = JSON.parse(byId('aw-data').textContent);
  const cards = [...document.querySelectorAll('.aw details')];
  const search = byId('lookup').querySelector('input');
  const expand = byId('expand');
  const normalize = s => s.normalize('NFKC').toLowerCase().trim();
  const contents = cards.map(card => normalize(card.closest('section').querySelector('h2').textContent + ' ' + card.textContent));
  function updateLabel() {
    expand.textContent = cards.some(card => !card.hidden && !card.open) ? '全文を表示' : 'すべて閉じる';
  }
  function filter() {
    const query = normalize(search.value);
    cards.forEach((card, i) => {
      card.hidden = !!query && !contents[i].includes(query);
      card.open = query ? !card.hidden : i === 0;
    });
    const visible = cards.filter(card => !card.hidden).length;
    byId('hits').textContent = query ? visible + '件の項目が見つかりました' : '';
    expand.disabled = !visible;
    updateLabel();
  }
  byId('lookup').hidden = false;
  search.addEventListener('input', filter);
  cards.forEach(card => card.addEventListener('toggle', updateLabel));
  expand.onclick = () => {
    const open = cards.some(card => !card.hidden && !card.open);
    cards.forEach(card => { if (!card.hidden) card.open = open; });
    updateLabel();
  };
  document.querySelectorAll('.aw nav a').forEach(link => link.onclick = () => {
    if (search.value) { search.value = ''; filter(); }
    const first = byId(link.hash.slice(1)).querySelector('details');
    if (first) first.open = true;
  });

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
