// 技の組み立て（wiki-build.html）を Astryx の部品で描く。
// 技の木そのものは灯原のドット絵の札（.tg / .tn）のまま、まわりの操作を Astryx にする。
import {useEffect, useMemo, useReducer, useState} from 'react';
import {createRoot} from 'react-dom/client';
import {createPortal} from 'react-dom';
import {Theme} from '@astryxdesign/core/theme';
import {LayerProvider} from '@astryxdesign/core/Layer';
import {TabList, Tab} from '@astryxdesign/core/TabList';
import {Slider} from '@astryxdesign/core/Slider';
import {Switch} from '@astryxdesign/core/Switch';
import {ProgressBar} from '@astryxdesign/core/ProgressBar';
import {Button} from '@astryxdesign/core/Button';
import {AlertDialog} from '@astryxdesign/core/AlertDialog';
import {useToast} from '@astryxdesign/core/Toast';
import {Badge} from '@astryxdesign/core/Badge';
import {Card} from '@astryxdesign/core/Card';
import {Stack} from '@astryxdesign/core/Stack';
import {Text} from '@astryxdesign/core/Text';
import {Heading} from '@astryxdesign/core/Heading';
import {tomoshibaraTheme} from '../theme/tomoshibara.js';
import {TIER, ROMAN, initial, reducer, used, why, encode, decode} from './skillcalc.js';

const KIND_BADGE = ['gray', 'cyan', 'pink']; // 常時・切替・発動
const KC = ['k0', 'k1', 'k2'];
const BRANCH = '一二三四';

function Tile({p, n, j, rank, reason, isSelected, onSelect, onAdd, onSub}) {
  const max = n.req.length;
  const state = rank >= max ? 'max' : rank > 0 ? 'has' : !reason ? 'can' : 'no';
  return (
    <button
      type="button"
      className={'tn bdn ' + state + (isSelected ? ' sel' : '') + ' ' + KC[n.kind]}
      style={{'--c': p.c}}
      aria-pressed={rank > 0}
      onClick={() => onSelect(j)}
      onDoubleClick={() => onAdd(j)}
      onContextMenu={(e) => { e.preventDefault(); onSub(j); }}>
      <span className="tn-k">〔{n.kindName}〕</span>
      <b>{n.name}</b>
      <small className="dot">{rank < max ? '次 Lv' + n.req[rank] + '・' + n.cost[rank] + '点' : '極み'}</small>
      <span className="tn-r">
        {n.req.map((_, k) => <i key={k} className={k < rank ? 'on' : ''} />)}
      </span>
    </button>
  );
}

function Tree({D, st, dispatch}) {
  const i = st.cur, p = D.paths[i];
  const tile = (j) => {
    const n = {...p.nodes[j], kindName: D.kind[p.nodes[j].kind]};
    return (
      <Tile key={n.id} p={p} n={n} j={j} rank={st.rk[i][j]} reason={why(D, st, i, j)} isSelected={st.sel === j}
        onSelect={(k) => dispatch({type: 'select', j: k})}
        onAdd={(k) => dispatch({type: 'add', j: k})}
        onSub={(k) => dispatch({type: 'sub', j: k})} />
    );
  };
  const cells = [<div key="h" className="tg-h" />];
  p.branches.forEach((b, k) => cells.push(
    <div key={'b' + k} className="tg-b"><span className="dot">枝{BRANCH.charAt(k)}</span><b>{b}</b></div>));
  for (let t = 1; t <= 3; t++) {
    cells.push(<div key={'t' + t} className="tg-t dot">{TIER[t]}</div>);
    for (let b = 0; b < 4; b++) {
      const j = p.nodes.findIndex((n) => n.b === b && n.t === t);
      cells.push(<div key={t + '-' + b} className="tg-c">{j >= 0 ? tile(j) : null}</div>);
    }
  }
  const cj = p.nodes.findIndex((n) => n.t === 4);
  cells.push(<div key="tc" className="tg-t dot cap">奥義</div>);
  cells.push(
    <div key="cap" className="tg-cap">
      {tile(cj)}
      <p className="mu">三の段を {D.capNeeds} つ ＋ 試練「{p.trial}」</p>
    </div>);
  return <div className="tg bd-tree">{cells}</div>;
}

