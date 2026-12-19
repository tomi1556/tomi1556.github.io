"""Render the player guide and consultation tool from the downloadable Markdown."""
from html import escape
import json
from pathlib import Path
import re

GUIDE = Path(__file__).with_name('asobiba-ai-guide.md').read_text(encoding='utf-8')
CHAPTERS = dict(start='最初の一作', trigger='きっかけ', conditions='条件と分岐',
                effects='仕掛け一覧', rules='組み合わせ', play='仲間と運営',
                recipes='レシピ10選', plans='設計図6選', partner='AIへのお願い')
OPTIONS = {
    'ジャンル': 'おまかせ 謎解き ホラー 冒険 恋愛 物語 競走 宝探し',
    '人数': 'ひとり 友達と どちらでも',
    '目安時間': '5分 15分 30分以上',
    '作り込み': 'かんたん ふつう 本格的',
}
FEATURES = '複数の結末 二周目 ランダム 戦闘 店との連携 レッドストーン'.split()
# ゲームの「きっかけ」「何が起きる」の組（Kinds.java の TRIGGER_GROUPS / EFFECT_GROUPS と同じ並び。check で照らす）。
GROUPS = {
    'trigger': [
        ('歩く・場所', '#6FD39A', '通る 範囲に入る 乗って通る 信号が入る 近くにいる間'),
        ('手でする', '#FFB347', '調べる 品を渡す ブロックを置く ブロックを壊す 食べる・飲む 作る・焼く 人にさわる'),
        ('戦う・ねらう', '#FF8A7A', '敵を倒す 出した敵を全部倒す 矢を当てる'),
        ('話す・釣る・買う', '#5AAAFF', '村人と話す 釣る 店で買う'),
    ],
    'effects': [
        ('演出', '#F29BB8', '音を鳴らす 光を灯す 花火を咲かせる 時刻と天気 体の効果 名札を消す・出す'),
        ('言葉', '#C9B8FF', 'せりふ 大きな文字'),
        ('道と扉', '#6FD39A', '扉を開く 地点へ飛ばす はね上げる 復帰地点 切り替える 信号を出す ブロックを変える 秒待つ 残り秒を設定'),
        ('敵とわな', '#FF8A7A', '敵を出す 番人を呼ぶ 体力を減らす'),
        ('品', '#FFB347', '本物の品を渡す 道具を貸す 道具を渡す 鍵を渡す'),
        ('数と記憶', '#5AAAFF', '組の得点 本人の得点 みんなの得点 数を足す 数を引く 数を決める くじを引く 記憶を足す もし…なら'),
    ],
}
ICON = {'通る': 'path', '範囲に入る': 'map', '乗って通る': 'flag', '信号が入る': 'bolt', '近くにいる間': 'clock', '調べる': 'eye', '品を渡す': 'gift', 'ブロックを置く': 'hammer', 'ブロックを壊す': 'pick', '食べる・飲む': 'heart', '作る・焼く': 'fire', '人にさわる': 'people', '敵を倒す': 'sword', '出した敵を全部倒す': 'shield', '矢を当てる': 'pin', '村人と話す': 'chat', '釣る': 'fish', '店で買う': 'coin', '音を鳴らす': 'bell', '光を灯す': 'lantern', '花火を咲かせる': 'star', '時刻と天気': 'sun', '体の効果': 'heart', 'せりふ': 'chat', '大きな文字': 'book', '扉を開く': 'house', '地点へ飛ばす': 'map', 'はね上げる': 'bolt', '復帰地点': 'pin', '切り替える': 'link', '信号を出す': 'bolt', 'ブロックを変える': 'hammer', '秒待つ': 'clock', '残り秒を設定': 'clock', '敵を出す': 'sword', '番人を呼ぶ': 'shield', '体力を減らす': 'warn', '本物の品を渡す': 'chest', '道具を貸す': 'gift', '道具を渡す': 'gift', '鍵を渡す': 'lock', '組の得点': 'trophy', '本人の得点': 'star', 'みんなの得点': 'people', '数を足す': 'one', '数を引く': 'one', '数を決める': 'pad', 'くじを引く': 'q', '記憶を足す': 'book', 'もし…なら': 'link', '名札を消す・出す': 'eye'}
# 目的から探す入口：(行き先, 絵, 見出し, 説明)
DOORS = [('start', 'star', 'まず5分で作る', '見本「星のくじ」で一作目'),
         ('effects', 'chest', '仕掛けを探す', '何が起きる？ 33種を絵で'),
         ('trigger', 'eye', 'きっかけを選ぶ', 'いつ動く？ 18種'),
         ('recipes', 'book', 'まねして作る', '組み合わせのレシピ10'),
         ('plans', 'map', '作品の設計図', '物語・ホラー・戦い 6作'),
         ('ai', 'chat', 'AIと考える', '希望を選んで相談')]
