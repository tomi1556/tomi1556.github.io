// 章名・ゲーム内での呼び方・見出しのどれからでも、目的の項目を直接開ける。
(() => {
  const index = document.querySelector('.book-index');
  const input = index.querySelector('input');
  const groups = index.querySelector('.book-groups');
  const buttons = [...groups.querySelectorAll('button')];
  const simplify = text => text.normalize('NFKC').toLowerCase().replace(/\s/g, '');
  const entries = [...index.querySelectorAll('article')].map(row => ({
    row,
    name: simplify(row.dataset.words + row.querySelector('h2').textContent),
    links: [...row.querySelectorAll('div a')].map(a => [a, simplify(a.textContent + a.dataset.words)])
  }));
  let group = '';
  function search() {
    const terms = input.value.trim().split(/\s+/).map(simplify);
    let count = 0;
    for (const {row, name, links} of entries) {
      for (const [link, words] of links) {
        link.hidden = !terms.every(term => name.includes(term) || words.includes(term));
      }
      row.hidden = (group !== '' && group !== row.dataset.group) || links.every(([link]) => link.hidden);
      if (!row.hidden) count++;
    }
    index.querySelector('[role=status]').hidden = count > 0;
  }
  input.parentElement.hidden = groups.hidden = false;
  buttons.forEach(button => button.onclick = () => {
    group = button.dataset.group;
    buttons.forEach(b => b.setAttribute('aria-pressed', String(b === button)));
    search();
  });
  input.addEventListener('input', search);
  search();
})();