function Info({D, st, dispatch}) {
  const i = st.cur, j = st.sel, p = D.paths[i];
  if (j === null) {
    return (
      <Card padding={4}>
        <Text color="secondary">技を押すと、ここに説明と「覚える／外す」が出ます。（PC ではダブルクリックで覚え、右クリックで外せます）</Text>
      </Card>
    );
  }
  const n = p.nodes[j], r = st.rk[i][j], w = why(D, st, i, j);
  const parent = n.parent ? p.nodes.find((x) => x.id === n.parent).name : null;
  return (
    <Card padding={4}>
      <Stack gap={3}>
        <Stack direction="horizontal" gap={1} wrap="wrap">
          <Badge variant={KIND_BADGE[n.kind]} label={D.kind[n.kind]} />
          <Badge variant="neutral" label={TIER[n.t]} />
          {parent ? <Badge variant="neutral" label={'前の技「' + parent + '」'} /> : null}
        </Stack>
        <Heading level={3}>{n.name}</Heading>
        <ul className="bd-ranks">
          {n.eff.map((e, k) => (
            <li key={k} className={k < r ? 'on' : k === r ? 'next' : ''}>
              <span className="dot">{n.eff.length > 1 ? ROMAN[k + 1] : '—'}</span>
              <b>{e}</b>
              <small className="dot">Lv{n.req[k]}・{n.cost[k]}点</small>
            </li>
          ))}
        </ul>
        <Stack direction="horizontal" gap={2} wrap="wrap">
          <Button variant="primary" label="＋ 覚える" isDisabled={!!w} onClick={() => dispatch({type: 'add', j})} />
          <Button variant="secondary" label="－ 外す" isDisabled={r === 0} onClick={() => dispatch({type: 'sub', j})} />
        </Stack>
        <Text weight="bold" color={w && w !== '極めました' ? 'secondary' : 'accent'}>
          {w ? (w === '極めました' ? '✔ すべての段を覚えました' : '× ' + w) : '▶ 次の段を覚えられます'}
        </Text>
        <a className="bd-link" href={'wiki-' + p.id + '.html#' + n.id}>この技の説明（Wiki）</a>
      </Stack>
    </Card>
  );
}

function Summary({D, st}) {
  const rows = D.paths.map((p, i) => ({p, i, list: p.nodes.map((n, j) => [n, st.rk[i][j]]).filter((x) => x[1] > 0)}))
    .filter((x) => x.list.length);
  if (!rows.length) return <Text color="secondary">まだ何も選んでいません。上の技の木から選んでください。</Text>;
  return (
    <>
      {rows.map(({p, i, list}) => (
        <div key={p.id} className="bd-sp" style={{'--c': p.c}}>
          <p className="bd-sh"><span className="ws-k">{p.k}</span><b>{p.name}</b>
            <small className="dot">Lv{st.lv[i]}・技の種 {used(D, st, i)}/{st.lv[i]}</small></p>
          <ul>
            {list.map(([n, r]) => (
              <li key={n.id}><b>{n.name}{n.eff.length > 1 ? ' ' + ROMAN[r] : ''}</b><span>{n.eff[r - 1]}</span></li>
            ))}
          </ul>
        </div>
      ))}
    </>
  );
}

