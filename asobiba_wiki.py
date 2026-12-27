"""Render the player guide and consultation tool from the downloadable Markdown."""
from html import escape
import json
from pathlib import Path
import re

GUIDE = Path(__file__).with_name('asobiba-ai-guide.md').read_text(encoding='utf-8')
CHAPTERS = dict(start='最初の一作', effects='部品41種', trigger='きっかけ',
                rules='線のつなぎ方', play='遊び方と決まり', recipes='レシピ10選',
                plans='ひな形10', partner='AIへのお願い')
OPTIONS = {
    'ジャンル': 'おまかせ 謎解き ホラー 冒険 恋愛 物語 競走 宝探し',
    '人数': 'ひとり 友達と どちらでも',
    '目安時間': '5分 15分 30分以上',
    '作り込み': 'かんたん ふつう 本格的',
}
FEATURES = '複数の結末 二周目 くじ 戦い 謎とき レッドストーン'.split()
# 組の色（中身は資料の見出しの順のまま）。
COLORS = {'effects': '#FFB347 #6FD39A #5AAAFF #F29BB8 #C9B8FF'.split(),
          'trigger': '#6FD39A #FFB347 #5AAAFF #FF8A7A #C9B8FF'.split()}
ICON = dict(zip('''ゴール 中間 しるし 鍵 点の玉 宝箱 人 敵 踏む所 押す所 的 なぞなぞ 品を渡す できごと そろう所 陣地 扉 出る橋 消える床 跳ね板 飛ぶ門 着く所
危ない所 落ちる線 言葉 看板文字 音 光 空 体の力 貸す道具 回路 待つ 数える くじ 見分け 点 品 時間と命 覚える おわり
近づく 乗る 離れる 立っている 人数がそろう 跳ぶ しゃがむ 走り出す 3秒じっとする 水に入る 乗り物に乗る 乗り物から降りる 押す 手を振る ブロックを壊す
ブロックを置く 作る・焼く 食べる・飲む 釣る 品を手に持つ 品を捨てる 話す 答える 合言葉を言う ここを見つめる 主人の店で買う 的に当てる 投げる・射る
敵を倒す ほかの人に当てる ほかの人にさわる 傷を受ける 倒れる 火がつく 始まってから何秒 レッドストーン'''.split(),
'''bell flag lantern lock coin chest people sword path hammer pin book gift bolt people flag house path map bolt star pin
warn map chat book bell star moon heart sword bolt clock link star eye coin gift clock book ok
path path path flag people bolt people path clock fish path path hammer heart pick
hammer fire heart fish gift chest chat book chat eye coin pin sword
sword pin people heart warn fire clock bolt'''.split(), strict=True))
# 目的から探す入口：(行き先, 絵, 見出し, 説明)
DOORS = [('start', 'star', 'まず5分で作る', 'ひな形を選んで置くだけ'),
         ('effects', 'chest', '部品を探す', '41種を絵で'),
         ('trigger', 'eye', 'きっかけを選ぶ', 'いつ動く？ 37通り'),
         ('recipes', 'book', 'まねして作る', '組み合わせのレシピ10'),
         ('plans', 'map', 'ひな形', '置く順つき10種'),
         ('ai', 'chat', 'AIと考える', '希望を選んで相談')]
LEVEL = {'初級': 'lv1', '中級': 'lv2', '上級': 'lv3'}


def chapters():
    for key, section in zip(CHAPTERS, GUIDE.split('\n## ')[1:], strict=True):
        title, *articles = section.strip().split('\n### ')
        yield key, title.strip(), articles