LEVEL = {'初級': 'lv1', '中級': 'lv2', '上級': 'lv3'}


def chapters():
    for key, section in zip(CHAPTERS, GUIDE.split('\n## ')[1:], strict=True):
        title, *articles = section.strip().split('\n### ')
        yield key, title.strip(), articles


def check(plugin=None):
    sections = {key: articles for key, _, articles in chapters()}
    for key, total in [('recipes', 10), ('plans', 6)]:
        if len(sections[key]) != total:
            raise ValueError(key)
    for key, enum, count in [('trigger', 'Trigger', 18), ('effects', 'Effect', 33)]:
        labels = re.findall(r'^- ([^｜\n]+)｜', '\n'.join(sections[key]), re.M)
        if len(set(labels)) != count or len(labels) != count:
            raise ValueError(key)
        if plugin:
            source = (plugin / 'Play.java').read_text(encoding='utf-8')
            block = source.split('enum ' + enum + ' {')[1].split(';')[0]
            if labels != re.findall(r'\("([^"]+)"\)', block):
                raise ValueError(enum)
            kinds = (plugin / 'Kinds.java').read_text(encoding='utf-8')
            names = dict(re.findall(r'([A-Z_]+)\("([^"]+)"\)', block))
            groups = re.findall(r'\{"([^"]+)", "[A-Z_]+", "([A-Z_,]+)"\}', kinds.split(enum.upper() + '_GROUPS')[1].split('};')[0])
            mine = [(n, m.split()) for n, _, m in GROUPS[key]]
            if mine != [(n, [names[x] for x in m.split(',')]) for n, m in groups]:
                raise ValueError(enum + ' groups')
            for limit in ('steps.size() > 12', 'requirements.size() > 6', 'memories.size() > 32'):
                if limit not in source:
                    raise ValueError(limit)


def _items(lines):
    out = []
    for line in lines:
        if not line.strip():
            continue
        if not line.startswith('- '):
            raise ValueError(line)
        label, sep, desc = line[2:].partition('｜')
        out.append((label, desc) if sep else (None, label))
    return out


def _list(items):
    return '<ul>' + ''.join(f'<li><b>{escape(k)}</b> {escape(v)}</li>' if k else f'<li>{escape(v)}</li>'
                            for k, v in items) + '</ul>'


def _catalog(key, articles, ic):
    desc = {}
    for article in articles:
        for label, text in _items(article.split('\n')[1:]):
            desc[label] = text
    chips = [f'<button type="button" class="on" data-g="">すべて<i>{len(desc)}</i></button>']
    cards = []
    for name, color, members in GROUPS[key]:
        chips.append(f'<button type="button" data-g="{escape(name)}" style="--g:{color}">{escape(name)}<i>{len(members.split())}</i></button>')
        for label in members.split():
            cards.append(f'<article class="aw-card" data-g="{escape(name)}" style="--g:{color}">'
                         f'<span class="aw-ic">{ic(ICON[label], color)}</span><div><h3>{escape(label)}</h3>'
                         f'<em>{escape(name)}</em><p>{escape(desc[label])}</p></div></article>')
    return (f'<div class="aw-chips" role="group" aria-label="組でしぼる" hidden>{"".join(chips)}</div>'
            f'<div class="aw-cat">{"".join(cards)}</div>')


