// 章名・目的・節名で絞る。検索中だけ該当章を展開する。
(() => {
  const index = document.querySelector('.book-index');
  const input = index.querySelector('input');
  const rows = Array.from(index.querySelectorAll('details'));
  const simplify = str => str.normalize('NFKC').toLowerCase().replace(/\s/g, '');
  const entries = rows.map(row => ({
    row,
    name: simplify(row.dataset.words + row.querySelector('summary').textContent),
    links: Array.from(row.querySelectorAll('div a')).slice(1)
  }));
  function search() {
    const q = simplify(input.value);
    let found = 0;
    for (const {row, name, links} of entries) {
      const all = name.includes(q);
      for (const link of links) link.hidden = !all && !simplify(link.textContent).includes(q);
      row.hidden = !all && links.every(link => link.hidden);
      row.open = !!q && !row.hidden;
      if (!row.hidden) found++;
    }
    index.querySelector('[role=status]').hidden = found !== 0;
  }
  input.parentElement.hidden = false;
  input.addEventListener('input', search);
  if (input.value) search();
})();