def check(plugin=None):
    sections = {key: articles for key, _, articles in chapters()}
    for key, total in [('recipes', 10), ('plans', 10)]:
        if len(sections[key]) != total:
            raise ValueError(key)
    for key, count in [('effects', 41), ('trigger', 37)]:
        labels = re.findall(r'^- ([^｜\n]+)｜', '\n'.join(sections[key]), re.M)
        if len(set(labels)) != count or len(labels) != count or any(x not in ICON for x in labels):
            raise ValueError(key)
        if not plugin:
            continue
        if key == 'effects':
            source = (plugin / 'Buhin.java').read_text(encoding='utf-8')
            names = set(re.findall(r'^    [A-Z]+\("([^"]+)", "[A-Z_]+", Group', source, re.M)) - {'拾う物', '浮かぶ文字'}
            names |= set(re.findall(r'new Card\("([^"]+)"', source))
            if names != set(labels):
                raise ValueError(names ^ set(labels))
        else:
            block = (plugin / 'Kinds.java').read_text(encoding='utf-8').split(' DEEDS ')[1].split(';')[0]
            names = set(re.findall(r'"[A-Z]+", "([^"]+)"', block))
            if len(names) != 25 or not names <= set(labels):
                raise ValueError(names - set(labels))
    if plugin:
        source = (plugin / 'Hinagata.java').read_text(encoding='utf-8')
        names = re.findall(r'^    [A-Z]+\("([^"]+)", "[A-Z_]+"', source, re.M)
        if names != [a.split('｜')[0].strip() for a in sections['plans']]:
            raise ValueError(names)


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
    groups = []
    for article, color in zip(articles, COLORS[key], strict=True):
        name, *lines = article.strip().split('\n')
        groups.append((name, color, _items(lines)))
    chips = [f'<button type="button" class="on" data-g="">すべて<i>{sum(len(m) for _, _, m in groups)}</i></button>']
    cards = []
    for name, color, members in groups:
        chips.append(f'<button type="button" data-g="{escape(name)}" style="--g:{color}">{escape(name)}<i>{len(members)}</i></button>')
        for label, text in members:
            cards.append(f'<article class="aw-card" data-g="{escape(name)}" style="--g:{color}">'
                         f'<span class="aw-ic">{ic(ICON[label], color)}</span><div><h3>{escape(label)}</h3>'
                         f'<em>{escape(name)}</em><p>{escape(text)}</p></div></article>')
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
                     f'</span><span class="aw-tease">{escape(first[:46])}{'…' if len(first) > 46 else ''}</span></span></summary>{_list(body)}</details>')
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
            f'<p class="aw-lead">部品41種・きっかけ37通りを絵で探せる。レシピとひな形も。</p>'
            f'<nav class="aw-doors" aria-label="攻略Wikiを目的から開く">{doors}</nav></section>')


def render(art):
    from viz import ic
    check()
    body = []
    for i, (key, title, articles) in enumerate(chapters(), 1):
        if key in COLORS:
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
      <header class="aw-hero"><div><strong class="aw-badge">遊び場 3.0</strong>
      <h1>遊び場の<br>完全攻略Wiki</h1>
      <p class="aw-lead">部品を置くと、そのまま動く。線でつなぐと、宝探しも物語もボス戦も作れる。</p>
      <form class="aw-find" id="lookup" role="search" hidden onsubmit="return false"><label class="aw-sr" for="q">Wiki内で検索</label>
      <input id="q" type="search" placeholder="鍵・扉・敵・花火…で探す" autocomplete="off"><button type="button" id="clear" hidden>消す</button></form>
      <div id="hits" role="status"></div></div>
      {art('moyooshi', 'aw-art')}</header>
      <nav class="aw-doors" aria-label="目的から探す">{doors}</nav>
      <div class="aw-grid"><nav class="aw-toc" aria-label="攻略Wikiの目次">{nav}<a href="#ai"><small>✦</small>AI相談メーカー</a></nav>
      <div class="aw-book">
      {''.join(body)}
      <p class="aw-empty" id="empty" hidden>見つかりませんでした。ことばを短くしてみよう（例　「鍵」「扉」）。</p>
      <section id="ai" class="aw-sec"><h2><small>✦</small>AI相談メーカー</h2>
      <p>希望を選び、資料付きの相談ファイルをChatGPT・Claude・Geminiなどに添付して「この内容で一緒に考えて」と伝えよう。入力内容はこのページから送信されません。</p>
      <div id="maker" hidden><div class="aw-options">{choices}</div>
      <fieldset><legend>入れたい要素（いくつでも）</legend>{features}</fieldset>
      <label>使いたい建物やアイデア（任意）<textarea id="idea" rows="3" maxlength="800" placeholder="例　廃駅で、二周目だけ違う電車が来る話にしたい"></textarea></label>
      <label>AIへのお願い文<textarea id="prompt" rows="7" readonly></textarea></label>
      <div class="aw-row"><button class="aw-btn" id="save">希望と資料をまとめて保存</button><button data-aw-copy="prompt">AIへのお願い文をコピー</button></div>
      <p>添付できないときは、下の仕様とお願い文を順に貼り付けよう。AIの提案は公開前に7番「試す」で確かめよう。</p></div>
      <div class="aw-row"><a href="asobiba-ai-guide.md" download>AIに渡す資料をダウンロード</a><button hidden data-aw-copy="guide">資料をすべてコピー</button></div>
      <div role="status" id="feedback"></div><textarea hidden readonly aria-label="手動コピー用" id="manual" rows="6"></textarea>
      <script id="aw-data" type="application/json">{data}</script></section>
      </div></div><a class="aw-top" href="#content" aria-label="いちばん上へ">↑</a></div>'''


if __name__ == '__main__':
    import sys
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
