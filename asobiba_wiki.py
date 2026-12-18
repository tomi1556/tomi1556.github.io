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


def chapters():
    for key, section in zip(CHAPTERS, GUIDE.split('\n## ')[1:], strict=True):
        title, *articles = section.strip().split('\n### ')
        yield key, title.strip(), articles


def check(plugin=None):
    sections = {key: articles for key, _, articles in chapters()}
    for key, total in [('recipes', 10), ('plans', 6)]:
        if len(sections[key]) != total:
            raise ValueError(key)
    for key, enum, count in [('trigger', 'Trigger', 18), ('effects', 'Effect', 28)]:
        labels = re.findall(r'^- ([^｜\n]+)｜', '\n'.join(sections[key]), re.M)
        if len(set(labels)) != count or len(labels) != count:
            raise ValueError(key)
        if plugin:
            source = (plugin / 'Play.java').read_text(encoding='utf-8')
            block = source.split('enum ' + enum + ' {')[1].split(';')[0]
            if labels != re.findall(r'\("([^"]+)"\)', block):
                raise ValueError(enum)
            for limit in ('steps.size() > 12', 'requirements.size() > 6', 'memories.size() > 32'):
                if limit not in source:
                    raise ValueError(limit)


def render(art):
    check()
    nav = ''.join(f'<a href="#{k}">{v}</a>' for k, v in CHAPTERS.items())
    body = []
    for i, (key, title, articles) in enumerate(chapters(), 1):
        cards = []
        for j, article in enumerate(articles):
            name, *lines = article.strip().split('\n')
            items = []
            for line in lines:
                if not line.strip():
                    continue
                if not line.startswith('- '):
                    raise ValueError(line)
                label, sep, desc = escape(line[2:]).partition('｜')
                items.append(f'<li><b>{label}</b> {desc}</li>' if sep else f'<li>{label}</li>')
            opened = ' open' if i == 1 and j == 0 else ''
            cards.append(f'<details{opened}><summary>{escape(name)}</summary><ul>{"".join(items)}</ul></details>')
        body.append(f'<section id="{key}"><h2><small>{i:02}</small>{escape(title)}</h2>{"".join(cards)}</section>')
    choices = ''.join(f'<label>{k}<select name="{k}">' +
                      ''.join(f'<option>{v}</option>' for v in opts.split()) +
                      '</select></label>' for k, opts in OPTIONS.items())
    features = ''.join(f'<label><input type="checkbox" value="{f}"> {f}</label>' for f in FEATURES)
    data = json.dumps(GUIDE, ensure_ascii=False).replace('<', r'\u003c')
    return f'''<div id="content" class="aw">
      <a href="guide-asobiba.html">‹ 遊び場の遊び方</a>
      <div class="aw-hero"><div><strong>遊び場 2.4　／　準備中</strong>
      <h1>遊び場の<br>完全攻略Wiki</h1>
      <p>三つの目印から始めよう。どんな冒険にする？</p>
      <div class="aw-row"><a class="aw-btn" href="#start">まずは5分で作る</a><a class="aw-btn aw-alt" href="#ai">AIと一緒に考える ↓</a></div></div>
      {art('moyooshi', 'aw-art')}</div>
      <div class="aw-grid"><aside><nav aria-label="攻略Wikiの目次"><a href="#ai">✦ AI相談メーカー</a>{nav}</nav></aside>
      <div class="aw-book">
      <div class="aw-row" id="lookup" hidden><input type="search" aria-label="Wiki内で検索" placeholder="鍵、店、午前零時…"><button type="button" id="expand">全文を表示</button></div>
      <div id="hits" role="status"></div>
      <p>レシピと設計図は、見本と明記したもの以外は白紙から作る例です。指定がなければ「自由な物語」で、無料・時間と命は無制限、各地点は「調べる」で試そう。</p>
      {''.join(body)}
      <section id="ai"><h2>AI相談メーカー</h2>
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
      <a href="#content">↑ 目次へ戻る</a></div></div></div>'''


if __name__ == '__main__':
    import sys
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
