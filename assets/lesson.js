// 各章の入口だけで完結する図解。本文のハッシュと戻る操作はブラウザに任せる。
(() => {
  const root = document.querySelector('[data-lesson]');
  if (!root) return;
  const byId = id => document.getElementById(id);
  // 以前に共有された #buy や #lantern-part-1 などの節へのリンクも維持する。
  function oldLink() {
    const id = location.hash.slice(1);
    if (id && !byId(id)) location.replace(root.dataset.wiki + location.hash);
  }
  oldLink();
  window.addEventListener('hashchange', oldLink);
  const choices = [...root.querySelectorAll('.lesson-tabs a')];
  const panels = choices.map(link => byId(link.getAttribute('aria-controls')));
  function choose(index) {
    choices.forEach((choice, i) => {
      choice.setAttribute('aria-pressed', String(i === index));
      panels[i].hidden = i !== index;
    });
  }
  choices.forEach((link, i) => {
    link.setAttribute('role', 'button');
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      choose(i);
    });
    link.addEventListener('keydown', event => {
      if (event.key === ' ') {
        event.preventDefault();
        choose(i);
      }
    });
  });
  const start = root.dataset.lesson === 'lantern' && new URLSearchParams(location.search).get('start') === '1';
  choose(start ? 0 : panels.findIndex(panel => !panel.hidden));

  function connect(ids, update) {
    const inputs = ids.map(byId);
    const redraw = () => update(...inputs.map(el => el.value));
    inputs.forEach(el => el.addEventListener('change', redraw));
    redraw();
  }

  function lantern() {
    const slider = byId('distance'), canvas = byId('move');
    const mobile = matchMedia('(max-width:740px)');
    function draw() {
      const n = +slider.value, ok = n <= 16;
      const left = 500 - n * 15, right = 1000 - left;
      byId('one').setAttribute('x', left - 146);
      byId('two').setAttribute('x', right - 146);
      canvas.setAttribute('viewBox', mobile.matches ? '0 -20 1000 420' : '0 0 1000 340');
      byId('walk').style.display = ok ? '' : 'none';
      byId('gap').style.display = ok ? 'none' : '';
      byId('gap').setAttribute('d', `M${left} 181H${right}`);
      byId('rim').setAttribute('d', `M${left} 178H${right}v26H${left}Z`);
      let tiles = '';
      for (let i = 0; i < n; i++) tiles += `M${left+i*30+2} 161h26v35h-26Z`;
      byId('tiles').setAttribute('d', tiles);
      byId('glint').setAttribute('d', `M${left} 146H${right}`);
      const half = mobile.matches ? 165 : 107, y = mobile.matches ? 290 : 269;
      for (const id of ['brace', 'shade']) {
        byId(id).setAttribute('d', `M${left} ${y}v16H${500-half} M${right} ${y}v16H${500+half}`);
        byId(id).style.display = mobile.matches && n < 13 ? 'none' : '';
      }
      byId('measure').setAttribute('font-size', mobile.matches ? 41 : 25);
      byId('measure').setAttribute('y', mobile.matches ? 321 : 294);
      byId('measure').textContent = n + ' ブロック';
      slider.setAttribute('aria-valuetext', n + 'ブロック');
      byId('feedback').textContent = ok ? '光の道がつながります' : `つながりません。あと${n-16}ブロック近づけよう`;
      byId('feedback').style.color = ok ? '' : '#ffb6a2';
      byId('hint').hidden = !ok;
      byId('fix').hidden = ok;
      byId('hint').textContent = n === 16 ? '＋を押して、17ブロックを試そう' : `あと${16-n}ブロック離してもつながります。`;
      byId('minus').disabled = n === 8;
      byId('plus').disabled = n === 24;
      canvas.setAttribute('aria-label', n + 'ブロックの間隔。' + byId('feedback').textContent);
    }
    function set(n) {
      slider.value = n;
      draw();
    }
    function drag(e) {
      const pt = new DOMPoint(e.clientX, e.clientY).matrixTransform(canvas.getScreenCTM().inverse());
      set(Math.round(Math.abs(pt.x - 500) / 15));
    }
    slider.addEventListener('input', draw);
    byId('minus').onclick = () => set(+slider.value - 1);
    byId('plus').onclick = () => set(+slider.value + 1);
    byId('fix').onclick = () => {
      set(16);
      slider.focus({preventScroll:true});
    };
    canvas.onpointerdown = e => {
      if (!e.isPrimary || e.button !== 0) return;
      canvas.setPointerCapture(e.pointerId);
      drag(e);
    };
    canvas.onpointermove = e => { if (canvas.hasPointerCapture(e.pointerId)) drag(e); };
    mobile.addEventListener('change', draw);
    draw();
  }

  function fishing() {
    const records = JSON.parse(byId('fish-data').textContent);
    const list = byId('catch-list'), more = byId('all-fish');
    // 昼と真昼、夜と夜明けを区別する。天候・月相・季節の条件は各候補の横に残す。
    const periods = {昼:'昼', 真昼:'昼', 夜:'夜', 真夜中:'夜', 夜明け:'夜明け', 夕暮れ:'夕暮れ'};
    connect(['pond', 'hour'], (ground, time) => {
      list.replaceChildren();
      for (const [where, name, when, id, master] of records) {
        if (where !== ground) continue;
        const slot = when.split('・').map(word => periods[word]).find(Boolean);
        if (time && slot && time !== slot) continue;
        const item = document.createElement('li');
        const fish = document.createElement(id ? 'a' : 'b');
        fish.textContent = name || (master ? '？？？（ヌシ）' : '？？？');
        if (id) fish.href = 'wiki-hiuo.html#f-' + id;
        const condition = document.createElement('span');
        condition.textContent = master ? '釣り場を極めた後' : when;
        item.append(fish, condition);
        list.append(item);
      }
      const count = list.children.length;
      byId('catch-count').textContent = `この釣り場の候補　${count}種`;
      function expand(show) {
        list.classList.toggle('expanded', show);
        more.hidden = count <= 3;
        more.textContent = show ? '3種に戻す' : `残り${count-3}種を見る ＋`;
        more.setAttribute('aria-expanded', String(show));
      }
      expand(false);
      more.onclick = () => expand(!list.classList.contains('expanded'));
    });
  }

  switch (root.dataset.lesson) {
    case 'lantern': lantern(); break;
    case 'fish': fishing(); break;
    case 'hiwaza':
      connect(['skill'], key => {
        root.querySelectorAll('[data-skill]').forEach(el => el.hidden = el.dataset.skill !== key);
        root.querySelectorAll('[data-show]').forEach(el => el.hidden = el.dataset.show !== key);
      });
      break;
    case 'higui':
      connect(['roads','people'], (a,b) => {
        byId('seconds').value = `喰い終わるまで ${5 + 5*a + 3*b} 秒`;
      });
      break;
    case 'ichiba':
      for (const prefix of ['', 'sale-']) {
        connect([prefix+'size',prefix+'sets'], (size, sets) => {
          const result = prefix ? `完売後の手取り ${95*sets}銭` : `支払い ${100*sets}銭`;
          byId(prefix+'bill').value = `合計 ${size*sets}個　${result}`;
        });
      }
  }
  root.classList.add('ready');
})();