def _deck(articles, ic):
    chips = ['<button type="button" class="on" data-g="">すべて</button>'] + [
        f'<button type="button" data-g="{lv}">{lv}</button>' for lv in LEVEL]
    cards = []
    for article in articles:
        name, *lines = article.strip().split('\n')
        title, _, tag = name.partition('｜')
        num, _, title = title.partition('　')
        if not title:
            num, title = '', num
        level, _, genre = tag.partition('・')
        body = _items(lines)
        first = body[0][1]
        cards.append(f'<details class="aw-deal {LEVEL.get(level, "")}" data-g="{escape(level)}"><summary>'
                     f'<span class="aw-num">{escape(num) or ic("map", "var(--amber)")}</span>'
                     f'<span class="aw-dt"><b>{escape(title)}</b><span class="aw-tags"><em>{escape(level)}</em>'
                     + (f'<em class="g">{escape(genre)}</em>' if genre else '') +
                     f'</span><span class="aw-tease">{escape(first[:46])}…</span></span></summary>{_list(body)}</details>')
    return (f'<div class="aw-chips" role="group" aria-label="むずかしさでしぼる" hidden>{"".join(chips)}</div>'
            f'<div class="aw-decks">{"".join(cards)}</div>')


def _panels(key, articles):
    out = []
    for j, article in enumerate(articles):
        name, *lines = article.strip().split('\n')
        items = _items(lines)
        if key == 'start' and j == 0:
            steps = ''.join(f'<li><span>{n}</span><p>{escape(v)}</p></li>' for n, (_, v) in enumerate(items, 1))
            out.append(f'<article class="aw-first"><h3>{escape(name)}</h3><ol>{steps}</ol></article>')
        elif all(k for k, _ in items) and len(items) > 3:
            tips = ''.join(f'<div class="aw-tip"><b>{escape(k)}</b><p>{escape(v)}</p></div>' for k, v in items)
            out.append(f'<article class="aw-panel aw-wide"><h3>{escape(name)}</h3><div class="aw-tips">{tips}</div></article>')
        else:
            out.append(f'<article class="aw-panel"><h3>{escape(name)}</h3>{_list(items)}</article>')
    return f'<div class="aw-panels">{"".join(out)}</div>'


def doors_strip():
    """遊び方のページの下に置く「作る人の入口」（Wiki の目的別の札と同じ）。"""
    from viz import ic
    doors = ''.join(f'<a class="aw-door" href="asobiba-wiki.html#{k}">{ic(icon, "var(--amber)")}<b>{t}</b><span>{d}</span></a>'
                    for k, icon, t, d in DOORS)
    return (f'<section class="aw aw-strip" aria-labelledby="aw-strip-h"><h2 id="aw-strip-h">作る人は、攻略Wikiへ</h2>'
            f'<p class="aw-lead">きっかけ18 × 仕掛け33を絵で探せる。レシピと設計図もそのまま使える。</p>'
            f'<nav class="aw-doors" aria-label="攻略Wikiを目的から開く">{doors}</nav></section>')