function Builder({D, summaryEl}) {
  const reduce = useMemo(() => reducer(D), [D]);
  const [st, dispatch] = useReducer(reduce, D, (d) => decode(d, location.hash) || initial(d));
  const [isConfirmOpen, setConfirmOpen] = useState(false);
  const showToast = useToast();
  const i = st.cur, p = D.paths[i], u = used(D, st, i), lv = st.lv[i];

  useEffect(() => { history.replaceState(null, '', encode(D, st)); }, [D, st]);

  const share = () => {
    const url = location.href.split('#')[0] + encode(D, st);
    const ok = () => showToast({body: 'リンクをコピーしました。Discord に貼ると、同じ組み立てが開きます。', uniqueID: 'bd'});
    const ng = () => showToast({body: url, uniqueID: 'bd', isAutoHide: false});
    if (navigator.clipboard) navigator.clipboard.writeText(url).then(ok, ng); else ng();
  };

  return (
    <div style={{'--c': p.c}}>
    <Stack gap={4}>
      <div className="bd-tabs-ax">
        <TabList value={p.id} onChange={(v) => dispatch({type: 'path', i: D.paths.findIndex((x) => x.id === v)})} overflow="scroll" hasDivider>
          {D.paths.map((q, k) => {
            const uk = used(D, st, k);
            const mark = <span className="ws-k bd-tk" style={{'--c': q.c}} aria-hidden="true">{q.k}</span>;
            return <Tab key={q.id} value={q.id} label={q.name} icon={mark}
              endContent={<Badge variant={uk ? 'warning' : 'neutral'} label={'Lv' + st.lv[k] + (uk ? '・' + uk + '点' : '')} />} />;
          })}
        </TabList>
      </div>

      <Card padding={4}>
        <div className="bd-ctl">
          <Slider label={p.name + ' の Lv'} value={lv} min={1} max={50} valueDisplay="text"
            marks={[{value: 1, label: '1'}, {value: 25, label: '25'}, {value: 50, label: '50'}]}
            onChange={(v) => dispatch({type: 'lv', lv: v})} width="100%" />
          <ProgressBar label="使った技の種" value={u} max={Math.max(1, lv)} hasValueLabel
            formatValueLabel={(v, m) => v + ' / ' + m + '（残り ' + (m - v) + '）'}
            variant={u >= lv ? 'warning' : 'accent'} />
          <Switch label="奥義の試練を終えた" value={st.trial} onChange={(on) => dispatch({type: 'trial', on})}
            description={'奥義には、三の段を ' + D.capNeeds + ' つと試練が要ります'} />
        </div>
      </Card>

      <div className="bd-grid">
        <Tree D={D} st={st} dispatch={dispatch} />
        <aside className="bd-info-ax" aria-live="polite"><Info D={D} st={st} dispatch={dispatch} /></aside>
      </div>

      <Stack direction="horizontal" gap={2} wrap="wrap">
        <Button variant="primary" label="組み立てのリンクをコピー" onClick={share} />
        <Button variant="secondary" label="この道をはじめから" onClick={() => {
          dispatch({type: 'resetPath'});
          showToast({body: p.name + 'をはじめからにしました。', uniqueID: 'bd'});
        }} />
        <Button variant="ghost" label="すべての道をはじめから" onClick={() => setConfirmOpen(true)} />
      </Stack>

      <AlertDialog isOpen={isConfirmOpen} onOpenChange={setConfirmOpen}
        title="すべての道をはじめからにしますか？"
        description="10の道の Lv と、選んだ技がすべて消えます。いまの組み立てを残したいときは、先にリンクをコピーしてください。"
        actionLabel="はじめからにする" cancelLabel="やめる"
        onAction={() => { dispatch({type: 'resetAll'}); setConfirmOpen(false); showToast({body: 'すべての道をはじめからにしました。', uniqueID: 'bd'}); }} />

      {summaryEl ? <SummaryPortal el={summaryEl} D={D} st={st} /> : null}
    </Stack>
    </div>
  );
}

// 「選んだ技」は見出しのあと（静的な HTML の中）に描く
function SummaryPortal({el, D, st}) { return createPortal(<Summary D={D} st={st} />, el); }

function mount() {
  const host = document.querySelector('[data-builder-ax]');
  const src = document.getElementById('bd-data');
  if (!host || !src) return;
  const D = JSON.parse(src.textContent);
  const summaryEl = document.querySelector('[data-summary]');
  host.querySelector('[data-ax-fallback]')?.remove();
  // スマホでは下にサイトのタブ（高さ 62px）があるので、お知らせ（Toast）をその上に出す
  const isPhone = window.matchMedia('(max-width:760px)').matches;
  const inset = isPhone ? {blockEnd: 'calc(62px + env(safe-area-inset-bottom))'} : undefined;
  createRoot(host).render(
    <Theme theme={tomoshibaraTheme} mode="dark">
      <LayerProvider inset={inset}>
        <Builder D={D} summaryEl={summaryEl} />
      </LayerProvider>
    </Theme>,
  );
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount); else mount();