def render(art):
    from viz import ic
    check()
    body = []
    for i, (key, title, articles) in enumerate(chapters(), 1):
        if key in GROUPS:
            inner = _catalog(key, articles, ic)
        elif key in ('recipes', 'plans'):
            inner = _deck(articles, ic)
        else:
            inner = _panels(key, articles)
        head, _, sub = title.partition('｜')
        body.append(f'<section id="{key}" class="aw-sec"><h2><small>{i:02}</small>{escape(head)}'
                    + (f'<span>{escape(sub)}</span>' if sub else '') + f'</h2>{inner}</section>')
    nav = ''.join(f'<a href="#{k}"><small>{i:02}</small>{v}</a>' for i, (k, v) in enumerate(CHAPTERS.items(), 1))
    doors = ''.join(f'<a class="aw-door" href="#{k}">{ic(icon, "var(--amber)")}<b>{t}</b><span>{d}</span></a>'
                    for k, icon, t, d in DOORS)
    choices = ''.join(f'<label>{k}<select name="{k}">' +
                      ''.join(f'<option>{v}</option>' for v in opts.split()) +
                      '</select></label>' for k, opts in OPTIONS.items())
    features = ''.join(f'<label><input type="checkbox" value="{f}"> {f}</label>' for f in FEATURES)
    data = json.dumps(GUIDE, ensure_ascii=False).replace('<', r'\u003c')
    return f'''<div id="content" class="aw">
      <a class="aw-back" href="guide-asobiba.html">‹ 遊び場の遊び方</a>
      <header class="aw-hero"><div><strong class="aw-badge">遊び場 2.9　・　準備中</strong>
      <h1>遊び場の<br>完全攻略Wiki</h1>
      <p class="aw-lead">きっかけ18 × 仕掛け33。組み合わせ次第で、宝探しも物語もボス戦も作れる。</p>
      <form class="aw-find" id="lookup" role="search" hidden onsubmit="return false"><label class="aw-sr" for="q">Wiki内で検索</label>
      <input id="q" type="search" placeholder="鍵・扉・敵・花火…で探す" autocomplete="off"><button type="button" id="clear" hidden>消す</button></form>
      <div id="hits" role="status"></div></div>
      {art('moyooshi', 'aw-art')}</header>
      <div id="aw-studio" hidden></div><script defer src="assets/asobiba-studio.js?v=212"></script><nav class="aw-doors" aria-label="目的から探す">{doors}</nav>
      <div class="aw-grid"><nav class="aw-toc" aria-label="攻略Wikiの目次">{nav}<a href="#ai"><small>✦</small>AI相談メーカー</a></nav>
      <div class="aw-book">
      <p class="aw-note">レシピと設計図は、見本と書いたもの以外は白紙から作る例です。指定がなければ「自由な物語」で、無料・時間と命は無制限。各地点は「調べる」で試そう。</p>
      {''.join(body)}
      <p class="aw-empty" id="empty" hidden>見つかりませんでした。ことばを短くしてみよう（例　「鍵」「扉」）。</p>
      <section id="ai" class="aw-sec"><h2><small>✦</small>AI相談メーカー</h2>
      <p>希望を選び、資料付きの相談ファイルをChatGPT・Claude・Geminiなどに添付して「この内容で一緒に考えて」と伝えよう。入力内容はこのページから送信されません。</p>
      <div id="maker" hidden><div class="aw-options">{choices}</div>
      <fieldset><legend>入れたい要素（いくつでも）</legend>{features}</fieldset>
      <label>使いたい建物やアイデア（任意）<textarea id="idea" rows="3" maxlength="800" placeholder="例　廃駅で、二周目だけ違う電車が来る話にしたい"></textarea></label>
      <label>AIへのお願い文<textarea id="prompt" rows="7" readonly></textarea></label>
      <div class="aw-row"><button class="aw-btn" id="save">希望と資料をまとめて保存</button><button data-aw-copy="prompt">AIへのお願い文をコピー</button></div>
      <p>添付できないときは、下の仕様とお願い文を順に貼り付けよう。AIの提案は公開前に「お試し」で確認してね。</p></div>
      <div class="aw-row"><a href="asobiba-ai-guide.md" download>AIに渡す資料をダウンロード</a><button hidden data-aw-copy="guide">遊び場の仕様をすべてコピー</button></div>
      <div role="status" id="feedback"></div><textarea hidden readonly aria-label="手動コピー用" id="manual" rows="6"></textarea>
      <script id="aw-data" type="application/json">{data}</script></section>
      </div></div><a class="aw-top" href="#content" aria-label="いちばん上へ">↑</a></div>'''


if __name__ == '__main__':
    import sys
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
