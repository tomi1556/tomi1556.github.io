# 灯原サイトの組み立て（ヘッダーとフッターを各ページに入れて、静的な HTML を書き出す）
import datetime, math, pathlib, re as _re0
from cast import CAST, BY, SCARF, CLOAK, fig, eater, reds, ridge, say_box
from viz import ic, more, cards, steps, stats, bars, scale, dodont, timeline, daynight, lantern_map, craft, chain, swatches, eq
from guide_deep import deep_sec
import fuguai_page
import guide_play

ADDR = "tomoshibara.life"
DISCORD = "https://discord.gg/wAKGQBHmPS"
SITE = "https://site.tomoshibara.life"
NAV = [("index.html", "トップ"), ("start.html", "はじめる"), ("guide.html", "遊び方"), ("events.html", "夜祭"), ("rules.html", "きまり"), ("hiroba.html", "広場")]

LOGO = '<svg width="30" height="36" viewBox="0 0 10 12" aria-hidden="true" style="display:block;shape-rendering:crispEdges"><rect x="2" y="0" width="6" height="1" fill="currentColor"/><rect x="1" y="1" width="8" height="1" fill="currentColor"/><rect x="1" y="2" width="1" height="6" fill="currentColor"/><rect x="8" y="2" width="1" height="6" fill="currentColor"/><rect x="2" y="2" width="6" height="6" fill="#F2B544"/><rect x="4" y="4" width="2" height="2" fill="#FFF1C4"/><rect x="1" y="8" width="8" height="1" fill="currentColor"/><rect x="4" y="9" width="2" height="3" fill="currentColor"/></svg>'


def connect_fields(java=False):
    def field(name, value):
        return f'''<button type="button" class="connect-field" data-copy="{value}" aria-label="{name} {value} をコピー">
          <span class="connect-name">{name}</span><b>{value}</b>
          <span class="copy-mark" aria-hidden="true"><svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 6h11v12H6zM3 14H2V2h11v1"/><path d="m2 10 5 5L18 4"/></svg><span>コピー</span></span>
        </button>'''
    address = field("サーバーアドレス", ADDR)
    port = "" if java else field("統合版ポート", "5156")
    return f'<div class="connect">{address}{port}</div>'


def addr_box(extra=""):
    return f'''<div class="addr"{extra}>
  <span class="addr-t"><small>アドレス（Java版・統合版 共通）</small><b>{ADDR}</b></span>
  <span class="addr-p"><small>統合版のポート</small><b>5156</b></span>
  <button type="button" class="pbtn" data-copy="{ADDR}">アドレスをコピー</button>
</div>
<p class="addr-note" data-note role="status">統合版はポートを 19132 から <b class="port">5156</b> に変更。Java版はアドレスのみ。</p>'''


# ナビのアイコン（16×16 のドット絵。# は線、o は灯りの色）
import hashlib as _hl
# 見た目と動きのファイルを変えたら URL も変わる（古いものがブラウザに残って、表示が崩れないように）
_ASSET_V = _hl.sha1(b"".join(
    (pathlib.Path(__file__).parent / "assets" / name).read_bytes()
    for name in ("site.css", "site.js", "fx.js", "hero.js", "first-light.svg")
)).hexdigest()[:8]

ICONS = {
    "index.html": ["......####......", ".....######.....", ".....#....#.....", ".....#oooo#.....", ".....#oooo#.....", ".....#oooo#.....", ".....#oooo#.....", ".....######.....", ".......##.......", ".......##.......", ".......##.......", ".......##.......", ".......##.......", "......####......", ".....######.....", "................"],
    "start.html": ["................", "...##########...", "...#........#...", "...#........#...", "...#....#...#...", "...#....##..#...", "...#.######.#...", "...#.#######o...", "...#.######.#...", "...#....##..#...", "...#....#...#...", "...#........#...", "...#........#...", "...##########...", "................", "................"],
    "guide.html": ["................", "................", ".######..######.", ".#....#..#....#.", ".#.oo.#..#.oo.#.", ".#....#..#....#.", ".#.oo.#..#.oo.#.", ".#....#..#....#.", ".#.oo.#..#.oo.#.", ".#....#..#....#.", ".#....####....#.", ".##############.", "................", "................", "................", "................"],
    "events.html": ["................", "......####......", ".......##.......", ".....######.....", "....#oooooo#....", "...#oooooooo#...", "...##########...", "...#oooooooo#...", "...#oooooooo#...", "...##########...", "...#oooooooo#...", "....#oooooo#....", ".....######.....", ".......##.......", "......####......", "................"],
    "support.html": ["................", "................", "..####....####..", ".#oooo#..#oooo#.", "#oooooo##oooooo#", "#oooooooooooooo#", "#oooooooooooooo#", ".#oooooooooooo#.", "..#oooooooooo#..", "...#oooooooo#...", "....#oooooo#....", ".....#oooo#.....", "......#oo#......", ".......##.......", "................", "................"],
    "hiroba.html": ["................", "................", "..############..", ".#............#.", ".#............#.", ".#..oo.oo.oo..#.", ".#..oo.oo.oo..#.", ".#............#.", ".#............#.", "..#####..#####..", "......#.#.......", "......##........", "......#.........", "................", "................", "................"],
    "rules.html": ["................", "..###########...", "..#.........#...", "..#.oooooo..#...", "..#.........#...", "..#.oooooooo#...", "..#.........#...", "..#.oooooo..#...", "..#.........#...", "..#.oooo....#...", "..#.........#...", "..#......####...", "..#......#.#....", "..#......##.....", "..#########.....", "................"],
}


def icon(h):
    rects = []
    for y, row in enumerate(ICONS[h]):
        for x, ch in enumerate(row):
            if ch != ".":
                rects.append(f'<rect x="{x}" y="{y}" width="1" height="1" class="{"ic-l" if ch == "o" else "ic-s"}"/>')
    return '<svg class="ic" viewBox="0 0 16 16" aria-hidden="true">' + "".join(rects) + "</svg>"


def mokuji():
    """すべてのページへの入口（ヘッダーの「もくじ」で開く）。"""
    groups = [
        ("よく使う", [("start.html", "はじめての方へ"), ("words.html", "ことばの辞典"), ("commands.html", "コマンド一覧"), ("start.html#faq", "よくある質問")]),
        ("遊び方", [("guide.html", "遊び方のはじめ")] + [(f"guide-{c['id']}.html", c["t"]) for c in CH]),
        ("Wiki", [("wiki.html", "技 Wiki"), ("himon.html", "紋 Wiki"), ("akashi.html", "実績 Wiki"), ("hisato.html", "里 Wiki"), ("wiki-hiuo.html", "灯魚図鑑"), ("wiki-build.html", "技の組み立て"), ("wiki-combo.html", "合わせ技と熟練"), ("wiki-hiden.html", "秘伝"), ("wiki-ude.html", "腕試し"), ("wiki-oowaza.html", "大技"), ("wiki-hihakobi.html", "灯運び")]),
        ("灯原", [("events.html", "夜祭"), ("satos.html", "里の一覧"), ("characters.html", "ひとびと"), ("playstyle.html", "遊び方を選ぶ"), ("rules.html", "きまり"), ("support.html", "支える")]),
        ("広場", [("hiroba.html", "広場"), ("iken.html", "意見の広場"), ("hiroba.html#ayumi", "案の歩み"), ("patch.html", "パッチノート"), ("rekishi.html", "灯原の歴史"), ("hiroba.html#toi", "運営からの問い"), ("techo.html", "自分の帳面"), ("fuguai.html", "不具合の報告")]),
    ]
    cols = "".join(f'<div class="mk-g"><h2>{h}</h2><ul>' + "".join(f'<li><a href="{u}">{t}</a></li>' for u, t in items) + "</ul></div>" for h, items in groups)
    return f'''<dialog class="mk" id="mokuji" aria-label="もくじ"><div class="wrap mk-in"><div class="mk-top"><b>もくじ</b><button type="button" class="mk-s" data-qs>ことばで探す</button><button type="button" class="mk-x" data-mk-x aria-label="とじる">×</button></div><div class="mk-cols">{cols}</div></div></dialog>'''


DISCORD_LOGO = '<svg id="discord-logo" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.3 4.4A19.8 19.8 0 0 0 15.4 3l-.6 1.3a18.4 18.4 0 0 0-5.6 0L8.6 3a19.7 19.7 0 0 0-4.9 1.4C.6 9 -.3 13.6.1 18.1A19.9 19.9 0 0 0 6.2 21l1.3-2.1c-.7-.3-1.4-.6-2-1l.5-.4a14.2 14.2 0 0 0 12 0l.5.4c-.6.4-1.3.7-2 1l1.3 2.1a19.8 19.8 0 0 0 6.1-3c.5-5.2-.9-9.8-3.6-13.7zM8.5 15.4c-1.2 0-2.2-1.1-2.2-2.4s1-2.4 2.2-2.4 2.2 1.1 2.2 2.4-1 2.4-2.2 2.4zm7 0c-1.2 0-2.2-1.1-2.2-2.4s1-2.4 2.2-2.4 2.2 1.1 2.2 2.4-1 2.4-2.2 2.4z"/></svg>'
DISCORD_USE = '<svg aria-hidden="true" viewBox="0 0 24 24"><use href="#discord-logo"/></svg>'


def header(cur):
    links = "".join(f'<a href="{h}" class="nl"{" aria-current=\"page\"" if h == cur else ""}>{icon(h)}<span>{t}</span></a>' for h, t in NAV)
    return f'''<a href="#content" class="skip">本文へ進む</a>
<header class="hdr"><div class="wrap hdr-in">
  <a href="index.html" class="logo">{LOGO}<span>灯原</span></a>
  <nav class="nav" aria-label="メイン">{links}</nav>
  <button type="button" class="qs-btn find-btn" aria-label="サイト内を探す" aria-haspopup="dialog" title="サイト内を探す (Ctrl / ⌘ + K)" data-qs><svg viewBox="0 0 16 16" aria-hidden="true"><path fill-rule="evenodd" d="M3 1h6v2h2v6H9v2H3V9H1V3h2zm0 2v6h6V3zM9 9h3v2h2v2h2v2h-3v-2h-2v-2H9z"/></svg><span>探す</span></button>
  <button type="button" class="qs-btn mk-btn" aria-label="もくじ" aria-haspopup="dialog" data-mk aria-expanded="false" aria-controls="mokuji"><svg viewBox="0 0 16 16" aria-hidden="true"><rect x="2" y="3" width="12" height="2"/><rect x="2" y="7" width="12" height="2"/><rect x="2" y="11" width="12" height="2"/></svg><span>もくじ</span></button>
  <a href="{DISCORD}" class="discord-link" target="_blank" rel="noopener" aria-label="Discord に参加（新しいタブ）">{DISCORD_LOGO}Discord<span aria-hidden="true">↗</span></a>
</div>{mokuji()}</header>'''


# シーズンの開幕（作った日で、開催前・開催中の文を出し分ける。ブラウザでは site.js が時刻で切り替える）
_SEASON_LIVE = datetime.date.today() >= datetime.date(2026, 11, 7)
_LIVE_H = "" if _SEASON_LIVE else " hidden"
_PRE_H = " hidden" if _SEASON_LIVE else ""


def foot_end():
    return f'''<div class="wrap foot-end"><a href="index.html" class="logo">{LOGO}<span>灯原</span></a><p class="legal">灯原は非公式のファンサーバーです。Mojang Studios および Microsoft とは関係ありません。Minecraft は Mojang Synergies AB の商標です。<a class="zero" href="reiji.html" aria-label="0:00">0:00</a></p></div>'''


def footer(compact=False):
    if compact:
        return f'<footer class="guide-end">{foot_end()}</footer>'

    ch = "".join(f'<li><a href="guide-{c["id"]}.html">{c["t"]}</a></li>' for c in CH)
    cols = [
        ("はじめる", [("start.html#join", "入り方"), ("start.html#first", "最初の夜"), ("playstyle.html", "遊び方を選ぶ"), ("commands.html", "コマンド一覧"), ("words.html", "ことばの辞典"), ("start.html#faq", "よくある質問")]),
        ("遊び方", None),
        ("Wiki", [("wiki.html", "技 Wiki"), ("himon.html", "紋 Wiki"), ("akashi.html", "実績 Wiki"), ("hisato.html", "里 Wiki"), ("wiki-hiuo.html", "灯魚 Wiki（図鑑）")]),
        ("灯原", [("events.html", "夜祭"), ("satos.html", "里の一覧"), ("characters.html", "ひとびと"), ("rules.html", "きまり"), ("hiroba.html", "広場"), ("iken.html", "意見の広場"), ("fuguai.html", "不具合の報告"), ("patch.html", "パッチノート"), ("rekishi.html", "灯原の歴史"), ("support.html", "支える"), (DISCORD, "Discord")]),
    ]
    cm = ""
    for h, items in cols:
        lis = ch if items is None else "".join(f'<li><a href="{u}"{" target=\"_blank\" rel=\"noopener\"" if u.startswith("http") else ""}>{t}</a></li>' for u, t in items)
        cm += f'<details class="fm" open><summary><h3>{h}</h3></summary><ul>{lis}</ul></details>'
    # 灯りの輪：6人と灯籠、闇の端に灯喰い
    xs = [14, 25, 38, 55, 68, 80]
    camp = "".join(f'<span class="cm" style="left:{x}%">{fig(c["id"], i % 2 == 0)}</span>' for i, (x, c) in enumerate(zip(xs, CAST)))
    camp += "".join(f'<span class="lp" style="left:{x}%"><i class="rl" style="--d:0s"><i class="rl-g"></i><i class="rl-c"></i><i class="rl-h" style="background:var(--amber);box-shadow:0 0 18px 4px rgba(242,181,68,.75)"></i><i class="rl-p"></i></i></span>' for x in (6, 46, 89))
    camp += f'<span class="cm foe" style="left:97%">{eater()}</span>'
    return f'''<footer class="foot s-rock"><div class="edge"></div>
  <div class="wrap foot-cta">
    <div><h2 class="disp" style="font-size:clamp(30px,4.6vw,56px);line-height:1.3;margin-bottom:24px">夜は、ひとりより大勢で。</h2>
    {addr_box()}</div>
    <div class="btns"><a href="start.html" class="gbtn">入り方を見る</a><a href="{DISCORD}" class="pbtn dbtn" target="_blank" rel="noopener">{DISCORD_USE}Discord に参加</a></div>
  </div>
  <div class="camp" aria-hidden="true"><div class="camp-in">{camp}</div><div class="camp-g"></div></div>
  <div style="background:#101215">
  <nav class="wrap foot-map" aria-label="サイトの地図">{cm}</nav>
  {foot_end()}
  </div>
</footer>
<div class="gauge" aria-hidden="true"><i></i></div>'''


# 夜空の下に敷く景色の縁（ページごとに、立っている人とひとことが変わる）
RIDGE = {
    "start.html": dict(seed=2, cast=[("hino", 9, True)], say=("hino", "最初の1基は、ここに置こう。")),
    "guide.html": dict(seed=3, cast=[("hino", 7, True), ("yuki", 37, False)], say=("yuki", "好きな遊びを探してみてね。")),
    "events.html": dict(seed=4, cast=[("momo", 10, True), ("hino", 13, False), ("sora", 34, True)], say=("momo", "土曜の21時、広場でね！")),
    "rules.html": dict(seed=5, cast=[("shino", 9, True)], say=("shino", "人の灯りは、守るもの。")),
    "support.html": dict(seed=6, cast=[("yuki", 9, True), ("hino", 12, False)], say=("yuki", "名前は、ちゃんと残すからね。")),
    "404.html": dict(seed=7, cast=[("hino", 12, True)], say=("hino", "あれ……こっちは闇の中だ。"), eaters=(40,)),
    "characters.html": dict(seed=8, cast=[("hino", 6, True), ("momo", 13, False), ("sora", 20, True), ("waka", 27, False), ("shino", 34, True), ("yuki", 41, False)], lamps=4),
    "hiroba.html": dict(seed=14, cast=[("momo", 9, True), ("sora", 33, False)], say=("momo", "書いた声は、ちゃんと届くよ。")),
    "techo.html": dict(seed=16, cast=[("yuki", 9, True)], say=("yuki", "あなたの足あと、ここに残してあるよ。")),
    "satos.html": dict(seed=13, cast=[("hino", 9, True), ("waka", 30, False)], say=("hino", "どの里にも、灯りの物語があるんだ。")),
    "words.html": dict(seed=12, cast=[("yuki", 9, True)], say=("yuki", "分からないことばは、ここで探してね。")),
    "commands.html": dict(seed=9, cast=[("hino", 9, True)], say=("hino", "/tomoshibi だけ覚えれば大丈夫。")),
    "wiki.html": dict(seed=10, cast=[("yuki", 9, True), ("waka", 36, False)], say=("yuki", "130の技、ぜんぶ書きとめたよ。")),
    "wiki-hiuo.html": dict(seed=11, cast=[("sora", 10, True)], say=("sora", "「秘」の魚は、まだ見つからない……")),
}
_CH_WHO = {"lantern": "hino", "night": "shino", "higui": "shino", "buff": "momo", "hiwaza": "waka", "fish": "sora", "himon": "yuki", "akashi": "yuki", "more": "sora", "sato": "hino", "shoku": "waka", "musubi": "momo", "ichiba": "sora", "mise": "momo", "moyooshi": "waka", "boss": "shino", "deep": "hino", "casino": "momo", "naoshi": "yuki"}
_PATH_WHO = {"light": "hino", "night": "shino", "mine": "momo", "wood": "waka", "farm": "waka", "fish": "sora", "craft": "yuki", "travel": "sora", "ranch": "momo", "arcane": "hino"}


def _ridge_for(file):
    if file in RIDGE:
        return ridge(**RIDGE[file])
    m = _re0.match(r"guide-(\w+)\.html", file)
    if m:
        k = [c["id"] for c in CH].index(m.group(1))
        who = _CH_WHO[m.group(1)]
        return ridge(seed=20 + k, cast=[(who, 9, True)], eaters=(41,) if m.group(1) == "higui" else ())
    if file.startswith("akashi"):
        return ridge(seed=60 + len(file), cast=[("yuki", 9, True)], say=("yuki", "ぜんぶ、書きとめておいたよ。") if file == "akashi.html" else None)
    m = _re0.match(r"wiki-(\w+)\.html", file)
    if m and m.group(1) in _PATH_WHO:
        return ridge(seed=40 + len(m.group(1)), cast=[(_PATH_WHO[m.group(1)], 9, True)])
    return ridge(seed=1)


def _with_ridge(file, body):
    """先頭の夜空（.hero）の終わりに景色の縁を入れ、次のセクションに縁（ギザギザ）がなければつける。"""
    if not body.startswith('<div class="hero') or file == "index.html":
        return body
    i = body.find("<section")
    head, rest = (body[:i], body[i:]) if i >= 0 else (body, "")
    # 後続の通知欄を避け、先頭の .hero 自身が閉じる位置に差し込む。
    depth = 0
    for tag in _re0.finditer(r"</?div\b[^>]*>", head):
        depth += -1 if tag[0].startswith("</") else 1
        if depth == 0:
            j = tag.start()
            break
    else:
        raise ValueError(f"{file}: hero の終端がありません")
    head = head[:j] + "  " + _ridge_for(file) + "\n" + head[j:]
    if rest:
        k = rest.index(">") + 1
        if '<div class="edge">' not in rest[k:k + 40]:
            rest = rest[:k] + '\n  <div class="edge"></div>' + rest[k:]
    return head + rest


# 光の道の背骨（読み進めるほど節がともり、点線がのびる）をつけるページ
SPINED = {"index.html", "start.html", "rules.html", "events.html", "support.html", "playstyle.html"}



# 支え手の印（ゲームと同じ 9×9 の絵。Tomoshibara-Project の src/Akashi/tools/pack_supporter.py と同じ形）
SUP_TIERS = [
    ("灯の芽", 500, "#78E678", [".........", "..ll.....", ".lwwl.ll.", "..lwlwwl.", "....mll..", "....m....", "...omo...", "..ommmo..", "..ooooo.."]),
    ("灯明", 1000, "#FFAA00", ["....w....", "...wwl...", "...lwl...", "....m....", "...omo...", "...oll...", "...oll...", "...oll...", "..ooooo.."]),
    ("大灯籠", 3000, "#FFFF55", ["....o....", "..ooooo..", ".olwwwlo.", ".olwwwlo.", ".ommmmmo.", ".olwwwlo.", ".olwwwlo.", "..ooooo..", "....o...."]),
    ("常夜灯", 5000, "#FFAA00", ["....w....", "..mmmmm..", ".mmmmmmm.", "..lwwwl..", "..lwwwl..", "..mmmmm..", "...olo...", "...olo...", ".mmmmmmm."]),
]
_SUP_SHADE = {"o": .38, "m": .63, "l": .84, "w": 1.0}


def sup_mark(i, size=18, cls="supm"):
    name, yen, col, rows = SUP_TIERS[i]
    r, g, b = int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16)
    rects = "".join(f'<rect x="{x}" y="{y}" width="1" height="1" fill="rgb({int(r * _SUP_SHADE[c])},{int(g * _SUP_SHADE[c])},{int(b * _SUP_SHADE[c])})"/>'
                    for y, row in enumerate(rows) for x, c in enumerate(row.ljust(9, ".")) if c in _SUP_SHADE)
    return f'<svg class="{cls}" viewBox="0 0 9 9" width="{size}" height="{size}" shape-rendering="crispEdges" aria-hidden="true">{rects}</svg>'


# 里の一覧・実績の殿堂・支え手の壁：ゲームの Hiroba → 受け取り役 から読む（読めなければ data/live/*.json）
import json as _lj
AK = _lj.loads((pathlib.Path(__file__).parent / "data" / "akashi.json").read_text(encoding="utf-8"))
AK_COUNT = len(AK["defs"])
_LIVE_API = _lj.loads((pathlib.Path(__file__).parent / "data" / "iken.json").read_text(encoding="utf-8")).get("api", "") if (pathlib.Path(__file__).parent / "data" / "iken.json").exists() else ""
_LIVE_V = _hl.sha1((pathlib.Path(__file__).parent / "assets" / "live.js").read_bytes()).hexdigest()[:8]
_LIVE_JS = f'<script src="assets/live.js?v={_LIVE_V}" data-api="{_LIVE_API}" defer></script>'


def landscape(file):
    stem = file.removesuffix(".html")
    if stem in {"events", "guide-casino", "guide-ichiba", "guide-mise", "guide-moyooshi"}:
        return "festival"
    if stem in {"wiki-hiuo", "wiki-fish", "guide-fish", "satos", "guide-sato", "hiroba", "iken", "techo", "support"}:
        return "harbour"
    if stem.startswith(("akashi", "himon", "hisato")) or stem in {"guide-night", "guide-akashi", "guide-himon", "patch"}:
        return "stars"
    if stem.startswith("wiki") or stem in {"guide-shoku", "guide-hiwaza", "guide-buff", "words", "commands"}:
        return "mill"
    if stem in {"guide", "rules", "guide-lantern", "guide-deep", "guide-boss", "guide-higui", "guide-naoshi", "guide-musubi"}:
        return "gate"
    return "village"


PLAZA_FILES = {"hiroba.html", "techo.html", "satos.html", "iken.html", "fuguai.html", "patch.html", "rekishi.html"}
_PLAZA_V = _hl.sha1(b"".join((pathlib.Path(__file__).parent / "assets" / f).read_bytes()
                             for f in ("plaza.css", "quill.svg", "lens.svg"))).hexdigest()[:8]


def _guide_version(*files):
    return _hl.sha1(b"".join((pathlib.Path(__file__).parent / "assets" / f).read_bytes()
                             for f in files)).hexdigest()[:8]


_ART_V = _guide_version("chapter-art.svg", "first-light.svg")
_GUIDE_V = _guide_version("guide.css")
_READER_V = _guide_version("reader.css", "reader.js")
_LESSON_V = _guide_version("lesson.css", "lesson.js", "lesson-forest.svg")
_BOOK_V = _guide_version("guide-book.css", "guide-book.js")
_DISCOVER_V = _guide_version("discover.css")


def page(file, title, desc, body, hero_min=""):
    cur = file if file in dict(NAV) else "hiroba.html" if file in ("iken.html", "techo.html", "satos.html", "fuguai.html", "patch.html", "rekishi.html") else ("guide.html" if file.startswith(("guide-", "wiki", "akashi")) else "start.html" if file in ("commands.html", "playstyle.html", "words.html") else "guide.html" if file == "satos.html" else "")
    body = _with_ridge(file, body)
    url = SITE + ("/" if file == "index.html" else "/" + file)
    is_top = file == "index.html"
    plaza = file in PLAZA_FILES
    plaza_css = f'<link rel="stylesheet" href="assets/plaza.css?v={_PLAZA_V}">' if plaza else ""
    extra_css = ""
    if file == "asobiba-wiki.html":
        _aw = _hl.sha1(b"".join((pathlib.Path(__file__).parent / "assets" / n).read_bytes() for n in ("asobiba.css", "asobiba.js"))).hexdigest()[:8]
        extra_css = f'<link rel="stylesheet" href="assets/asobiba.css?v={_aw}"><script defer src="assets/asobiba.js?v={_aw}"></script>'
    elif file == "guide.html":
        extra_css = f'<link rel="stylesheet" href="assets/guide.css?v={_GUIDE_V}">'
    elif file.startswith(("guide-", "wiki-guide")):
        extra_css = f'<link rel="stylesheet" href="assets/guide-book.css?v={_BOOK_V}">'
        if file.startswith("guide-"):
            extra_css += f'<link rel="stylesheet" href="assets/lesson.css?v={_LESSON_V}"><script defer src="assets/lesson.js?v={_LESSON_V}"></script>'
        elif file == "wiki-guide.html":
            extra_css += f'<script defer src="assets/guide-book.js?v={_BOOK_V}"></script>'
        else:
            extra_css += f'<link rel="stylesheet" href="assets/reader.css?v={_READER_V}"><script defer src="assets/reader.js?v={_READER_V}"></script>'
    elif is_top:
        extra_css = f'<link rel="stylesheet" href="assets/discover.css?v={_DISCOVER_V}">'
    if file in ("guide-asobiba.html", "wiki-guide-asobiba.html"):
        _aw = _hl.sha1((pathlib.Path(__file__).parent / "assets" / "asobiba.css").read_bytes()).hexdigest()[:8]
        extra_css += f'<link rel="stylesheet" href="assets/asobiba.css?v={_aw}">'
    if plaza and file != "hiroba.html":
        body = body.replace('<h1 class="disp h1-sub">', '<a class="pl-back" href="hiroba.html">広場に戻る</a><h1 class="disp h1-sub">', 1)
    return f'''<!doctype html>
<html lang="ja" class="nojs">
<head>
<script>document.documentElement.className="js";if(matchMedia("(prefers-reduced-motion: reduce)").matches)document.documentElement.className+=" rm"</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#070E20">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="灯原">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta property="og:locale" content="ja_JP">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/icon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=DotGothic16&family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap">
<link rel="stylesheet" href="assets/site.css?v={_ASSET_V}">{plaza_css}{extra_css}
</head>
<body data-land="{landscape(file)}"{' class="plaza"' if plaza else ''}{' class="spined"' if file in SPINED else ''}>
{header(cur)}
<main>
{body}
</main>
{footer(file.startswith(("guide-", "wiki-guide")))}
<script src="assets/site.js?v={_ASSET_V}" defer></script>
<script src="assets/fx.js?v={_ASSET_V}" defer></script>{f"<script src=\"assets/hero.js?v={_ASSET_V}\" defer></script>" if is_top else ""}
</body>
</html>
'''


def sub_hero(cur, h1, lead, toc):
    t = "".join(f'<a href="#{i}">{n}</a>' for i, n in toc)
    return f'''<div class="hero">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div><div class="moon" aria-hidden="true"></div>
  <div class="wrap phead" id="content">
    <h1 class="disp h1-sub">{h1}</h1>
    <p class="lead">{lead}</p>
    {f'<nav class="toc" aria-label="このページの内容">{t}</nav>' if t else ''}
  </div>
</div>'''


def cd(kind, label):
    return f'''<div class="cd" role="timer" aria-label="{label}" data-{kind}-cd>
  <div class="cd-u"><b data-u="d">–</b><span>日</span></div><div class="cd-u"><b data-u="h">––</b><span>時間</span></div><div class="cd-u"><b data-u="m">––</b><span>分</span></div><div class="cd-u"><b data-u="s">––</b><span>秒</span></div>
</div>'''


_CMD_N = [0]
_CMDS = [
    ("導", "#FFE3A3", "灯原のメニュー", "Hishirube", "はじめて来たときに渡す「メニューの品」を右クリックしても、同じメニューが開きます。", [
        ("/menu", "", "灯原のメニューを開く。<b>迷ったらこれ</b>。1枚の画面に、灯原のすべての行き先（育てる・暮らす・困ったら）。知らせのある札だけが光ります。押せば1回でその画面へ（<span class=\"kbd\">/tomoshibara</span> でも同じ）"),
        ("/sagasu", "[言葉]", "したいことを言葉でさがして、その画面へ行く（例：<span class=\"kbd\">/sagasu ワープ</span>。ひらがな・ローマ字でも。<span class=\"kbd\">/help</span> でも開く）"),
        ("/menu item", "", "メニューの品（右クリックでメニューが開く品）をもう一度もらう"),
        ("/link", "", "Discord とつなぐ。出た6けたの数字を、Discord の「はじめての方へ」→「Discord と連携」か <span class=\"kbd\">/link 数字</span> に入れる。はじめてつなぐと灯籠5基"),
        ("/link status", "", "いまつながっている Discord を見る"),
        ("/link off", "", "Discord との連携を外す"),
        ("/menu jibun", "", "自分の支度：灯りの色・最初の紋・称号を選ぶ（メニューの「自分」からも）"),
        ("/kaitaku", "[heigen|umi|mori]", "開拓地へ出発（はじまり・里から1,500ブロック以上、だれかの灯籠から600ブロック以上はなれた平らな土地）。平原・海の近く・森・おまかせから選べます。着いてから「ここを拠点にする」か決められます"),
        ("/kaitaku group", "", "組の仲間に「準備できた？」を聞き、そろったら同じ開拓地の近くへ"),
        ("/kaitaku join", "", "組が出発した開拓地へ、あとから行く（30分）"),
        ("/kaitaku home", "", "いまの場所を拠点にする（倒れたら、ここで復活）。<span class=\"kbd\">/kaitaku unhome</span> で外す"),
        ("/michibiki", "", "導き（はじめての体験）をもう一度。最後に「選びの間」で、だれと始めるかを歩いて選びます"),
        ("/hud", "", "上のバー（ボスバー）・下の文字（アクションバー）・効果音を切りかえる。<span class=\"kbd\">/hud bar off</span>・<span class=\"kbd\">/hud action off</span>・<span class=\"kbd\">/hud sound off</span>・<span class=\"kbd\">/hud on</span>・<span class=\"kbd\">/hud side</span>（右の小さな表示）・<span class=\"kbd\">/hud news less</span>（みんなの知らせを少なめに）。メニューの「表示と音」でも切りかえられる"),
    ]),
    ("話", "#8EA2FF", "Discord で使うもの", "灯原ボット", "灯原の Discord で打つコマンドです。「はじめての方へ」のボタンからでも、同じことができます。<b>使うには、先に /link で連携してください。</b>", [
        ("/link", "<数字>", "ゲームで出た6けたの数字で、マイクラとつなぐ（<span class=\"kbd\">/連携</span> でも同じ）"),
        ("/通知", "", "Discord に届く通知（手紙・夜祭・ログイン）を選ぶ"),
        ("/カード", "[MCID]", "灯原のカード（実績の点・技・灯魚・紋・里・過ごした時間を1枚の絵に）"),
        ("/番付", "[種類]", "9つの番付（実績・時間・夜・技・灯魚・灯原一・紋・灯籠・里）の上位10人と、自分の順位"),
        ("/通報", "", "困ったことを運営に知らせる（窓口のボタンからでも）"),
    ]),
    ("灯", "#F2B544", "灯籠と光の道", "Tomoshibi", "灯籠を、手に何も持たずに右クリックすると、その灯籠の画面が開きます。", [
        ("/tomoshibi", "", "メニューを開く。<b>これだけ覚えれば大丈夫</b>（<span class=\"kbd\">/tomo</span> でも同じ）"),
        ("/tomoshibi mine", "", "自分の灯籠の一覧。何夜育ったか・消えている灯籠・そこまでの案内"),
        ("/tomoshibi info", "", "いま立っている灯籠のつながりと、灯籠の数"),
        ("/tomoshibi recipe", "", "灯籠の作り方"),
        ("/tomoshibi buffs", "", "加護を見る・かけらで解放する"),
        ("/tomoshibi name", "<名前>", "近くの自分の灯籠を名前つき灯籠にする（16文字まで）"),
        ("/tomoshibi unname", "", "名前つき灯籠の名前を取り消す"),
        ("/tomoshibi list", "", "行ける名前つき灯籠の一覧"),
        ("/tomoshibi go", "<名前>", "名前つき灯籠へ灯渡り"),
        ("/tomoshibi home", "", "「帰る場所」に決めた名前つき灯籠へ灯渡り"),
        ("/tomoshibi trust", "<名前>", "仲間にする（もう一度で外す）。いまサーバーにいる人だけ"),
        ("/tomoshibi colors", "", "灯りの色の一覧"),
        ("/tomoshibi color", "<色>", "灯りの色を変える"),
        ("/tomoshibi invite", "", "自分の招待コードを見る"),
        ("/tomoshibi code", "<コード>", "友達の招待コードを使う"),
        ("/tomoshibi particles", "<off|low|normal>", "自分に見える光の粒の量（重いときは low）"),
        ("/tomoshibi top", "", "灯籠の多い人"),
    ]),
    ("里", "#E9824A", "里", "Hisato", "<span class=\"kbd\">/sato</span> は <span class=\"kbd\">/hisato</span> でも同じ。里の記録を手に持って右クリックするか、里灯を素手で右クリックしても、同じホームが開きます。", [
        ("/sato", "", "里のホームを開く。<b>これだけ覚えれば大丈夫</b>（里のない人は、里を探す・開く画面）"),
        ("/sato job", "", "職の画面（位・バフ・棟梁の試し・転職の試し・弟子）"),
        ("/sato board", "", "掲示板（日課・週課・里の頼み・大事業）"),
        ("/sato kura", "", "蔵（棚・納める・出し入れの記録）"),
        ("/sato map", "", "里の地図（土地・屋敷・建築中の区画・喰われた灯籠）"),
        ("/hihakobi", "", "灯運び（出立・手伝う・灯の社）"),
        ("/hihakobi iku", "[里の名前]", "運んでいる火のそばへ飛ぶ（1つの旅で1回）"),
        ("/hihakobi uke", "", "火のそばで担ぐ・受け取る（しゃがむのと同じ）"),
        ("/hihakobi oku", "", "担いでいる火を、その場に置く"),
        ("/hihakobi yashiro", "", "灯の社（集めた火と恵み）"),
        ("/nakama", "", "仲間（組・合流・手紙・合図・離れる）。里がなくても使えます。メニューの「仲間」からも"),
        ("/friend", "", "フレンド（一覧・申し出・近くの人・灯し星・ことほぎ）。メニューの「フレンド」からも"),
        ("/friend near", "", "近くの人（8ブロック以内）。灯し星を贈る・フレンドになる・証を見る"),
        ("/friend hoshi", "<名前>", "その人に灯し星を贈る（会って・同じ人には1日1回）"),
        ("/friend log", "", "灯し星の記録（もらった人・贈った人）"),
        ("/nakama mail", "", "受信箱（手紙・小包・里の知らせ・里の便り）"),
        ("/nakama haishin", "", "配信中モード（座標を伏せる・知らない人の誘いを止める）。メニューの「表示と音」からも"),
        ("/sato home", "", "帰里：里灯へ帰る（待ち時間あり）"),
        ("/nakama party", "[言葉]", "組の画面を開く。言葉をつけると、組にだけ話す"),
        ("/sato c", "[言葉]", "里の民にだけ話す。言葉なしで打つと、これからのチャットがずっと里のチャットに（もう一度でもどる・「!」で始めるとみんなへ）"),
        ("/sato accept", "", "誘い・申し込み・合流の頼みを受ける（チャットの［受ける］を押しても同じ）"),
        ("/sato deny", "", "断る"),
        ("/sato book", "", "里の記録をもう一度もらう"),
    ]),
    ("実績", "#F29BB8", "実績", "Akashi", "報酬の受け取り、称号・足跡の選択は、画面からもできます。", [
        ("/akashi", "", "実績の一覧を開く"),
        ("/mitame", "", "見た目：称号・足あと・演出・灯りの色・名前の印を、1つの画面で付けかえる（メニューの自分の顔からも）"),
        ("/akashi week", "", "今週の実績（毎週3つ・得ると週の点）とおすすめ"),
        ("/akashi tsuki", "", "月の実績（毎月かわる、みんな同じ6つ。そろえるとその月の称号）"),
        ("/akashi miru", "<名前>", "その人の飾り棚・位・章の進みを見る（しゃがんで素手で人を右クリック→「証を見る」でも）"),
        ("/akashi emaki", "", "絵巻（テーマで束ねた実績。そろえると称号・灯りの色・足跡）"),
        ("/akashi top", "", "実績の番付"),
        ("/akashi stats", "[名前]", "記録を見る"),
        ("/akashi track", "<id|off>", "実績を追跡する（画面の上に進み具合が出る）"),
        ("/akashi title", "<id|off>", "称号を選ぶ"),
        ("/akashi trail", "<id|off>", "足跡を選ぶ"),
        ("/akashi supporter", "[hide|show]", "支え手の印と、サイトの「支え手の壁」に載せるかどうか"),
    ]),
    ("技", "#5AAAFF", "技", "Hiwaza", "<span class=\"kbd\">/waza</span> は <span class=\"kbd\">/hiwaza</span> でも同じ。便利な技は、覚えたあとで使えます。", [
        ("/waza", "", "技の画面を開く（技の木・使う技・今日の務め・灯魚図鑑）"),
        ("/waza use", "[技]", "使う技の一覧／その技を使う"),
        ("/waza kiri", "", "切り替える技の一覧（押すとオン／オフ）"),
        ("/waza main", "<技>", "主技を決める（しゃがみ2回で使う）"),
        ("/waza sub", "<技>", "副技を決める（しゃがんで F で使う）"),
        ("/waza tasks", "", "今日の務め"),
        ("/waza combo", "", "合わせ技の一覧（目覚めたもの・手がかり・★で段を上げる）"),
        ("/waza oowaza", "[道]", "大技の一覧と形の選びかえ。道の名前を付けると、その大技を出す（満ちているとき）"),
        ("/waza hiden", "", "秘伝の一覧（書を読む・元の形と化けた形の切りかえ・かけら）"),
        ("/waza trial", "[道|stop]", "腕試しを始める／やめる（道の名前を付ける）"),
        ("/isaribi", "", "釣り：次にやること・灯魚図鑑・釣り場帳・鱗とり場・釣り具"),
        ("/isaribi dex", "", "灯魚図鑑"),
        ("/waza top", "", "番付"),
        ("/waza kata", "", "得意な道を選ぶ：極めたい道を3つ（7日に1回変えられる）"),
        ("/waza craft", "", "携帯作業台", "匠"),
        ("/waza ender", "", "携帯エンダーチェスト", "匠"),
        ("/waza bag", "", "背負い籠（自分だけの入れ物）", "匠"),
        ("/waza sort", "", "持ち物を整頓", "匠"),
        ("/waza stash", "", "まとめ入れ（同じ物が入った近くの箱へ）", "匠"),
        ("/waza bottle", "", "経験の瓶詰め", "術"),
        ("/waza mark", "", "しるべ（印への方角と距離）", "旅"),
        ("/waza mark clear", "", "しるべを消す", "旅"),
    ]),
    ("紋", "#F2B544", "紋", "Himon", "<span class=\"kbd\">/mon</span> は <span class=\"kbd\">/himon</span> でも同じ。", [
        ("/himon", "", "紋書を引く画面を開く（5つの段から、経験値で引く）"),
        ("/himon engrave", "", "道具に紋を刻む・外す画面を開く"),
        ("/himon book", "", "紋の図鑑（見つけた紋と回数）"),
        ("/himon kari", "", "旅立ちの紋（はじめに1つ選ぶ・よい道具へ移す）"),
    ]),
    ("市", "#F0C35A", "市場", "Ichiba", "操作はすべて画面で。<span class=\"kbd\">/market</span> は <span class=\"kbd\">/ichiba</span> でも同じ。", [
        ("/ichiba", "", "市場を開く（買う・売る・頼む・財布・受け取り箱・店・店の名前）"),
        ("/ichiba wallet", "", "財布（残高・最近の動き・人に渡す）"),
        ("/ichiba shop", "", "灯銭の店（よそおい・札の枠・福引き）"),
        ("/zeni", "", "灯銭の残高と最近の動きをチャットに"),
    ]),
    ("店", "#F5A04A", "店", "Akinai", "品を作る・売る・決めごとは、すべて画面で。", [
        ("/mise", "", "店の入口：店をさがす・自分の店の帳場・店を増やす（1人3軒まで）"),
        ("/mise sozai", "", "素材の図鑑：起きることからさがす・いまの仕込み・どこで買えるか"),
        ("/mise go", "<店の名前>", "その店までの矢印と距離を出す（<span class=\"kbd\">/mise stop</span> でやめる）"),
        ("/mise choba", "", "帳場を開く（店の中ならその店、外なら選ぶ）。「店の場所」から、店の名前も変えられる（1日1回）"),
    ]),
    ("遊", "#FFB347", "遊び場", "Moyooshi", "みんなが作った遊びで遊ぶ・自分で作る。", [
        ("/asobu", "", "遊び場を開く：遊びに行く・作る・つくる続き"),
        ("/asobu leave", "", "挑戦をやめる"),
        ("/moyo", "", "催し：日時を決めて人を集める会"),
    ]),
    ("守", "#6FD39A", "整地とお休み", "Hiritsu", "くわしくは<a href=\"rules.html#seichi\">きまり</a>へ。", [
        ("/seichi", "", "打ってから、しゃがんで見たい所に目を止めると、片づけてよい物か色で見える（もう一度でしまう）"),
        ("/seichi", "kimari", "整地の決まりを、ゲームの中で読む"),
        ("/oyasumi", "<日数>", "お休み届（180日まで）。そのあいだ、あなたの建物は整地されません"),
        ("/oyasumi owari", "", "お休み届を取り消す"),
    ]),
    ("祭", "#C79BFF", "夜祭", "Yomatsuri", "何もしなければ参加です。", [
        ("/yomatsuri", "", "夜祭の画面：今週の3つの遊び・参加と不参加・祭の点と順位・遊びの図鑑・自分の参加回数（<span class=\"kbd\">/matsuri</span> でも同じ）"),
        ("/yomatsuri out", "", "今回は参加しない"),
        ("/yomatsuri visit", "[plaza|iro|sora|yuka|toro|tsuri|dawn|kitsune]", "夜祭のないときに、祭の町と遊びの場を見学する。もう一度打つと戻る。はじめの道「夜祭」も、見学で越えられる"),
        ("/yomatsuri in", "", "やっぱり参加する（始まったあとでも、次の遊びから加われる）"),
    ]),
    ("夜", "#9C8CFF", "長い夜", "Tokoyo", "", [
        ("/tokoyo", "", "いまが昼か夜か、夜明けまでの時間、夜の敵の強さ（<span class=\"kbd\">/yoru</span> でも同じ）"),
        ("/tanebi", "", "夜の種火：今夜のようす・残り火・名残の地・暁の札・知らせの切りかえ"),
        ("/tanebi oku", "", "持っている種火を、その場に置く"),
        ("/tanebi na", "<名前>", "はじめて火を還した地に、名を付ける（1回だけ）"),
    ]),    ("暦", "#F2B544", "今週のこと", "Higoyomi", "ふだんの遊び（務め・日課・週課・釣りの注文・灯喰い・夜祭・実績）が、そのまま「週の点」になります。週（月曜0時から）は150点まで、季（3か月）の終わりに点で称号。はじめての人は「はじめの道」（5段）、先輩は「新人の手助け」、週に1つの「腕比べ」、みんなでためる「みんなの目標」。<span class=\"kbd\">/menu</span> の「今週のこと」からも。<span class=\"kbd\">/koyomi</span> でも同じ。", [
        ("/higoyomi", "", "今週のことの画面：はじめの道・今週と今季の点・腕比べ・みんなの目標（奉納）・季の称号。統合版はフォーム"),
    ]),
    ("釜", "#C79BFF", "大釜", "Ookama", "火の上の水入り大釜で、薬と、効果のついた矢をまとめて作ります。素材の数は醸造台・作業台と同じ。", [
        ("/ookama", "", "大釜を見ながら打つと、作る画面。ほかの所で打つと、使い方が出る（統合版はフォーム）"),
    ]),
    ("資源", "#6FD39A", "資源ワールド", "Shigen", "敵のいない、毎週まっさらになる土地。1日30分から（ふだんの世界で遊ぶと90分まで）。メニューの「行き先」からも。", [
        ("/shigen", "", "資源ワールドの画面：のこりの時間・行く・戻る（統合版はフォーム）"),
        ("/shigen iku", "", "新しい場所へ行く"),
        ("/shigen mae", "", "今週、最後にいた所へ行く"),
        ("/shigen modoru", "", "入る前の場所へ戻る"),
    ]),
    ("季", "#FF8A6B", "季節の催し", "Kisetsu", "正月など、季節の節目に開く催し。毎日の贈り物・おみくじ・合言葉のほうび。メニューの「行き先」からも。", [
        ("/kisetsu", "", "季節の催しの画面：贈り物・おみくじ・合言葉・催しの音と光の切りかえ（統合版はフォーム）"),
        ("/kane", "", "年越しの前（12月31日 23:50から）に、除夜の鐘をつく。鐘のブロックを押してもよい"),
        ("/negai", "<一言>", "年越しに空へのぼる、願い灯籠を書く（12月31日 12:00から・24文字まで）"),
        ("/aikotoba", "<合言葉>", "お知らせで見つけた合言葉を入れて、ほうびを受け取る（1人1回）"),
    ]),
    ("ブロック倉庫", "#D9B26A", "ブロック倉庫", "Tawara", "整地のブロック（丸石・土・砂利・砂など）と木材（原木・板材）、色つきのブロック（テラコッタ・コンクリート・羊毛・色付きガラス）、草ブロック・氷・黒曜石などをしまう、自分だけの蔵。何もしなくても動きます：同じブロックは1山だけ持ち歩き、のこりは自動でブロック倉庫へ。置いて手が空になると、ブロック倉庫から1山補充。倒れても中身はなくなりません。<span class=\"kbd\">/menu</span> の「ブロック倉庫」からも開けます。<span class=\"kbd\">/tw</span> でも同じ。", [
        ("/tawara", "", "ブロック倉庫の画面：押すと出す・下の持ち物を押すとしまう・切りかえ。統合版はフォーム"),
        ("/tawara in", "[all]", "持ち物のブロックをまとめてブロック倉庫へ（1山ずつ残す。all でぜんぶ）"),
        ("/tawara out", "<ブロック> [数|all]", "ブロック倉庫から出す（はじめは1山＝64個。all で入りきるだけ）"),
        ("/tawara auto", "[on|off]", "自動でしまう（はじめはオン）"),
        ("/tawara refill", "[on|off]", "置いて手が空になったら補充（はじめはオン）"),
    ]),
    ("賭", "#D98CFF", "カジノ", "Casino", "コインで遊ぶ。<b>コインは遊び専用</b>で、灯銭とは交換できず、人にも渡せません。毎日 100 枚と、ふだんの遊びで1日 300 枚まで入ります。はじめの道をすべて越えると開きます。遊ぶのは<b>カジノの会場</b>で、台を右クリック（統合版はタップ）するだけ。会場はカジノ専用の世界にあり、入口から順に、大輪の賭けの札→まん中に大輪→奥に灯魚レースの水路。両わきにスロット、入口の壁に福引きと景品所。遊び方と配当は、台の上の光る絵の看板に。会場は運営のほかはこわせません。Java 版も統合版も同じに見えて、同じに遊べます。", [
        ("スロット", "", "台を右クリックで回す（1回 10・100・1000 の台）。<b>赤い印のある、まん中の段</b>で、左から2つ・3つそろうと当たり。2つそろうと「リーチ」で最後の絵がゆっくり。灯籠が3つで積み立てがまるごと。回すとメーターがたまり、満ちるか、まれに「灯り時間」（8回無料で、ほとんど当たる）"),
        ("大輪", "", "みんなで回す光る輪。赤・青（×2.2）・緑（×7.5）・金（×22）の色ブロックを右クリックで100、しゃがんで1000。最初の賭けから20秒で回る"),
        ("灯魚レース", "", "4匹の灯魚（赤鯛・青鰭・若竹・金鱗）から<b>1着を当てる</b>だけ。会場の奥の水路の手前、色の札を右クリックで100、しゃがんで1000。当たると ×3.7。最初の賭けから20秒で「よーい、ドン」、みんなで同じレースを見て応援。抜きつ抜かれつで、ゴール前にひと呼吸"),
        ("毎日の福引き", "", "1日1回無料。20〜10,000 コイン"),
        ("景品所", "", "灯籠の上限 +1（最大 +20。1万〜8万コイン、5回ごとに上がる）・市場の札の枠 +1・里に奉納・みんなの目標に奉納・ふるまい花火・カジノの称号"),
        ("/casino", "", "カジノ専用の世界の会場へ移動（3秒そのまま・30秒に1回）。会場の中でもう一度打つか、入口の上の絵を右クリックすると、もとの場所へ戻ります。メニューの「カジノの会場へ」でも。<span class=\"kbd\">/casino coin</span> でコインの残り、<span class=\"kbd\">/casino screen</span> で画面"),
        ("/casino asobi", "", "遊技卓（宝箱・けずり札・灯喰い探し・灯籠あげ・塔のぼり・玉おとし・大小）。ひとりずつの画面なので、何人でも同時に"),
    ]),
    ("闘", "#FF6B6B", "ボス", "Boss", "章ごとのボスを<b>順番に</b>倒す。章の最後は「章の主」（ボスのボス）、すべての章のあとに最後のボス。森・地の底・海・ネザー・果ての5章に5体ずつ。すべての章の主を倒すと<b>「深淵」</b>へ：3体だけ、1体1体がボスのボス。その先に第7章「夜」の主「夜そのもの」、第8章「夜明けの境」の6体、そして本当の最後のボス<b>「永夜の主」</b>（制限60分・姿を4回変える）。強いボスは<b>必殺技</b>を使う（緑の輪に逃げこむか、ためている間に攻めて止める）。章が進むほど強く、落とす品もよくなる（緑→青→紫→橙→赤→深淵→夜→暁→永夜）。戦うのは専用の闘技場で、<b>倒れても持ち物は落ちません</b>。技はかならず予告（赤い輪・青い印・光るなど）が出るので、見てよけるのがこつ。1日5回まで（カジノのコイン300枚で1回ふやせる）。倒すとコイン（はじめては3倍）と、<b>そのボスだけの品</b>：素材はかならず落ち（集めて交換所で品と交換できる）、固有の品は 10%（章の主 6%・最後 3%）、1% で称号。一度倒したボスは<b>むずかしい</b>でも挑め、品が2倍落ちて、持ち主だけに効く★つきの品も出る。図鑑で落とすものと確率が見える。はじめの道を3段越えると開きます。<span class=\"kbd\">/menu</span> の「ボス」からも。", [
        ("/boss", "", "ボスの画面：章ごとのボス・自分の記録・いちばん速い記録。ひとりで挑む／組で挑む（近くの人を誘う・4人まで）。統合版はフォーム"),
        ("/boss join", "<名前>", "誘われた組に加わる（Java 版はチャットの［加わる］を押しても）"),
        ("/boss start", "", "組の呼びかけをした人が、待たずに始める"),
        ("/boss leave", "", "組から抜ける・戦いをやめて戻る（その回は使ったことになります）"),
    ]),
    ("直", "#D98CFF", "灯し直し", "Naoshi", "やり込んだ人の転生。10の道のうち5つを Lv50 にすると開く。育てたものを<b>熾</b>にかえ、<b>灯宝</b>を手に入れる", [
        ("/naoshi", "", "灯し直しの画面：見積もり（消えるもの・もらえる熾）・灯し直す（2回押す）・灯宝を手に入れる／磨く・受け取り直す。統合版はフォーム"),
        ("渡り羅針", "", "灯宝。右クリックで行き先（名前つき灯籠・家・里・はじまりの場所・最後に倒れた場所）を選び、3秒で渡る"),
    ]),
]


# ───────────────────────── トップ ─────────────────────────
# ───────────────────────── 予告（data/teaser.json の enabled で出し入れ） ─────────────────────────
def teaser():
    """トップの予告の枠。data/teaser.json がない・enabled が false なら何も出さない（すぐ外せるように）。"""
    import json as _json
    f = pathlib.Path(__file__).parent / "data" / "teaser.json"
    if not f.exists():
        return ""
    t = _json.loads(f.read_text(encoding="utf-8"))
    if not t.get("enabled"):
        return ""
    def nw(x):
        # [[ことば]] は途中で改行しない（「よそ／おい」のように語の途中で切れないように）
        return _re0.sub(r"\[\[(.+?)\]\]", r'<span class="nw">\1</span>', x or "")
    t = {k: nw(v) if isinstance(v, str) and k not in ("image", "alt", "until") else v for k, v in t.items()}
    pts = "".join(f'<li><b>{nw(a)}</b><span>{nw(b)}</span></li>' for a, b in t.get("points", []))
    return f'''
<section class="stratum s-dusk teaser" id="teaser" aria-label="{t.get("label", "予告")}"{f' data-until="{t["until"]}"' if t.get("until") else ""}>
  <div class="edge"></div>
  <div class="wrap teaser-in">
    <figure class="teaser-art"><img src="{t["image"]}" alt="{t.get("alt", "")}" width="1600" height="900" loading="lazy" decoding="async"></figure>
    <div class="teaser-text">
      <p class="teaser-kicker"><span>{t.get("label", "予告")}</span>{t.get("when", "")}</p>
      <h2 class="disp h2">{t["title"]}</h2>
      <p class="lead">{t.get("lead", "")}</p>
      <ul class="teaser-pts">{pts}</ul>
      {f'<div class="btns" style="margin-top:20px"><a href="{t["link"][0]}" class="pbtn">{t["link"][1]}</a></div>' if t.get("link") else ""}
      <p class="teaser-note mu">{t.get("note", "")}</p>
    </div>
  </div>
</section>
{'<script>(function(){var e=document.getElementById("teaser");if(e&&Date.now()>=Date.parse(e.dataset.until))e.remove()})()</script>' if t.get("until") else ""}
'''


# "draft": true の版は下書き（サイトにも出さず、ボットも Discord へ送らない）
PATCHES = [x for x in __import__("json").loads((pathlib.Path(__file__).parent / "data" / "patches.json").read_text(encoding="utf-8")) if not x.get("draft")]


def news_band():
    import html as _h
    _E = _h.escape
    x = PATCHES[0]
    links = [("start.html", "はじめての方へ"), ("guide.html", "遊び方"), ("words.html", "ことばの辞典"), ("commands.html", "コマンド一覧"), ("wiki.html", "Wiki"), ("satos.html", "里の一覧")]
    return f'''<section class="nb"><div class="wrap nb-in"><a class="nb-new" href="patch.html"><span class="nb-k">更新</span><b class="dot">{_E(x["ver"])}</b><span class="nb-t">{_E(x["title"])}</span><time class="dot">{_E(x["date"])}</time><span class="nb-go">パッチノート →</span></a>
<nav class="nb-links" aria-label="よく使うページ">{"".join(f'<a href="{u}">{t}</a>' for u, t in links)}</nav></div></section>'''


# ───────────────────────── 灯原だけのもの（トップ：自作であること・くらべる） ─────────────────────────
# トップの数（プラグインの数・ボスの数・夜祭の競技の数）。作業場のリポジトリ（src/）で変わったら、ここを直す
PLUGINS = 21
BOSSES = 47
MATSURI = 5


def islet():
    """遊び方のリンクを支える、小さな浮島。色は章のものを継承。"""
    return '''<svg class="islet" viewBox="0 0 100 60" aria-hidden="true" fill="currentColor">
      <path fill="#14192f" d="M2 21 50 1l48 20v11l-10 4v5l-15 6v-4L54 53v6l-15-6v-7l-21-8v4L2 35z"/>
      <path opacity=".25" d="M2 21l48 19v12l-12-5v-4l-17-6v4L2 34z"/>
      <path opacity=".12" d="M50 40l48-19v12L78 41v-4L50 50z"/>
      <path opacity=".42" d="M2 21 50 1l48 20-48 20z"/>
      <path opacity=".5" d="M2 21l48 19 48-19v3L50 44 2 24z"/>
      <path fill="#101526" opacity=".55" d="M18 21 50 8l32 13-32 13z"/>
      <path d="M11 19h5v5h-5zm66 10h4v4h-4zm-47 7h3v3h-3zm30 12h3v3h-3z"/>
    </svg>'''


def lantern_recipe():
    return craft([None, ("アメジスト", "#A57BE8"), None, ("金", "#F7D84A"), ("ランタン", "#F2B544"), ("金", "#F7D84A"), None, ("アメジスト", "#A57BE8"), None])


def island_art(key, cls):
    if key == "lantern":
        return f'<img class="{cls}" src="assets/first-light.svg?v={_ART_V}" width="280" height="210" alt="">'
    return f'<svg class="{cls}" viewBox="0 0 280 210" aria-hidden="true"><use href="assets/chapter-art.svg?v={_ART_V}#{key}"/></svg>'


def discovery(hw, hm):
    paths = len(hw["paths"])
    nodes = sum(len(p["nodes"]) for p in hw["paths"])
    fish = len(hw["fish"])
    emaki = len(AK["emaki"])
    marks = len(hm["defs"])

    def heading(title, note, keys):
        scene = "".join(island_art(key, "trail-art") for key in keys)
        return f'''<summary><span><strong>{title}</strong><small>{note}</small></span>
          <span class="trail" aria-hidden="true">{scene}</span></summary>'''

    # 最初に見える数字は、図鑑やWikiと同じデータを使う。
    stats = [
        ("akashi", "#ffcd68", AK_COUNT, "個", "実績", f"{emaki}の絵巻をそろえて、称号や灯りの色を手に入れよう。", "akashi.html"),
        ("fish", "#71efe0", fish, "種", "灯魚", "水辺と時間で出会える魚が変わる。次の一匹を図鑑で探そう。", "wiki-hiuo.html"),
        ("boss", "#ff8b93", BOSSES, "体", "ボス", "森から深淵へ。ひとりでも、仲間と4人でも挑める。", "guide-boss.html"),
        ("hiwaza", "#8fc8ff", nodes, "種類", "技", f"掘る、釣る、育てる。いつもの遊びが{paths}の道に枝分かれ。", "wiki.html"),
        ("himon", "#ffb477", marks, "種", "紋", "道具に紋を刻む。自分の遊び方に合う効果を見つけよう。", "himon.html"),
        ("night", "#c5afff", MATSURI, "種目", "夜祭", "毎週土曜21時。人数がそろったら、3種目の合計点で腕比べ。", "events.html"),
    ]
    numbers = "".join(f'''<a href="{url}" style="--glint:{color}">
      {island_art(key, "stat-art")}<b>{title}</b><strong>{n}<small>{unit}</small></strong><span>{text}</span></a>'''
                      for key, color, n, unit, title, text, url in stats)

    # 「ほかのサーバー」は実装例として示し、一律の仕様と受け取られないようにする。
    rows = [
        ("夜を越す", "ベッドで朝を迎える", "一部の人が眠ると朝になる", "guide-night", "24分続く夜", "眠っても朝は来ない。7夜に一度は月が赤く染まる。"),
        ("家を守る", "壁を築き、松明を置く", "区画を指定して保護する", "guide-lantern", "灯籠1基で半径10ブロック", "ふつうの敵を寄せつけない。灯籠を狙う「灯喰い」にはご用心。"),
        ("旅をする", "道を作り、馬や船で進む", "コマンドで拠点へ戻る", "guide-more", "灯籠をつなぐと光の道に", "道の上では足が速くなる。名前をつけた灯籠には「灯渡り」で移動。"),
        ("強くなる", "道具を作り、付呪する", "職業のレベルを上げる", "guide-hiwaza", "好きな遊びが技になる", "釣りが好きなら、釣るほど釣りの道が育つ。灯りの中で気力をためよう。"),
        ("売買する", "村人と交易する", "サーバーの店で換金する", "guide-ichiba", "稼いだ灯銭を市場へ", "日々の務めで灯銭をためて仲間から品を買う。自分でも出品できる。"),
        ("暮らす", "友達と家を建てる", "共有の土地に町を作る", "guide-sato", "仲間3人で里を開く", "大工や灯守など、5つの職で支え合う。朱月の夜は里を一緒に守ろう。"),
        ("冒険する", "要塞や古代都市を探す", "専用の冒険マップを巡る", "guide-deep", "潜るたびに変わる深層", "持ち物は入口で預ける。拾った品で、今度は何層まで行ける？"),
        ("ボスに挑む", "ドラゴンやウィザーと戦う", "イベントのボスに挑む", "guide-boss", "最後の相手は「永夜の主」", "技の予告を見て、仲間とよける。倒すたびに次の相手が待っている。"),
    ]
    comparison = "".join(f'''<tr><th scope="row">{scene}</th><td data-label="バニラ">{plain}</td>
      <td data-label="ほかの例">{other}</td><td><a href="{url}.html"><b>{title}</b>{text}</a></td></tr>'''
                         for scene, plain, other, url, title, text in rows)

    devices = [("java", "pc", "#94caff", "Java版", "パソコン"), ("mob", "phone", "#ffafca", "統合版", "スマホ・タブレット"),
               ("win", "pc", "#88e4cd", "統合版", "Windows"), ("con", "pad", "#d4b8ff", "統合版", "Switch・PS・Xbox")]
    links = "".join(f'<a href="start.html#{key}">{ic(symbol, color, 28)}<span><small>{edition}</small><b>{device}</b></span></a>'
                    for key, symbol, color, edition, device in devices)
    play = [("musubi", "友達と合流", "組を作って、一緒に冒険へ"), ("sato", "里づくり", "仲間と灯籠をつないで土地を広げる"),
            ("fish", "釣り比べ", "今週の大物番付に挑戦"), ("ichiba", "市場で取引", "自分の品に値段をつけて出品"),
            ("boss", "ボス戦", "最大4人で力を合わせる"), ("casino", "カジノ", "大輪や灯魚レースで遊ぶ")]
    shared = "".join(f'<a href="guide-{key}.html">{island_art(key, "play-art")}<span><b>{name}</b>{text}</span></a>'
                     for key, name, text in play)
    return f'''
    <details class="og-detail discover" id="numbers" style="--glint:#ffb059">
      {heading("数字で見る灯原", f"灯魚{fish}種、実績{AK_COUNT}個。次は何を集める？", ("fish", "akashi", "himon"))}
      <div class="discover-body">
        <div class="stat-grid">{numbers}</div>
        <p>夜の長さは24分。灯籠、技、里、市場をつなぐ仕組みは、灯原のために作った{PLUGINS}個のプラグインで動いています。</p>
      </div>
    </details>
    <details class="og-detail discover" id="compare" style="--glint:#ae9aff">
      {heading("バニラやほかのサーバーとの違い", "24分続く夜。最初の備えは、ベッドよりも灯籠。", ("night", "lantern", "higui"))}
      <div class="discover-body">
        <table class="compare-grid">
          <caption>バニラは追加の仕組みがないマイクラです。ほかのサーバーは遊び方の一例で、設定はサーバーごとに異なります。</caption>
          <thead><tr><th scope="col">場面</th><th scope="col">バニラ</th><th scope="col">ほかの例</th><th scope="col">灯原</th></tr></thead>
          <tbody>{comparison}</tbody>
        </table>
        <p><b>技も、武器も、灯銭も、現金では買えません。</b>　<a href="support.html">支援でできること</a>　<a href="rules.html#help">困ったときの相談・通報</a></p>
      </div>
    </details>
    <details class="og-detail discover" id="crossplay" style="--glint:#73dfc0">
      {heading("Java版と統合版でできること", "パソコンでもスマホでも、友達と同じ里で暮らせます。", ("musubi", "sato", "ichiba"))}
      <div class="discover-body">
        <h3>どちらの版でも、一緒に遊べる。</h3>
        <p>Java版はリソースパックの有無にかかわらず参加できます。統合版は画面のボタンを選ぶだけ。技や紋、実績、夜祭も共通です。</p>
        <div class="shared-play">{shared}</div>
        <h3>遊ぶ機種を選んで、入り方を見る</h3>
        <nav class="device-links" aria-label="機種別の参加手順">{links}</nav>
        <p>接続先は共通の <b>{ADDR}</b>。統合版のポートは <b>5156</b> です。ゲーム機は接続手順が異なります。<a href="start.html#trouble">接続できないとき</a></p>
      </div>
    </details>'''


def original():
    """トップの「ぜんぶ自作」欄。数字は data/*.json から（プラグインを変えると build で追従する）。"""
    import json as _j
    d = pathlib.Path(__file__).parent / "data"
    hw = _j.loads((d / "hiwaza.json").read_text(encoding="utf-8"))
    hm = _j.loads((d / "himon.json").read_text(encoding="utf-8"))
    # つながりの図：まん中の灯籠から、6つの遊びへ光の道
    import math
    hubs = [("moon", "夜", "#9C8CFF"), ("star", "技", "#5AAAFF"), ("house", "里", "#86C96F"), ("coin", "市", "#F2B544"), ("fish", "釣り", "#5AC8E0"), ("sword", "ボス", "#E0453A")]
    guide_ids = ["night", "hiwaza", "sato", "ichiba", "fish", "boss"]
    lines, dots = [], []
    for i, (icn, name, c) in enumerate(hubs):
        a = -math.pi / 2 + i * math.pi / 3
        x, y = 300 + 210 * math.cos(a), 210 + 160 * math.sin(a)
        lines.append(f'<line x1="300" y1="210" x2="{x:.0f}" y2="{y:.0f}" style="--c:{c};--d:{i * 120}ms"/>')
        dots.append(f'<a href="guide-{guide_ids[i]}.html" class="og-node" style="left:{x / 6:.2f}%;top:{y / 4.2:.2f}%;--c:{c};--d:{80 + i * 50}ms"><span class="og-ic">{islet()}{ic(icn, c, 30)}</span><b class="disp">{name}</b></a>')
    return f'''
<section class="stratum s-rock og" id="original" aria-label="灯原だけのもの">
  <div class="og-glow" aria-hidden="true"></div>
  <div class="wrap">
    <div class="og-intro">
      <div class="og-copy">
        <p class="og-kick dot rv">灯原だけの遊び</p>
        <h2 class="disp og-h2 rv">すべては、<br>ひとつの灯りから。</h2>
        <p class="lead rv">灯りの中で技を育て、光の道を通って里へ。<br>釣った灯魚を、里の市で売る。</p>
        <p class="lead rv"><b>{PLUGINS}個の自作プラグイン</b>が、ひとつの世界でつながっています。</p>
        <a class="og-guide" href="guide.html">全18章の遊び方を見る <span aria-hidden="true">→</span></a>
      </div>
    <nav class="og-web rv" aria-label="遊び方を選ぶ">
      <svg viewBox="0 0 600 420" preserveAspectRatio="none" class="og-lines" aria-hidden="true">{"".join(lines)}</svg>
      <a class="og-core" href="guide-lantern.html"><span class="og-ic">{islet()}{ic("lantern", "#F2B544", 64)}</span><b class="disp">灯籠</b></a>
      {"".join(dots)}
    </nav>
    </div>
    {discovery(hw, hm)}
  </div>
</section>'''



index = f'''<div class="hero hero-top" style="min-height:min(900px,100svh)">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div><div class="moon" aria-hidden="true"></div>
  <div class="wrap hero-body" id="content">
    <div class="hero-news">
      <a href="#season" class="chip"><i></i><span>シーズン1「灯ノ海」</span><b data-season-short>{"開催中" if _SEASON_LIVE else "11月7日（土）18:00 開幕"}</b></a>
      <a href="patch.html" class="chip chip-up"><span>更新 {PATCHES[0]["ver"]}</span><b>{PATCHES[0]["title"]}</b></a>
    </div>
    <h1 class="disp h1"><span class="hero-light">灯り</span>をつないで、<br>夜の果てまで。</h1>
    <p class="lead lead-hero">夜が24分つづく、マインクラフトの世界。<br>灯籠を置けば安全に。つなげば、道に。</p>
    <div class="hero-join">
      <div class="hero-meta"><span>Java版・統合版対応</span><span>参加無料</span><span class="online" data-online><i></i>いま <b>0</b> 人が参加中</span></div>
      <div class="hero-links">
        <a href="start.html#join" class="join-now">参加方法を見る <svg aria-hidden="true" viewBox="0 0 20 20"><path d="M2 10h15m-6-6 6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2"/></svg></a>
        <a href="#film" class="watch" data-trailer>予告編を見る <small>1:02</small></a>
      </div>
      {connect_fields()}
    </div>
  </div>
  <div class="scene" data-scene aria-hidden="true"></div>
  <template id="tpl-cast"><span class="who">{fig("hino", True)}</span><span class="who foe">{eater()}</span></template>
</div>
{teaser()}
{original()}

<section class="stratum tex s-soil" id="facts">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">Y=48</p>
    <h2 class="disp h2">夜の歩き方。</h2>
    <div class="vfacts">
      <div class="vfact" style="--c:#9C8CFF">{daynight()}<h3 class="disp">夜が長い。</h3><p>昼4分・夜24分。夜の敵は<b>体力2.5倍・攻撃2倍</b>。</p></div>
      <div class="vfact" style="--c:#F2B544">{lantern_map()}<h3 class="disp">灯りの中は安全。</h3><p>半径10ブロックに敵は入れない。つなぐと道になる。</p></div>
      <div class="vfact" style="--c:#B46CFF"><div class="vfact-art">{eater()}<span class="vfact-lan">{ic("lantern", "#5AAAFF", 56)}</span></div><h3 class="disp">灯喰いが、灯りを消しに来る。</h3><p>守りを破れるのは灯喰い（とボス）だけ。倒すか、あとで灯し直す。</p></div>
    </div>
    {more("くわしく：夜・灯り・灯喰い", "<p>夜の敵は夜を重ねるほど強くなり、7夜に一度は朱月の夜になります。来たばかりでは、まず勝てません。</p><p>灯りの中の人は狙われず、爆発で壊れず、倒れても持ち物を失いません。近くの灯籠どうしは光の道でつながり、その上は足が速くなります。</p><p>喰われた灯籠は青い冷たい火になって、守りも道も途切れます。つながりの多い灯籠ほど、喰われにくくなります。</p>")}
  </div>
</section>

<section class="stratum s-rock" id="film">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">Y=−72</p>
    <h2 class="disp h2">予告編</h2>
    <p class="lead">62秒・音が出ます。</p>
    <div class="film" data-film><video preload="none" playsinline poster="assets/trailer-poster.jpg"><source src="assets/trailer.mp4" type="video/mp4">お使いのブラウザでは動画を再生できません。</video>
      <button type="button" class="film-play" aria-label="予告編を再生する"><i aria-hidden="true"></i><span class="dot">PLAY</span></button></div>
    <p class="film-note mu">再生すると、まわりが暗くなります。Esc か画面の外を押すと戻ります。</p>
  </div>
</section>

<section class="stratum s-deep" id="try">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">Y=24</p>
    <h2 class="disp h2">30秒で、ためしてみる。</h2>
    <p class="lead">マスを押して灯籠を置き、「夜にする」を押してください。灯喰いが来たら、押して倒します。</p>
    <div class="demo" data-demo>
      <div class="pn demo-main">
        <div class="btns" style="margin-bottom:14px"><button type="button" class="pbtn sm" data-night aria-pressed="false">夜にする</button><button type="button" class="gbtn sm" data-reset>最初の配置に戻す</button></div>
        <div class="grid-scroll"><div class="grid"></div></div>
        <div class="legend">
          <span><i style="background:#6FA347"></i>灯りの中</span>
          <span><i style="background:#16241A;border:1px solid #6F7D6A"></i>灯りの外</span>
          <span><i style="background:#F2B544"></i>灯籠</span>
          <span><i style="background:#5AAAFF"></i>喰われた灯籠（押すと灯し直す）</span>
          <span><i style="background:#0B0714;box-shadow:0 0 0 2px #B46CFF"></i>灯喰い（押すと倒す）</span>
        </div>
      </div>
      <div class="demo-side">
        <div class="stat"><span>置いた灯籠</span><b><i data-s="lan" style="font-style:normal">3</i><small> / 10</small></b></div>
        <div class="stat"><span>つながった光の道</span><b><i data-s="road" style="font-style:normal">0</i><small> 本</small></b></div>
        <div class="stat"><span>守った回数</span><b data-s="saved">0</b></div>
        <div class="stat"><span>手に入れたかけら</span><b data-s="shard">0</b></div>
        <p class="demo-msg" data-msg role="status">灯籠が3基置いてあります。マスを押して増やすか、「夜にする」を押してください。</p>
      </div>
    </div>
  </div>
</section>


<section class="stratum s-dusk" id="fest" style="padding-top:72px">
  <div class="edge"></div>
  <div class="garland" data-garland aria-hidden="true"></div>
  <div class="wrap" style="display:flex;flex-wrap:wrap;gap:40px 64px;align-items:flex-end">
    <div style="flex:1 1 440px;min-width:0">
      <p class="depth">次の夜祭</p>
      <h2 class="disp h2" style="margin-bottom:8px"><span data-fest-date>夜祭は毎週土曜 21:00</span></h2>
      <p class="mu" style="margin-bottom:22px" data-fest-lead>21時になると、120秒の募集が始まります。何もしなければ参加です。</p>
      <div data-twin-hide>{cd("fest", "次の夜祭まで")}</div>
    </div>
    <div class="pn" style="flex:1 1 360px;min-width:0">
      <p class="mu" style="font-size:14px;font-weight:700">この日の遊び</p>
      <h3 class="disp" style="margin:6px 0 10px;font-size:32px;line-height:1.3;color:#F6B8CE" data-fest-game>今週の3つの遊び</h3>
      <p style="margin-bottom:22px;font-size:16px" data-fest-desc>遊びを3つ続けて、合計の点で順位。最後は櫓の上で表彰。</p>
      <a href="events.html" class="pbtn sm">夜祭について</a>
    </div>
  </div>
</section>

<section class="stratum s-soil tex" id="season">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">シーズン1</p>
    <h2 class="disp h2" data-season-pre{_PRE_H}>「灯ノ海」は、<span style="white-space:nowrap">11月7日</span>の夜に始まる。</h2>
    <p class="lead" data-season-pre{_PRE_H}>2026年11月7日（土）18時。まっさらな世界に、全員が同じ場所から入ります。</p>
    <h2 class="disp h2" data-season-live{_LIVE_H}>「灯ノ海」は、いま開催中。</h2>
    <p class="lead" data-season-live{_LIVE_H}>2026年11月7日に始まりました。いまから入っても、小さな拠点は灯喰いに狙われないので、落ち着いて始められます。灯籠も3基もらえます。</p>
    <div style="margin-top:28px" data-season-cd>{cd("season", "開幕まで").replace(' data-season-cd', '')}</div>
    <div class="btns" data-season-live{_LIVE_H} style="margin:20px 0 8px"><a href="start.html" class="pbtn">いまから入る</a></div>
    {cards([("gift", "#F29BB8", "開幕の夜の色", "参加した全員に「はじまりの灯」"), ("house", "#9C8CFF", "世界は、このまま続く", "いまのところ、作り直す予定はありません"), ("chest", "#F2B544", "建てたものは残る", "建物・持ち物・灯りの色・記録も、そのまま")])}
  </div>
</section>
<section class="s-stone" style="position:relative">
  <div class="edge"></div>
  <div class="wrap" style="padding-top:96px;padding-bottom:36px">
    <p class="depth">Y=0</p>
    <h2 class="disp h2">もっと知る。</h2>
  </div>
  <div class="wrap" style="padding-bottom:96px">
    {cards([("lantern", "#F2B544", "はじめる", "3分で入れる。機種ごとの入り方", "start.html"),
            ("book", "#5AAAFF", "遊び方", "灯籠・夜・技・里・市など", "guide.html"),
            ("star", "#F29BB8", "夜祭", "毎週土曜21時、遊びを3つ続けて", "events.html"),
            ("shield", "#6FD39A", "きまり", "してはいけないこと・困ったとき", "rules.html"),
            ("chat", "#9C8CFF", "広場", "灯原のいま・意見・案の歩み", "hiroba.html")], cols=5)}
    <a class="sp-band" href="support.html">
      <span class="sp-band-ic" aria-hidden="true">{icon("support.html")}</span>
      <span class="sp-band-t"><b>灯原を、支える。</b><small>寄付は Discord から PayPay で。お礼は名前の印と「支え手の壁」だけ。強さには関わりません。</small></span>
      <span class="gbtn sm">支え方を見る</span>
    </a>
  </div>
</section>

'''

# ───────────────────────── はじめる ─────────────────────────
def join_steps(device):
    java = device == "java"
    if java:
        how = [("マルチプレイを開く", "Java版（26.2）を起動します。"),
               ("「サーバーを追加」を選ぶ", "サーバー名は「灯原」と入力します。"),
               ("アドレスを貼り付ける", "Java版ではポートの入力は不要です。"),
               ("「サーバーに接続」を選ぶ", "最初に灯籠を3基受け取ります。")]
    else:
        how = [("「遊ぶ」から「サーバー」へ", "Microsoft アカウントでサインインします。" if device == "mob" else "Minecraft for Windows を起動します。"),
               ("「サーバーを追加」を選ぶ", "サーバー一覧の一番下にあります。"),
               ("接続先を入力する", "名前は「灯原」。ポートは 19132 から 5156 に変更します。"),
               ("「保存」して「灯原」を選ぶ", "サーバーに接続したら最初の夜の準備へ。")]
    items = "".join(f'<li><b>{title}</b><p>{text}</p></li>' for title, text in how)
    return f'''<div class="join-layout">
      <div class="join-values">
        <h3>ゲームに入力する情報</h3>
        {connect_fields(java)}
        <a href="#trouble">接続できないとき</a>
      </div>
      <ol class="join-steps">{items}</ol>
    </div>'''


start = sub_hero("start.html", "はじめる", "マインクラフトを持っていれば、3分で入れます。登録もお金もいりません。",
                 [("join", "入り方"), ("first", "最初の夜"), ("cmd", "コマンド"), ("faq", "よくある質問")]) + f'''
<section class="stratum tex s-soil" id="join">
  <div class="wrap">
    <p class="depth">手順 1</p>
    <h2 class="disp h2">どの機種で遊ぶ？</h2>
    <div class="tabs" role="tablist" aria-label="機種">
      <button type="button" class="tab" role="tab" id="t-java" aria-controls="p-java" aria-selected="true">{ic("pc", "#92C7FF", 28)}<span>Java版<small>パソコン</small></span></button>
      <button type="button" class="tab" role="tab" id="t-mob" aria-controls="p-mob" aria-selected="false" tabindex="-1">{ic("phone", "#F7BBCE", 28)}<span>スマホ・タブレット<small>統合版</small></span></button>
      <button type="button" class="tab" role="tab" id="t-win" aria-controls="p-win" aria-selected="false" tabindex="-1">{ic("pc", "#88E4CD", 28)}<span>Windows<small>統合版</small></span></button>
      <button type="button" class="tab" role="tab" id="t-con" aria-controls="p-con" aria-selected="false" tabindex="-1">{ic("pad", "#D4B8FF", 28)}<span>ゲーム機<small>Switch・PS・Xbox</small></span></button>
    </div>
    <p class="mu dev-note" data-device-note hidden>お使いの端末に合わせて選択しました。</p>
    <div class="tabpanel" role="tabpanel" id="p-java" aria-labelledby="t-java">{join_steps("java")}</div>
    <div class="tabpanel" role="tabpanel" id="p-mob" aria-labelledby="t-mob" hidden>{join_steps("mob")}</div>
    <div class="tabpanel" role="tabpanel" id="p-win" aria-labelledby="t-win" hidden>{join_steps("win")}</div>
    <div class="tabpanel" role="tabpanel" id="p-con" aria-labelledby="t-con" hidden>
      {connect_fields()}
      <p class="note warn"><b>ゲーム機は、ひと手間かかります。</b>本体の「DNS」を変えて入ります（いつでも戻せます）。保護者の方といっしょに。</p>
      {steps([("pad", "#B46CFF", "本体の DNS を手動に", "下の数字を入れる"), ("star", "#F2B544", "特集サーバーを1つ選ぶ", "BedrockConnect の画面が開く"), ("pin", "#F2B544", "「Connect to a Server」", f"<span class=\"kbd\">{ADDR}</span>・<span class=\"kbd\">5156</span>")])}
      <div class="vdns">
        <div style="--c:#E0453A"><b>Switch・Xbox</b><span>優先 <span class="kbd">104.238.130.180</span></span><span>代替 <span class="kbd">8.8.8.8</span></span></div>
        <div style="--c:#5AAAFF"><b>PlayStation</b><span>プライマリー <span class="kbd">45.55.68.52</span></span><span>セカンダリー <span class="kbd">8.8.8.8</span></span></div>
      </div>
      {more("DNS の設定の場所", "<p><b>Switch</b>：設定 → インターネット → インターネット設定 → 使っているネットワーク → 設定の変更 → DNS設定</p><p><b>PS5</b>：設定 → ネットワーク → 設定 → インターネット接続を設定する → 詳細設定</p><p><b>Xbox</b>：設定 → 全般 → ネットワーク設定 → 詳細設定 → DNS 設定</p><p>BedrockConnect の画面が開かないときは、本体を再起動してもう一度。「Add to server list」にチェックを入れておくと、次からは一覧から選ぶだけです。</p>")}
      <p class="mu" style="margin-top:12px;font-size:14px">オンラインの加入（Switch Online・PS Plus・Game Pass）が要ります。</p>
      <div class="btns" style="margin-top:20px"><a href="{DISCORD}" class="pbtn dbtn" target="_blank" rel="noopener">{DISCORD_USE}Discord で1つずつ見る</a></div>
    </div>
    <p class="note" id="trouble"><b>入れないときは</b>アドレスの打ちまちがいか、バージョンが古いかがほとんど。統合版はポート <span class="kbd">5156</span> も確かめて。それでもだめなら Discord へ。</p>
  </div>
</section>

<section class="stratum s-stone" id="first">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">手順 2</p>
    <h2 class="disp h2">最初の夜を、越える。</h2>
    <p class="lead">夜の敵には、まだ勝てません。最初は<b>灯りをともす</b>ことから。</p>
    {timeline([("0分", "lantern", "#F2B544", "灯籠3基と最初の道具をもらう", "石の道具・パン・松明・ベッド"),
               ("0分", "people", "#6FD39A", "はじめの支度で3つ選ぶ", "遊び方・好きなこと・やりたいこと。あなたに合わせて変わる"),
               ("1分", "star", "#7FD3FF", "旅立ちの紋を1つ選ぶ", "弱い紋つきの道具がもらえる・育つと本物に"),
               ("1分", "shield", "#6FD39A", "1基目を置く", "半径10が安全になる"),
               ("3分", "path", "#FFD98A", "16ブロック以内に2基目", "光の道でつながり、足が速く"),
               ("5分", "book", "#5AAAFF", "<span class=\"kbd\">/menu</span> を開く", "すべての画面はここから"),
               ("夜", "moon", "#9C8CFF", "灯りの中で過ごす", "はじめの5時間は「新人の夜」で敵が弱め"),
               ("いつでも", "link", "#8EA2FF", "Discord とつなぐ", "はじめての <span class=\"kbd\">/link</span> で灯籠5基"),
               ("慣れたら", "people", "#F29BB8", "人の灯りとつなぐ", "5基で「二ノ灯」")])}
    {more("くわしく：最初の夜にやること", "<p><b>灯籠</b>は作業台で作れます（アメジストの欠片2・金インゴット2・ランタン1）。灯りの中は敵が入れず、爆発で壊れず、倒れても持ち物を失いません。最初の1基は無料です。</p><p><b>メニュー</b>は持ち物の「メニューの品」を右クリックしても開きます。灯籠の画面（<span class=\"kbd\">/tomoshibi</span>）の「はじめの一歩」を1つ達成するたびに、灯籠を2基もらえます。</p><p>灯りの外に出ると、画面の下に「闇の中」と、いちばん近い灯りの方角が出ます。</p><p><span class=\"kbd\">/akashi</span> で灯原だけの進捗「実績」、<span class=\"kbd\">/waza</span> で技を育てる「技」と毎日3つの「今日の務め」が開きます。</p><p>Discord とつなぐと、手紙や夜祭の通知が届き、寄付・カード・番付などが使えるようになります。</p>")}
    <p class="note cold"><b>来たばかりの人は守られています。</b>はじめの24時間は、灯喰いが来ません。名前の前の <b style="color:#55FF55">初</b> は来たばかりの印です（5時間で消えます）。</p>
    <p style="margin-top:24px"><a href="playstyle.html" class="gbtn">だれと遊ぶかで選ぶ：みんなで・身内で・ひとりで</a></p>
  </div>
</section>

<section class="stratum s-deep" id="cmd">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">早見表</p>
    <h2 class="disp h2">おぼえるコマンドは、ひとつ。</h2>
    <p class="lead"><span class="kbd">/menu</span> でメニューが開き、あとは押すだけ。</p>
    <div class="vbig-cmd">{ic("book", "#F2B544", 56)}<span class="kbd">/menu</span><span class="mu">灯籠・技・紋・実績・里・仲間の、すべての画面へ</span></div>
    {cards([("lantern", "#F2B544", "<span class=\"kbd\">/tomoshibi</span>", "灯籠と加護"), ("sword", "#5AAAFF", "<span class=\"kbd\">/waza</span>", "技・今日の務め"), ("trophy", "#F29BB8", "<span class=\"kbd\">/akashi</span>", "実績"),
            ("house", "#E9824A", "<span class=\"kbd\">/sato</span>", "里"), ("moon", "#9C8CFF", "<span class=\"kbd\">/tokoyo</span>", "夜明けまでの時間"), ("star", "#F29BB8", "<span class=\"kbd\">/yomatsuri</span>", "次の夜祭"),
            ("link", "#8EA2FF", "<span class=\"kbd\">/link</span>", "Discord とつなぐ"), ("eye", "#BFC9DB", "<span class=\"kbd\">/hud</span>", "上と下の表示を切りかえ")], cols=4, cls="row")}
    <p style="margin-top:24px"><a href="commands.html" class="gbtn">すべてのコマンドを見る（{sum(len(g[5]) for g in _CMDS)}）</a> <a href="words.html" class="gbtn">ことばの辞典</a></p>
  </div>
</section>

<section class="stratum s-rock" id="faq">
  <div class="edge"></div>
  <div class="wrap narrow">
    <p class="depth">よくある質問</p>
    <h2 class="disp h2">入る前に、気になること。</h2>
    <div class="faq">
      <details><summary>お金はかかりますか</summary><p>かかりません。参加は無料で、強さを買う仕組みもありません。灯りの色や名前の横の印は、遊んで手に入れる見た目だけのものです。</p></details>
      <details><summary>Java版と統合版で、いっしょに遊べますか</summary><p>遊べます。PCの人も、スマホやSwitchの人も、同じ世界に入ります。</p></details>
      <details><summary>ひとりでも遊べますか</summary><p>遊べます。ただ、この世界は灯りをつなぐほど楽になるように作ってあります。だれかの光の道のそばに灯籠を置くだけで、もう「いっしょに遊んでいる」ことになります。ひとりで遊ぶコツは<a href="playstyle.html#solo">遊び方を選ぶ</a>にまとめています。</p></details>
      <details><summary>いない間に、こわされませんか</summary><p>ほかの人の灯籠は壊せません。灯喰いが狙うのは、近くに人がいる灯籠だけなので、留守の間に灯りが消されることもありません。建物をこわされたときは、きまりのページの手順で知らせてください。</p></details>
      <details><summary>ランタンを置いたのに、灯りになりません</summary><p>灯籠のつながりにつながるのは、光る「灯籠」だけです。ふつうのランタンは飾りになります。灯籠は作業台で、真ん中にランタン、上下にアメジストの欠片、左右に金インゴットを置くと作れます（<span class="kbd">/tomoshibi recipe</span>）。灯籠を壊すと、灯籠のまま戻ります。</p></details>
      <details><summary>夜の敵が強すぎます</summary><p>そのとおりで、最初は勝てないように作ってあります。灯りの中にいれば襲われません。敵は灯りに入れず、外から狙うこともできません。敵や灯喰いが落とす「かけら」を集めて加護を解放していくと、少しずつ戦えるようになります。</p></details>
      <details><summary>動きが重いです</summary><p><span class="kbd">/tomoshibi particles low</span> で光の粒が半分になり、<span class="kbd">off</span> で消えます。統合版の人は、最初から少なめになっています。</p></details>
      <details><summary>動画や配信にしてもいいですか</summary><p>かまいません。許可はいりません。ほかの人の名前が映るので、いやがる人がいたら映さないようにしてください。</p></details>
      <details><summary>Discord と連携すると、何ができますか</summary><p>ゲームで <span class="kbd">/link</span> と打って出た数字を、Discord の「はじめての方へ」に入れるとつながります。はじめての人には灯籠5基。処罰の通知や異議を本人として受け取れ、手紙・夜祭・ログインの通知も Discord へ届きます。寄付・カード・番付など、Discord の機能は連携した人だけが使えます。外すときは <span class="kbd">/link off</span>。</p></details>
      <details><summary>困ったときは、どこに聞けばいいですか</summary><p>Discord で聞いてください。入り方、遊び方、こわされた・いやなことをされた、どれでも受けつけています。</p></details>
    </div>
  </div>
</section>
'''

# ───────────────────────── 遊び方 ─────────────────────────
_guide_src = f'''
<section class="stratum tex s-soil" id="lantern">
  <div class="wrap">
    <p class="depth">1</p>
    <h2 class="disp h2">まず、拠点に灯籠を1基置く</h2>
    <p class="lead">最初にもらう灯籠は3基。1基で<b>半径10ブロック</b>を守れます。ふつうのランタンには、この効果はありません。</p>
    <div class="light-plan">
      {lantern_map()}
      <ol class="read-steps">
        <li><b>家や作業場の中心に置く</b>チェストや作業台を灯りの中に収めよう。</li>
        <li><b>次の1基は16ブロック以内に</b>光の道が自動でつながり、道の上を速く走れます。</li>
        <li><b>位置を変えるときは壊して回収</b>灯籠のまま手元に戻り、置き直せます。</li>
      </ol>
    </div>
    <h3 class="disp vh3">作業台で灯籠を作る</h3>
    <div class="recipe">
      <div class="ingredients">
        <ul><li>アメジストの欠片<b>2個</b></li><li>金インゴット<b>2個</b></li><li>ランタン<b>1個</b></li></ul>
        {lantern_recipe()}
        <div class="craft-result">{island_art("lantern","craft-art")}<b>灯籠</b></div>
      </div>
    </div>
    <h3 class="disp vh3">灯りの中では</h3>
    {cards([("shield", "#6FD39A", "敵が入れない", "入りこんだ敵は押し返される"), ("eye", "#6FD39A", "狙われない", "外からの矢や爆発も来ない"), ("fire", "#6FD39A", "爆発で壊れない", ""),
            ("chest", "#6FD39A", "倒れても失わない", "持ち物も経験値も"), ("x", "#6FD39A", "敵が湧かない", ""), ("bolt", "#FFD98A", "光の道の上は速い", "16ブロック以内で自動でつながる")], cols=3, cls="row")}
    <h3 class="disp vh3">つながるほど、守りが広がる</h3>
    {bars([("一ノ灯", 10, "#B47A1E", "1〜4基・加護 Lv1 まで"), ("二ノ灯", 12, "#D89A30", "5〜14基・名前つき灯籠を行き来できる・加護 Lv2"), ("三ノ灯", 14, "#F2B544", "15〜39基・光の道がさらに速い・加護 Lv5 まで"), ("四ノ灯", 16, "#FFD98A", "40基〜・いちばん広い・加護 Lv5 まで")], unit=" ブロック", maxv=16)}
    <h3 class="disp vh3">置くときのきまり</h3>
    {cards([("lantern", "#6FD39A", "最初の1基", "無料"), ("path", "#6FD39A", "16ブロック以内", "無料・光の道1本ごとに経験値"), ("coin", "#E9C46A", "つながらない場所", "経験値 Lv2"),
            ("coin", "#E9C46A", "たくさん持つと", "20基目から +Lv1・35基目から +Lv2"), ("x", "#E0453A", "同じチャンク・同じ高さに3基目", "置けない（2基まで。上下24ブロック離れた地下は別）"), ("x", "#E0453A", "1人 50基まで", "それより先は、仲間とつなぐ")], cols=3, cls="row")}
    <h3 class="disp vh3">夜を越すほど、育つ</h3>
    <p class="lead">夜明けに灯っている灯籠は、1夜育ちます。その夜、だれかがつながりの灯りの中にいることが条件です。</p>
    {steps([("lantern", "#B47A1E", "灯籠", "置いたばかり。7日だれも来ないと消える"), ("lantern", "#D89A30", "十夜の灯籠", "10夜。喰い終わるまで +20%・10日灯る"), ("lantern", "#F2B544", "三十夜の灯籠", "30夜。+40%・14日灯る"), ("lantern", "#FFD98A", "百夜の灯籠", "100夜。+60%・21日灯る")])}
    <p class="note"><b>育ちは、へらない</b>灯籠を外しても、次に置く灯籠へ移ります。守る広さは育ちでは変わらず、つないだ数で決まります。何夜育ったかは <span class="kbd">/tomoshibi mine</span> で。</p>
    <p class="note"><b>細る灯</b>灯りの中にだれも入らないまま7日（育った灯籠は10〜21日）たつと、その灯籠は細って消える。右クリックすると、つながった分までまとめて戻る。人が通う灯りは消えない。</p>
    <p class="note warn"><b>守りが効かないもの</b>灯喰い・ウィザー・エンダードラゴン・ウォーデン・エルダーガーディアン</p>
    <p class="note"><b>人の手は止めない</b>灯りが守るのは、敵と爆発から。ほかの人が建てる・壊すのは止めません。灯籠そのものは、本人と仲間しか壊せません。建物を守りたいときは里の土地（民だけが建てられる）、箱や扉は置くと自動で鍵がかかります（<span class="kbd">/kagi</span>）。</p>
  </div>
</section>

<section class="stratum s-dusk" id="night">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">2</p>
    <h2 class="disp h2">昼は4分、夜は24分。</h2>
    <p class="lead">夜はベッドで寝ても飛ばせません。昼の4分で灯籠を置いて、帰る場所を作っておきましょう。</p>
    <div class="vgrid2">
      <div>{daynight()}</div>
      <div><h3 class="disp vh3" style="margin-top:20px">夜の敵はどれくらい強い？</h3>
        {bars([("体力", 2.5, "#E0453A"), ("攻撃", 2.0, "#E0453A"), ("矢・爆発", 1.8, "#EE9A4A"), ("気づく距離", 1.5, "#E9C46A"), ("足の速さ", 1.15, "#E9C46A")], unit="倍", maxv=2.5)}</div>
    </div>
    {cards([("moon", "#9C8CFF", "夜を重ねるほど", "1夜ごとに +4%（最大2倍）"), ("clock", "#9C8CFF", "真夜中", "+25%"), ("shield", "#9C8CFF", "防具が固いほど", "敵も強くなる"),
            ("star", "#F2B544", "精鋭（10体に1体）", "経験値4倍・かけら60%"), ("people", "#F2B544", "群れ", "3回に1回、もう1体")], cols=5)}
    <p class="note warn"><b>朱月の夜</b>7夜に一度、月が赤くなります。敵の強さは1.4倍になり、群れや精鋭も増えます。</p>
    <p class="note"><b>新人の夜</b>最初は受けるダメージが半分、与えるダメージが2倍です。プレイ時間が5時間に達するか、鉄の防具が一式そろうと通常の強さに戻ります。夜を重ねた分の強さは、自分が遊んだ時間で決まります。</p>
    {more("敵の強さが変わらない場合と、時刻の確認方法", "<p>昼に湧いた敵と、スポナーから出た敵は、ふつうの強さのままです。日没と夜明けには、画面の真ん中に知らせが出ます。いまの時刻と敵の強さは <span class=\"kbd\">/tokoyo</span> で見られます。</p>")}
    <h3 class="disp vh3" id="tanebi">夜の種火</h3>
    <p class="lead">夜、灯りの外にだけ現れる火です。人から人へ手渡して、「名残の地」まで運びます。触らなければ、何も始まりません。</p>
    {steps([("eye", "#F2B544", "見つける", "灯籠や里から離れた、平らな地面に灯る"), ("fire", "#F2B544", "しゃがんで取る", "火は少しずつ弱る。灯籠・焚き火・かまどのそばで休むともどる"),
            ("people", "#F2B544", "手渡す", "しゃがんで人を押す → 相手がしゃがむ。はじめて持つ人に渡ると強くなる"), ("flag", "#F2B544", "還すか、迎える", "火の指す名残の地でしゃがむと還す。自分の灯籠のそばで3秒しゃがむと迎える")])}
    {cards([("star", "#F2B544", "名が残る", "還した所に、運んだ人の名が並ぶ。はじめて還した人は、その地に名を付けられる"), ("warn", "#9C8CFF", "灯盗り", "火をさらって逃げる影の狐。しゃがんで近づき、触れると火が戻る"), ("shield", "#9C8CFF", "守る", "火を還した夜の丑三つに、その地でしゃがむと始まる。火皿に火を運び、影から守る")], cols=3)}
    <p class="note"><b>何も失わない</b>弱って消えても「残り火」になって、3日のあいだ、だれでも続きを運べます。建物や畑は壊れません。今夜のようすは <span class="kbd">/tanebi</span>。</p>
    {more("くわしく：火の減り方・敵のくせ・夜の種類", "<p>火の勢いは100から。1秒ごとに、歩くと1、走ると1.5、止まると0.5減ります。雨の下は1.5倍、水の中は6。打たれると15減ります。持っているあいだは、盾・左手の品・エンダーパール・エリトラが使えません。</p><p>灯忌みは火を持つ人から離れ、持たない人を狙います。固まって動きましょう。火慕いは火を持つ人だけを追います。影踏みは、見られているあいだ動きません。</p><p>7夜のうち1夜は霧の夜、1夜は星降る夜。朱月の夜には現れません。火が見えたときの知らせは、/tanebi の画面で切れます。</p>")}
  </div>
</section>

<section class="stratum s-blood" id="higui">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">3</p>
    <h2 class="disp h2">灯喰いの知らせが出たら</h2>
    <div class="vrow" style="margin-top:18px"><div class="vfact-art" style="width:200px;height:190px;flex:none">{eater()}<span class="vfact-lan">{ic("lantern", "#5AAAFF", 56)}</span></div>
      <p class="lead vgrow">人ではなく<b>灯籠</b>を狙い、闇を渡って現れます（ボスにも灯りの守りは効きません）。</p></div>
    {steps([("eye", "#B46CFF", "光の道の端を確認", "人の近くで、光の道がいちばん少ない灯籠が狙われます"),
            ("warn", "#B46CFF", "知らせが出たら向かう", "画面の上のバーに、灯籠の方角と距離が出ます"),
            ("clock", "#B46CFF", "ゲージを見る", "上のバーの長さが、灯籠が喰われた割合です"),
            ("sword", "#F2B544", "灯喰いを倒す", "喰い終わる前に倒せば、灯籠を守れてかけらも手に入ります")])}
    <p class="note cold"><b>青い火になったら、右クリック</b>喰われた灯籠は守りも光の道も止まります。何を持っていても、右クリックで灯し直せます。</p>
    <h3 class="disp vh3">喰い終わるまでの時間</h3>
    {eq([("5秒", "#B46CFF"), "+", ("光の道1本ごとに 5秒", "#F2B544"), "+", ("灯りの中の人ごとに 3秒", "#6FD39A")])}
    {bars([("ぽつんと1基", 5, "#B46CFF"), ("光の道3本", 20, "#F2B544"), ("光の道3本＋2人", 26, "#6FD39A")], unit="秒", maxv=26)}
    <p class="mu" style="font-size:15px;margin-top:10px">つなぐほど、集まるほど、守れる。<a href="wiki-guide-lantern.html#lantern-part-5">育った灯籠</a>なら、さらに 20〜60% 長くもちます。</p>
    {cards([("sun", "#F2B544", "夜明けに戻る", "灯っている灯籠とつながっていれば、火が移る"), ("shield", "#6FD39A", "狙われないもの", "3基未満・名前つき灯籠・広場・来て24時間・地下や塔・人がいない")], cols=2)}
  </div>
</section>

<section class="stratum s-deep" id="buff">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">4</p>
    <h2 class="disp h2">かけらで加護を解放する</h2>
    <p class="lead">敵が落とす「かけら」で加護を解放（<span class="kbd">/tomoshibi buffs</span>）。加護は<b>灯りの中だけ</b>で働きます。</p>
    <div class="vgrid2">
      <div><h3 class="disp vh3" style="margin-top:24px">かけらが落ちる確率</h3>{bars([("ふつうの敵", 5, "#6FD39A"), ("夜に強い敵", 12, "#6FD39A"), ("灯喰い", 35, "#B46CFF"), ("精鋭", 60, "#F2B544")], unit="%", maxv=60)}</div>
      <div><h3 class="disp vh3" style="margin-top:24px">解放に要るかけら</h3>{stats([("star", "#6FD39A", "4", "個", "Lv1"), ("star", "#5AAAFF", "+10", "個", "Lv2"), ("star", "#F2B544", "+20", "個", "Lv3"), ("star", "#B46CFF", "+50", "個", "Lv4 極み"), ("star", "#FFD98A", "+120", "個", "Lv5 極み")])}</div>
    </div>
    <h3 class="disp vh3">8つの加護</h3>
    {cards([("heart", "#F29BB8", "再生", "体力が戻る"), ("pick", "#F2D544", "採掘速度", "掘るのが速い"), ("shield", "#C9D0DC", "耐性", "ダメージが減る"), ("sword", "#E0453A", "攻撃力", "攻撃が強い"),
            ("star", "#8BD18F", "幸運", "戦利品・釣り"), ("bolt", "#8FC3E8", "跳躍", "光の道の上で高く"), ("gift", "#F2B544", "満腹", "空腹 −50% → 減らない"), ("book", "#6FD39A", "経験", "経験値 +15〜80%")], cols=4, cls="row")}
    <p class="note"><b>Lv4・5 は「極み」</b>強さは Lv3 のまま。灯りを出ても、効き目が残る（Lv4 は20秒・Lv5 は60秒）。経験だけは +65%・+80% に上がる。三ノ灯より上の灯りで働く。</p>
    <p class="note"><b>かけらは取り出せる</b>取り込んだまま使っていないかけらは、加護の画面の「かけらを取り出す」で品に戻せる。最大Lvの加護のかけらは取り込まれない。</p>
    <p class="note"><b>格とのかけ算</b>働くのは「いまの灯籠のつながりの段まで」。Lv3 でも、一ノ灯では Lv1。三ノ灯より上なら Lv5 まで働く。</p>
    <p class="note"><b>いらない加護は切れる</b>加護の画面で右クリックすると、その加護だけ止まる（もう一度で戻る）。跳躍など、じゃまなときに。統合版は「加護を切る・入れる」から。</p>
  </div>
</section>

<section class="stratum s-dusk" id="akashi">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">5</p>
    <h2 class="disp h2">{AK_COUNT}の実績を集めよう。</h2>
    <p class="lead"><span class="kbd">/akashi</span> で開く。過ごしたことが、そのまま実績になります。</p>
    {bars([("◆ 易", 98, "#55FF55", "その日のうちに・最初の夜を越える"), ("◆◆ 並", 242, "#55FFFF", "何日か・朱月の夜を越える"), ("◆◆◆ 難", 245, "#FF55FF", "腰を据えて・ウィザーを倒す"), ("◆◆◆◆ 極", 176, "#FFAA00", "何週間も・灯喰いから150回守る"), ("◆◆◆◆◆ 伝", 119, "#FF5555", "季節をまたいで・夜を500回")], unit="個")}
    {cards([("trophy", "#F29BB8", "段になっている", "前の段を得ると次が出る。追跡で進み具合"), ("q", "#B46CFF", "秘められた実績 30個", "ヒントだけ。初達成の名前が残る"), ("gift", "#F2B544", "報酬は見た目中心", "称号307・足跡23・灯りの色18")])}
    {cards([("book", "#F2B544", "帳", "掘る・作る・使うの実績は、品ごとのマス目に。埋まると祝い"), ("bell", "#FFE178", "あと少し", "90%をこえたら1回知らせる。次の目標がなければ近い3つ"), ("fire", "#F29BB8", "そろう祝い", "章・帳・絵巻をそろえると花火。章と帳は Discord にも")])}
    {cards([("clock", "#8FC3E8", "月の実績", "毎月かわる、みんな同じ6つ。そろえるとその月の称号"), ("people", "#F2B544", "人を見る", "しゃがんで素手で人を右クリック→「証を見る」。灯し星も贈れる"), ("star", "#FFE178", "証の殿堂", "番付・一番乗り・珍しい実績がサイトに自動で出る")])}
    <h3 class="disp vh3">実績の点で、位が上がる</h3>
    <div class="vtags">{"".join(f'<span class="vtag" style="border-color:{c}"><b style="color:{c}">{d}</b>{p}点</span>' for d, p, c in [("易", 10, "#55FF55"), ("並", 25, "#55FFFF"), ("難", 50, "#FF55FF"), ("極", 100, "#FFAA00"), ("伝", 250, "#FF5555")])}</div>
    {chain(["灯見習い", "灯の番", "灯師", "灯匠", "灯司", "夜番", "夜渡り", "宵の主", "暁の灯", "灯原の伝説"])}
    {more("実績に数えられない行動と、夜を越える条件", "<p>放置している時間（5分間、視点が動かない）と、クリエイティブでの行動は数えません。「夜を越える」は、夜のはじめから夜明けまで、地上の世界で倒れずに過ごすことです。</p>")}
  </div>
</section>


<section class="stratum s-stone" id="more">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">7</p>
    <h2 class="disp h2">名前つき灯籠、灯りの色、招待。</h2>
    {cards([("flag", "#C9D0DC", "名前つき灯籠と灯渡り", "名前をつけた灯籠へ、3秒で移動（二ノ灯から）"), ("house", "#C9D0DC", "帰る場所", "名前つき灯籠をひとつ決めておける"), ("people", "#C9D0DC", "仲間", "あなたの灯籠に名前をつけ、取り除ける")])}
    <h3 class="disp vh3">灯りの色（強さは変わらない）</h3>
    {swatches([("#F2B544", "山吹", "最初から"), ("#F29BB8", "桜", "夜祭 5回"), ("#8FC3E8", "水縹", "夜祭 10回"), ("#8BD18F", "若竹", "夜祭 20回"), ("#C9D0DC", "白銀", "招待 1人"), ("#B79CF2", "藤", "招待 3人"), ("#F2A07A", "曙", "招待 5人"),
               ("#FFF1C4", "はじまりの灯", "開幕の夜"), ("#FF7624", "篝火", "実績「夜を貫く光の道」"), ("#40D6A0", "翡翠", "実績「八徳の灯」"), ("#D62448", "紅", "実績「一年の灯守」"), ("#FF6ED2", "花火", "実績「祭神」"), ("#BAAAFF", "天の川", "灯原の伝説"), ("#FFD640", "金運", "カジノの景品所"), ("#FF8CBE", "福色", "カジノの景品所"), ("#6EFFAA", "幸運", "カジノの景品所")])}
    <h3 class="disp vh3">友達を呼ぶ</h3>
    {steps([("gift", "#F29BB8", "<span class=\"kbd\">/tomoshibi invite</span>", "自分の招待コード"), ("chat", "#8EA2FF", "アドレスとコードを伝える", f"<span class=\"kbd\">{ADDR}</span>"), ("ok", "#6FD39A", "7日以内に入力してもらう", "<span class=\"kbd\">/tomoshibi code コード</span>")])}
    <h3 class="disp vh3" id="ookama">大釜：薬と矢をまとめて作る</h3>
    <p class="lead">火の上の大釜で、薬は27本、効果のついた矢は64本まで、一度に作れます。</p>
    {steps([("fire", "#C79BFF", "火の上に大釜", "焚き火やマグマブロックのすぐ上に置いて、水を入れる"), ("eye", "#C79BFF", "素手で右クリック", "統合版はタップ。大釜を見て <span class=\"kbd\">/ookama</span> でも"),
            ("star", "#C79BFF", "薬を選ぶ", "効き方・形・本数を切りかえる。素材は持ち物から"), ("ok", "#6FD39A", "20秒待つ", "そばにいれば、できあがり")])}
    <p class="note"><b>素材の数は、醸造台・作業台と同じ</b>素材1つで薬3本、残留ポーション1本で矢8本です。途中で離れても、素材は減りません。</p>
    <h3 class="disp vh3" id="shigen">毎週あらたまる資源ワールド</h3>
    <p class="lead">敵のいない、毎週まっさらになる土地です。建物や整地のためのブロックを、気がねなく掘れます。<span class="kbd">/shigen</span></p>
    {steps([("flag", "#6FD39A", "行く", "<span class=\"kbd\">/shigen iku</span> で新しい場所へ。12マス以内の仲間が2分以内に続けて入ると、同じ場所に着く"), ("gift", "#6FD39A", "集める", "1日30分。ふだんの世界で1時間遊ぶごとに15分ふえ、90分まで"), ("house", "#6FD39A", "戻る", "<span class=\"kbd\">/shigen modoru</span>。時間が来ると、持ち物ごと元の場所へ戻る")])}
    <p class="note"><b>毎週月曜の朝5時に、新しい土地に変わる</b>置いた物はなくなるので、チェスト・灯籠・寝床は置けません。もとからある宝箱も開けられません。</p>
    <p class="note"><b>倒れても落とさない</b>持ち物も経験値もそのままで、入る前の場所に戻ります。技の経験は半分です。</p>
    <p class="note"><b>ダイヤモンドは1人1日8個まで</b>掘った鉱石の数で数えます（幸運で多く落ちた分は数えません）。もっとほしいときは、ふだんの世界で。</p>
    <h3 class="disp vh3" id="hane">エンドシティのエリトラ</h3>
    <p class="lead">エンドシティにたどり着くと、エリトラを1枚受けとれます。先に来た人がいても、船がなくても大丈夫です。</p>
    <p class="note"><b>1人1回だけ・自分だけの翼</b>受けとった本人だけが使え、売ることはできません。持ち物を1つ空けて行ってください。</p>
    <p class="note"><b>船は壊せません</b>あとから来る人のために残しています。額縁のエリトラ・箱の中身・竜の頭は、見つけた人の物です。</p>
    <h3 class="disp vh3" id="kisetsu">季節の催しと、合言葉</h3>
    <p class="lead">正月などの節目に、みんなで見る演出と、贈り物があります。<span class="kbd">/kisetsu</span></p>
    {cards([("star", "#FF8A6B", "年越し", "12月31日 23:50から。0時に、曲に合わせた花火と空の光の字、そして初日の出"), ("gift", "#F2B544", "お年玉とおみくじ", "1月1日〜7日、毎日1回ずつ受け取れる"), ("chat", "#8EA2FF", "合言葉", "0時にゲームの中で知らせます。使えるのは10分だけ")], cols=3)}
    <p class="note"><b>年越しは、みんなで作る</b><span class="kbd">/kane</span> か鐘のブロックで、除夜の鐘を自分でつけます。<span class="kbd">/negai 一言</span>（12月31日 12:00から）で書いた願いは、灯籠になって空へのぼります。花火の後半は、しゃがむと自分の花火も上がります。</p>
    <p class="note"><b>演出と合言葉は、その時かぎり</b>あとからは見られないので、少し早めに来てください。花火や鐘の音と光は、<span class="kbd">/kisetsu</span> の画面で自分だけ止められます。</p>
  </div>
</section>
'''

import re as _re

# ───────────────────────── 遊び方：章立て ─────────────────────────
# 遊び方は「目次（guide.html）」と、章ごとのページ（guide-○○.html）に分ける。

# 章のドット絵（16×16。# は線、o は章の色でともる部分）
CH_ICONS = {
    "lantern": ICONS["index.html"],
    "night": ["................", "..........o.....", ".........ooo....", "....###...o.....", "...#ooo#........", "..#oo##.........", "..#o#...........", ".#oo#...........", ".#oo#.......o...", ".#oo#...........", "..#o#...........", "..#oo##.........", "...#ooo##.......", "....#####.......", "................", "................"],
    "higui": ["................", "....########....", "...#oooooooo#...", "...#o##oo##o#...", "...#o##oo##o#...", "...#oooooooo#...", "...#ooo##ooo#...", "....#oooooo#....", ".....######.....", "....########....", "...##########...", "...##########...", "...##.####.##...", "...##.####.##...", "...##......##...", "................"],
    "buff": ["................", ".......##.......", "......#oo#......", ".....#oooo#.....", "....#oooooo#....", "...#oooooooo#...", "..#oooooooooo#..", "..############..", "...#oooooooo#...", "....#oooooo#....", ".....#oooo#.....", "......#oo#......", ".......##.......", "................", "................", "................"],
    "hiwaza": ["................", "..####....####..", "..#oo#....#oo#..", "..#oo#....#oo#..", "..####....####..", "....#......#....", "....#......#....", "....########....", ".......#........", ".......#........", "......####......", "......#oo#......", "......#oo#......", "......####......", "................", "................"],
    "fish": ["................", "................", "................", "......#####.....", "....##ooooo##...", "...#ooooooooo#.#", "..#o#oooooooo###", "..#ooooooooooo##", "..#ooooooooooo##", "...#ooooooooo#.#", "....##ooooo##...", "......#####.....", "................", "................", "................", "................"],
    "akashi": ["................", "...##......##...", "....##....##....", ".....##..##.....", "......####......", ".....######.....", "....#oooooo#....", "...#oooooooo#...", "...#ooo##ooo#...", "...#oo####oo#...", "...#ooo##ooo#...", "...#oooooooo#...", "....#oooooo#....", ".....######.....", "................", "................"],
    "himon": ["................", ".......##.......", "......#oo#......", ".....#o##o#.....", "....#o#..#o#....", "...#o#.##.#o#...", "..#o#.#oo#.#o#..", ".#o#.#o##o#.#o#.", ".#o#.#o##o#.#o#.", "..#o#.#oo#.#o#..", "...#o#.##.#o#...", "....#o#..#o#....", ".....#o##o#.....", "......#oo#......", ".......##.......", "................"],
    "more": ["................", ".......##.......", "..##########....", "..#oooooooo##...", "..#oooooooo###..", "..#oooooooo##...", "..##########....", ".......##.......", "....##########..", "...##oooooooo#..", "..###oooooooo#..", "...##oooooooo#..", "....##########..", ".......##.......", ".......##.......", "......####......"],
    "sato": ["................", ".......##.......", ".....##oo##.....", "...##oooooo##...", ".##oooooooooo##.", "################", "..#oo#....#oo#..", "..#oo#.##.#oo#..", "..####.##.####..", "..#....##....#..", "..#..######..#..", "..#..#oooo#..#..", "..#..#oooo#..#..", "################", "................", "................"],
    "shoku": ["................", "..##########....", ".#oooooooooo#...", ".#oooooooooo#...", "..####oo####....", ".....#oo#.......", ".....#oo#....##.", ".....#oo#...#oo#", ".....#oo#..#oo#.", ".....#oo#.#oo#..", ".....#oo##oo#...", ".....#oo#oo#....", "....#oooooo#....", "....########....", "................", "................"],
    "ichiba": ["................", "..############..", ".#oo##oo##oo##o#", ".#oo##oo##oo##o#", "..############..", "...#........#...", "...#..####..#...", "...#..#oo#..#...", "...#..####..#...", "..############..", "..#oooooooooo#..", "..#oooooooooo#..", "..############..", "...##......##...", "...##......##...", "................"],
    "mise": ["................", "..############..", ".##############.", "################", "..#..........#..", "..#ooo#oo#ooo#..", "..#ooo#oo#ooo#..", "..#ooo#oo#ooo#..", "..#...#..#...#..", "..#..........#..", "..#..######..#..", "..#..#oooo#..#..", "..#..#oooo#..#..", "################", "................", "................"],
    "moyooshi": ["................", ".#..............", ".##########.....", ".#oooooooo#.....", ".#oooooooo#.....", ".#oo#oo#oo#.....", ".#oooooooo#.....", ".##########.....", ".#...........##.", ".#..........#oo#", ".#.........#oooo", ".#.........#oooo", ".#..........#oo#", ".#...........##.", "###.............", "................"],
    "musubi": ["................", "...###....###...", "..#ooo#..#ooo#..", "..#ooo#..#ooo#..", "...###....###...", "................", "..#####..#####..", ".#ooooo##ooooo#.", ".#oooooooooooo#.", ".#oo#oooooo#oo#.", ".#oo#oooooo#oo#.", "..##.######.##..", "....#oo##oo#....", "....#oo##oo#....", "....###..###....", "................"],
    "boss": ["................", "....########....", "...#oooooooo#...", "..#oooooooooo#..", "..#oooooooooo#..", "..#o###oo###o#..", "..#o###oo###o#..", "..#oooooooooo#..", "..#oooo##oooo#..", "...#oooooooo#...", "....#o#oo#o#....", "....#o#oo#o#....", ".....######.....", "................", "................", "................"],
    "naoshi": ["................", ".......##.......", "......#oo#......", ".....#oooo#.....", "....#oo##oo#....", "...#oo#..#oo#...", "..#oo#.##.#oo#..", ".#oo#.#oo#.#oo#.", ".#oo#.#oo#.#oo#.", "..#oo#.##.#oo#..", "...#oo#..#oo#...", "....#oo##oo#....", ".....#oooo#.....", "......#oo#......", ".......##.......", "................"],
    "deep": ["................", "####............", "oooo#...........", "#####...........", "....####........", "....oooo#.......", "....#####.......", "........####....", "........oooo#...", "........#####...", "............####", "............oooo", "............####", "..........##....", ".........#oo#...", "..........##...."],
    "casino": ["................", ".############...", ".#oooooooooo#...", ".#oooooooooo#.##", ".#o##o##o##o#.##", ".#o##o##o##o#..#", ".#o##o##o##o#..#", ".#oooooooooo####", ".#oooooooooo#...", ".############...", ".#oooooooooo#...", ".#oo######oo#...", ".#oooooooooo#...", ".############...", "................", "................"]
}


def pix(rows, cls="ch-ic"):
    r = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            ch = row[x]
            if ch == ".":
                x += 1
                continue
            w = 1
            while x + w < len(row) and row[x + w] == ch:
                w += 1
            r.append(f'<rect x="{x}" y="{y}" width="{w}" height="1" class="{"l" if ch == "o" else "s"}"/>')
            x += w
    return f'<svg class="{cls}" viewBox="0 0 16 16" aria-hidden="true">' + "".join(r) + "</svg>"


# 章の一覧（読む順）。layer は目次での区切り。
CH = [
    {"id": "lantern", "t": "灯籠と光の道", "c": "#F2B544", "layer": 0, "sec": ["lantern"],
     "sum": "置いた場所だけが安全になる。つなぐほど、格が上がる。", "facts": ["守り 半径10〜16", "16ブロックでつながる", "夜を越すと育つ"],
     "desc": "灯籠を置くとそこが安全になる。光の道でつなぎ、灯籠のつながりの段を上げる。夜を越すと育つ。作り方と置くときのきまり。"},
    {"id": "night", "t": "長い夜", "c": "#9C8CFF", "layer": 0, "sec": ["night"],
     "sum": "昼は4分、夜は24分。夜を重ねるほど、敵は強くなる。", "facts": ["夜 24分", "敵の体力 ×2.5", "7夜に一度の朱月"],
     "desc": "昼4分・夜24分の灯原の夜。夜に湧く敵の強さ、精鋭と群れ、朱月の夜、人から人へつなぐ種火。"},
    {"id": "higui", "t": "灯喰い", "c": "#E0453A", "layer": 0, "sec": ["higui"],
     "sum": "灯籠を狙う、ただひとつの敵。灯りの守りの中まで入ってくる。", "facts": ["灯籠だけを狙う", "喰い終わるまで 5秒〜", "夜明けに火が戻る"],
     "desc": "灯籠を喰いに来る灯喰い。狙われる灯籠、喰い終わるまでの時間、守り方と灯し直し方。"},
    {"id": "buff", "t": "加護とかけら", "c": "#6FD39A", "layer": 1, "sec": ["buff"],
     "sum": "敵が落とすかけらで、灯りの中だけで働く加護を解放する。", "facts": ["8つの加護", "Lv5 まで（4・5 は極み）", "格とのかけ算"],
     "desc": "かけらが落ちる確率、解放に要る数、8つの加護。灯籠のつながりの段とのかけ算。"},
    {"id": "hiwaza", "t": "技", "c": "#5AAAFF", "layer": 1, "sec": [],
     "sum": "遊ぶほど育つ10の道。130の技（うち38は Lv で自動的に身につく技）。極める道を3つ「型」に。", "facts": ["10の道", "130の技", "奥義まで約1か月"],
     "desc": "技。10の道・130の技、技の木の見方、気力、主技と副技、今日の務め、極みと極意。"},
    {"id": "himon", "t": "紋", "c": "#E9C46A", "layer": 1, "sec": [],
     "sum": "遊んだ時間でたまる引ける回数で紋書を引き、道具に刻む。ふつうの付呪にはない力。", "facts": ["180の紋", "引ける回数は遊んだ時間で", "秘はおまかせの紋書だけ"],
     "desc": "紋。経験値と引ける回数で紋書を引く4つの段とおまかせの紋書、道具への刻み方・重ね方・外し方、暮らし・戦い・移動・守りのおすすめの紋。"},
    {"id": "fish", "t": "灯魚", "c": "#4FD8C8", "layer": 2, "sec": [],
     "sum": "10投に1回の「当たり」と勝負。大きさで競い、遠くの釣り場ほど珍しい魚。", "facts": ["327種", "23の釣り場", "23のヌシ"],
     "desc": "灯魚327種と釣り（/isaribi）。当たりと勝負、大きさの段と今週の大物番付、近場・遠出・秘境と看板魚、23の釣り場とヌシ、鱗とり場、いつ釣れるか。"},
    {"id": "akashi", "t": "実績", "c": "#F29BB8", "layer": 2, "sec": ["akashi"],
     "sum": "この世界で過ごしたことが、そのまま実績になる。", "facts": [f"{AK_COUNT}の実績", "位10段", "称号199種"],
     "desc": f"灯原だけの進捗「実績」{AK_COUNT}個。難度、段と秘められた実績、報酬、実績の点と位。"},
    {"id": "more", "t": "灯籠の名前と色・大釜・資源・催し", "c": "#C9D0DC", "layer": 2, "sec": ["more"],
     "sum": "名前をつけて行き来し、灯りの色を変え、友を呼ぶ。", "facts": ["灯渡り 3秒", "灯りの色 17色", "招待コード"],
     "desc": "名前つき灯籠と灯渡り、仲間、17の灯りの色の手に入れ方、友達の招待のしかた、大釜で薬と矢をまとめて作る方法、毎週まっさらになる資源ワールド、エンドシティのエリトラ、正月などの季節の催しと合言葉。"},
    {"id": "sato", "t": "里", "c": "#E9824A", "layer": 3, "sec": [],
     "sum": "3人で開き、灯りで土地を広げ、集落から都へ。仲間と育てる、小さな国。", "facts": ["4つの格", "土地は灯籠のつながり", "屋敷は持ち主だけ"],
     "desc": "里。開く条件と礎、仮の里の7日、里灯と土地、屋敷と掟、蔵、4つの格と毎週の維持費。"},
    {"id": "shoku", "t": "職と依頼", "c": "#EE9A4A", "layer": 3, "sec": [],
     "sum": "5つの職から1つ。里に足りないものが依頼で届き、働くほど位が上がる。", "facts": ["5つの職", "見習い→棟梁", "鑑定は見た目だけ"],
     "desc": "大工・灯守・衛士・商人・運び手の5つの職とバフ、見習いから棟梁までの位、日課・週課・大事業、建築の依頼と鑑定、転職の試し。"},
    {"id": "musubi", "t": "仲間と暮らし", "c": "#F29BB8", "layer": 3, "sec": [],
     "sum": "フレンド・灯し星・組・合流・手紙・合図。名所めぐりと市の日で、里の外ともつながる。", "facts": ["組 12人", "名所めぐり", "すべて画面で"],
     "desc": "フレンドと灯し星・組・合流・手紙と小包・合図・配信中・離れる。名所めぐり、旅の依頼、屋台と市、里の便り、感謝の灯、画面のきまり。"},
    {"id": "ichiba", "t": "市場と灯銭", "c": "#F0C35A", "layer": 3, "sec": [],
     "sum": "人から買い、人に売り、人に頼む。灯銭は日々の務めでたまる。", "facts": ["1日100銭まで", "先に預かるから安心", "よそおい51種 × 8場面"],
     "desc": "市場（ともしびいち）の使い方。灯銭のため方、買う・売る（「売ります」の札の4歩）・頼む・手伝う、評判と★と店の名前、よそおいの店、安心のしくみ。"},
    {"id": "mise", "t": "店", "c": "#F5A04A", "layer": 3, "sec": [],
     "sum": "建てた部屋で、自分の店を開く。値段も得意も自分で決めて、客を取り合う。", "facts": ["11種類の店", "1人3軒まで", "一覧から道案内"],
     "desc": "店（/mise）。店の開き方と部屋、11の種類（食べ物屋・薬屋・酒場・服屋・釣具屋・鍛冶屋・温泉・宿・よろず屋・からくり工房・素材屋）、品の組み立て、値段・得意・得手・割引・評判・看板と印・目当て、持ちこみの品とよろず屋、店くらべと道案内、公の店、深い傷と弱り、鍛冶屋の紋と釣具屋の餌。からくり工房と鍵、食べ物屋と薬屋のちがい。品の★・名物・鍛える（+1〜+5）・売り方（まとめ売り・時間の値段・今日の目玉）・頼みごと・仕入れ（店が材料を買い取る）・店の声・格の得。"},
    {"id": "moyooshi", "t": "催し", "c": "#FFB347", "layer": 3, "sec": [],
     "sum": "腕比べ・建築・釣り・集まり。だれでも催しを開き、賞品を出し、人を呼べる。", "facts": ["開く代 100銭", "賞品は市場があずかる", "Discord から参加も"],
     "desc": "催し（/moyo）。開き方と決まり、参加のしかた、会場へ行く、順位と賞品の分け方、取りやめと返金、感想と実績・週の点。"},
    {"id": "boss", "t": "ボス", "c": "#FF6B6B", "layer": 4, "sec": [],
     "sum": "章ごとのボスを順に倒し、深淵と夜をこえて、最後に「永夜の主」へ。", "facts": ["8つの章・47体", "技はかならず予告", "倒れても落とさない"],
     "desc": "ボス（/boss）。5つの章と深淵・夜・夜明けの境、最後のボス「永夜の主」。技の予告と必殺技のよけ方、落とす品と交換所、むずかしい、組で挑むしかた。"},
    {"id": "deep", "t": "深層", "c": "#6E8BFF", "layer": 4, "sec": [],
     "sum": "入るたびに形が変わる、底のないダンジョン。持ち物は預けて、深層の品だけで潜る。", "facts": ["8つの区域・10層ごとに主", "4人まで", "持ち物は消えない"],
     "desc": "深層（/shinsou）。区域と主、1回の潜りの流れ、部屋（罠・隠し部屋・灯合わせ・鍵の箱）、持ち物と拾う品、恵み、構え、深層の位と技の道、近くの人と潜る、今週の地図と毎日の潜り。"},
    {"id": "casino", "t": "カジノ", "c": "#D98CFF", "layer": 4, "sec": [],
     "sum": "会場で台を右クリックするだけ。スロット・大輪・灯魚レース。", "facts": ["コインは遊び専用", "Java も統合版も同じ", "毎日の福引きは無料"],
     "desc": "カジノの会場（/casino）。会場の並び、スロット・大輪・灯魚レースの遊び方と配当、毎日の福引き、景品所、コインのため方。"},
    {"id": "naoshi", "t": "灯し直し", "c": "#D98CFF", "layer": 4, "sec": [],
     "sum": "やり込んだ人の、もうひとつの道。育てたものを熾にかえ、灯宝を手に入れる。", "facts": ["5つの道を Lv50 で開く", "灯宝 6つ", "実績・灯籠・里は残る"],
     "desc": "灯し直し（/naoshi）。技・図鑑・ボス・加護を熾（おき）にかえ、熾で灯宝（ひだから）を手に入れる。消えるもの・残るもの、熾の計算、6つの灯宝、名前の ◈。"},
]
_SEC = {m.group(1): m.group(0) for m in _re.finditer(r'<section class="stratum[^"]*" id="(\w+)">.*?\n</section>', _guide_src, _re.S)}


def _clean(sec):
    sec = _re.sub(r'\n\s*<p class="depth">\d+</p>', "", sec)
    if '<div class="edge">' not in sec[:200]:
        sec = sec.replace(">\n  <div class=\"wrap\">", ">\n  <div class=\"edge\"></div>\n  <div class=\"wrap\">", 1)
    return sec


# ── 技の章 ──
_PATHS = [
    ("灯", "灯の道", "#FFAA00", "灯籠を置く・守る・灯し直す、灯喰いを倒す", ["手灯り", "仮灯（闇に一時の結界）", "光の道の足", "見回り"], "灯の化身"),
    ("夜", "夜の道", "#B46CFF", "夜を越える、闇で過ごす", ["夜目", "梟の耳（背後の敵）", "影渡り", "帰り火（家へ帰る）"], "静夜"),
    ("掘", "掘の道", "#55FFFF", "石・鉱石を掘る", ["灯脈掘り（まとめ掘り）", "鉱石の灯視", "灯の熱（その場で精錬）", "3×3 掘り"], "地脈の声"),
    ("樵", "樵の道", "#55FF55", "木を切る", ["一本切り", "巨木切り", "苗木植え", "まとめ剥ぎ"], "森の主"),
    ("耕", "耕の道", "#FFFF55", "実った作物を収穫する", ["7×7 の一斉収穫", "種まき 5×5", "自動植え直し", "上物が採れる"], "灯の恵み"),
    ("釣", "釣の道", "#3CC8C8", "魚を釣る", ["早釣り", "魚読み（釣れる灯魚の数）", "撒き餌（みんなに効く）", "魚拓"], "主の竿"),
    ("匠", "匠の道", "#FF55FF", "作る、かまど、灯籠を作る", ["整頓", "近くの箱へまとめ入れ", "携帯作業台", "背負い籠"], "灯の手入れ"),
    ("旅", "旅の道", "#FFFFFF", "遠くへ行く、新しい土地を訪れる", ["健脚", "段差越え", "受け身（落下 −75%）", "灯の翼（滑空の加速）"], "疾風"),
    ("牧", "牧の道", "#FF5555", "殖やす、手なずける、毛を刈る", ["双子", "群れ刈り", "まとめ餌やり", "呼び笛"], "牧の主"),
    ("術", "術の道", "#7C7CFF", "付呪、醸造、経験値を集める", ["経験の灯（+30%）", "魂の残り火", "金床の名人", "灯矢（光の矢）"], "灯の賢者"),
]


def _tree_demo():
    # 技の木の見方：4つの枝 × 3つの段 ＋ 奥義。状態の印を実物どおりに並べる
    st = [["ok", "ok", "go", "no"], ["ok", "go", "lock", "lock"], ["go", "lock", "lock", "lock"]]
    mark = {"ok": "✔", "go": "▶", "no": "・", "lock": "✖"}
    rows = ""
    for t in range(3):
        cells = "".join(f'<span class="tc {st[t][b]}"><i>{mark[st[t][b]]}</i></span>' for b in range(4))
        rows += f'<div class="tr"><span class="tl dot">{["一の段", "二の段", "三の段"][t]}</span>{cells}</div>'
    head = '<div class="tr th"><span class="tl"></span>' + "".join(f'<span class="tb dot">枝{n}</span>' for n in "一二三四") + "</div>"
    return f'''<div class="tree" role="img" aria-label="技の木の見本。4つの枝と3つの段、その下に奥義。">
      {head}{rows}
      <div class="tr cap"><span class="tl dot">奥義</span><span class="tc lock wide"><i>✖</i><em>三の段を2つ覚えると開く</em></span></div>
    </div>'''


def _hiwaza_sec():
    cards = "".join(f'''<div class="path" style="--c:{c}">
        <h3><span class="k">{k}</span><span class="disp">{name}</span></h3>
        <p class="grow">育つこと：{grow}</p>
        <ul>{"".join(f"<li>{x}</li>" for x in ex)}</ul>
        <p class="cap">奥義 <b>{cap}</b></p>
      </div>''' for k, name, c, grow, ex, cap in _PATHS)
    return f'''<section class="stratum s-deep" id="hiwaza">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">好きな遊びで技を育てる</h2>
    <p class="lead"><span class="kbd">/waza</span> で、いま育っている道を確認できます。技の多くは、日々の暮らしや夜を越えるために使います。</p>
    <ol class="read-steps">
      <li><b>いつも通りに遊ぶ</b>石を掘れば「掘の道」、魚を釣れば「釣の道」が育ちます。各道の上限はLv50です。</li>
      <li><b>技の種で覚える</b>レベルが1上がると種が1つ。数値が上がる38の技は、種を使わず自動で身につきます。</li>
      <li><b>伸ばしたい3つの道を「型」に選ぶ</b>選んだ道は育ちが1.5倍、技の待ち時間が10%短縮、★の伸びが1.25倍。ほかの道の強さは変わりません。型は7日に1回変更できます。</li>
    </ol>
    <h3 class="disp vh3">10の道と覚えられる技</h3>
    <div class="paths">{cards}</div>
    <h3 class="disp vh3" id="oowaza">大技：しゃがんで跳べば、道の力があふれる</h3>
    {steps([("pick", "#5AAAFF", "いつも通りに遊ぶ", "掘る・切る・釣る・戦うと、昂りがたまる"), ("bolt", "#FF7AE6", "しゃがんだまま跳ぶ", "手に持っている物の道の大技が出る"), ("people", "#6FD39A", "だれかと重ねる", "8秒以内に続けると、あとの人ほど強い")])}
    <p class="mu">つるはしなら、まわりの鉱石が星のように手もとへ。斧なら、森が波のように倒れます。10の道に2つずつ、道の Lv5 から使えます。技の種はいりません。</p>
    <a href="wiki-oowaza.html" class="wiki-band" style="margin-top:16px"><span class="wb-k dot">6.0</span><span class="wb-b"><b class="disp">大技</b><span>20の大技と段ごとの効き目、重ね方。</span></span><span class="wb-go">見る<i></i></span></a>
    <h3 class="disp vh3" id="five">技 5.0：合わせ技・熟練・秘伝・腕試し</h3>
    <div class="three">
      <div><h3 class="h3 disp">合わせ技</h3><p class="mu">ちがう道の決まった2つの技を覚えると目覚める20種。はじめは「？？？」と手がかりだけ。★で3段まで育ちます。<span class="kbd">/waza combo</span></p></div>
      <div><h3 class="h3 disp">熟練</h3><p class="mu">使う技を使うほど、粒・音・名前の色・輪・◆と、見た目が5段で育ちます。強さは変わりません。</p></div>
      <div><h3 class="h3 disp">秘伝</h3><p class="mu">技を別の形に化けさせる書、20種。深層・ボス・釣り・夜祭・腕試しで手に入り、元の形にも戻せます。<span class="kbd">/waza hiden</span></p></div>
      <div><h3 class="h3 disp">腕試し</h3><p class="mu">道ごとの10の挑戦で腕を点で測ります。並・上・達人・名人。名人には称号と秘伝書。<span class="kbd">/waza trial</span></p></div>
    </div>
    <div class="wk-bands"><a href="wiki-combo.html" class="wiki-band"><span class="wb-k dot">5.0</span><span class="wb-b"><b class="disp">合わせ技と熟練</b><span>20種の組み合わせと3段の効き目、熟練の5段。</span></span><span class="wb-go">見る<i></i></span></a><a href="wiki-hiden.html" class="wiki-band"><span class="wb-k dot">5.1</span><span class="wb-b"><b class="disp">秘伝</b><span>20種の化けた形、読み方、かけら、手に入る所。</span></span><span class="wb-go">見る<i></i></span></a></div>
    <a href="wiki-ude.html" class="wiki-band" style="margin-top:16px"><span class="wb-k dot">5.2</span><span class="wb-b"><b class="disp">腕試し</b><span>道ごとの10の挑戦。並・上・達人・名人と、ごほうび。</span></span><span class="wb-go">見る<i></i></span></a>
    <a href="wiki.html" class="wiki-band" style="margin-top:16px"><span class="wb-k dot">WIKI</span><span class="wb-b"><b class="disp">130の技を、ひとつずつ</b><span>効き目・要る Lv・技の種・気力・待ち時間。技の名前で探せます。</span></span><span class="wb-go">技 Wiki へ<i></i></span></a>
  </div>
</section>

<section class="stratum s-dusk" id="tree">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">技の木の見方。</h2>
    <p class="lead">どの道も同じ形です。4つの「枝」に3つの「段」、いちばん下に「奥義」。上の段を覚えると、その下の段が開きます。下の段ほど強く、覚えたときの演出も派手になります。</p>
    <div class="demo-tree">
      {_tree_demo()}
      <dl class="marks">
        <div><dt class="ok">✔</dt><dd><b>覚えた</b>技は光っています。段の強さは Ⅰ〜Ⅲ。</dd></div>
        <div><dt class="go">▶</dt><dd><b>いま覚えられる</b>左クリックで覚えます。</dd></div>
        <div><dt class="no">・</dt><dd><b>Lv か技の種が足りない</b>道を育てると覚えられます。</dd></div>
        <div><dt class="lock">✖</dt><dd><b>前の技が先</b>灰色で表示されます。</dd></div>
      </dl>
    </div>
    <div class="three">
      <div><h3 class="h3 disp"><span class="tag t1">〔常時〕</span></h3><p class="mu">覚えれば、いつも働く技。速く歩ける、経験値が増える、など。</p></div>
      <div><h3 class="h3 disp"><span class="tag t2">〔切替〕</span></h3><p class="mu">右クリックでオン／オフできる技。まとめ掘りや一本切りなど、いらないときは止められます。</p></div>
      <div><h3 class="h3 disp"><span class="tag t3">〔発動〕</span></h3><p class="mu">自分で使う技。主技・副技に決めて、<b>しゃがみ2回</b>／<b>しゃがんで F</b> で呼び出します。17あります。</p></div>
    </div>
  </div>
</section>

<section class="stratum s-stone" id="gauge">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">灯りで蓄えて、闇へ持ち出す。</h2>
    {stats([("lantern", "#5AAAFF", "気力", "", "技の力。灯りの中でたまる"), ("ok", "#6FD39A", "3", "つ／日", "今日の務め"), ("star", "#F2B544", "★30", "", "Lv50 の先の「極み」と「極意」"),
            ("bolt", "#E9C46A", "4,000", "／日", "ふつうに育つ量（3日分ためられる）"), ("trophy", "#F29BB8", "約1", "か月", "奥義までの目安"), ("x", "#BFC9DB", "1回目", "無料", "技の振り直し")])}
    {more("くわしく：気力・務め・極み・伸び", "<p><b>気力</b>は灯籠の灯りの中でたまり、灯籠のつながりの段が高いほど早くたまります。灯りの外ではほとんどたまりません。画面の上のバーに出ます。</p><p><b>今日の務め</b>は毎日0時に3つ（45種から、その人に合わせて）。果たすと経験値と気力、3つすべてで加護のかけら。1日1回、引き直せます。</p><p><b>極み</b>：Lv50 を超えた経験値は★になり、道ごとに★30まで（★10までは20,000、★20までは30,000、その先は40,000ごとに1つ）。番付にも出ます。</p><p><b>極意</b>：★は、道の先の「極意」を育てるのに使います（技の木の下の「極意」から）。道ごとに5つ。<b>早手</b>（その道の使う技の待ち時間 −6%ずつ）・<b>省灯</b>（気力 −6%ずつ）・<b>伸び</b>（1日に育つ量 +10%ずつ）・<b>その道だけの極意</b>（掘の道なら鉱石がもう1つ落ちる、旅の道なら落ちたときのダメージが減る、など）は★1つで1段、5段まで。4つを合わせて12段にすると<b>真髄</b>（★5つ）が開き、気力の上限 +10 と、達した実績が残ります。振り直しは何度でも無料。</p><p><b>今日の伸び</b>：道ごとに1日4,000まではふつうに育ち、その先は1割。遊べなかった日の分は3日ぶんまで貯まります。まとめ掘りや一本切りで技がいっしょに壊した分は、経験値が半分です。</p><p><b>奥義</b>には Lv と三の段2つに加えて「奥義の試練」が要ります（掘の道は鉱石3,000個、釣の道は灯魚60種、旅の道は40種の土地など）。</p><p><b>振り直し</b>：2回目からは経験値 Lv10 と24時間の待ち。</p>")}
    <p class="note cold"><b>ずるはできないようにしてあります。</b>放置（視点が5分動かない）中は育ちません。自分で置いたブロック、石の製造機、同じ場所を回る・瞬間移動では経験値が入りません。保護された場所では技も働きません。</p>
  </div>
</section>
'''


# ── 灯魚の章 ──
_RAR = [("並", 1, "#E9EEF6", "どの釣り場にもいて、いちばん多くかかる"),
        ("珍", 2, "#55FF55", "1割ほど逃げる。夜・雨などの条件つきが多い"),
        ("稀", 3, "#55FFFF", "ここからが「当たり」。かかると勝負になる"),
        ("秘", 4, "#FF55FF", "勝負が強い当たり。浮きの上に光の柱が立つ"),
        ("幻", 5, "#FFAA00", "釣り場のヌシと、灯原の伝説の魚。釣ると全体に知らされる")]
_CONDS = [("時刻", ["昼", "夜", "夜明け", "夕暮れ", "真夜中", "真昼"]),
          ("天気", ["晴れ", "雨", "雷雨"]),
          ("月", ["満月", "十三夜", "半月", "三日月", "新月"]),
          ("潮", ["満ち潮", "ふつう", "引き潮"]),
          ("季節", ["春（3〜5月）", "夏（6〜8月）", "秋（9〜11月）", "冬（12〜2月）"]),
          ("灯原だけ", ["朱月", "灯りの中", "格2〜4の灯り", "灯りの外"])]
_GROUND_ROWS = [("近場", ["spring", "brook", "shallows", "pool", "pond", "lake", "beach", "estuary", "lanternpond"]),
                ("遠出", ["offshore", "mtlake", "marsh", "mangrove", "icehole", "cavelake", "cavespring", "lush"]),
                ("秘境", ["opensea", "abyss", "darkwater", "lavapool", "endwater", "void"])]
_REACH = {"近場": "珍しい魚 ×1・灯銭 ×1", "遠出": "珍しい魚 ×1.3・灯銭 ×1.5", "秘境": "珍しい魚 ×1.7・灯銭 ×2.5"}


def _fish_sec():
    fish = HW["fish"]
    cnt = [sum(1 for f in fish if f["rarity"] == i) for i in range(6)]
    mx = max(cnt)
    rows = "".join(f'''<div class="rar" style="--c:{c}">
        <span class="rar-n"><b class="dot">{"◆" * n}<s>{"◇" * (5 - n)}</s></b><span class="disp">{name}</span></span>
        <span class="rar-count"><span class="bar"><i style="width:{cnt[n] / mx * 100:.0f}%"></i></span><b class="dot">{cnt[n]}<small>種</small></b></span>
        <p>{txt}</p>
      </div>''' for name, n, c, txt in _RAR)
    gd = {g["id"]: g for g in HW["grounds"]}
    def _gs(v):
        return "".join(f'<span title="{_E(gd[x]["how"])}">{_E(gd[x]["name"])} <small>{gd[x]["need"]}種＋ヌシ</small></span>' for x in v)
    grounds = "".join(f'<div class="cond"><dt class="dot">{k}<br><small>{_REACH[k]}</small></dt><dd>{_gs(v)}</dd></div>' for k, v in _GROUND_ROWS)
    conds = "".join(f'<div class="cond"><dt class="dot">{k}</dt><dd>{"".join(f"<span>{x}</span>" for x in v)}</dd></div>' for k, v in _CONDS)
    return f'''<section class="stratum s-deep" id="fish">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">水辺で竿を振って、灯魚を釣る</h2>
    <p class="lead">メニューの「釣り」か <span class="kbd">/isaribi</span> で図鑑を開けます。初めて釣った魚は、自動で図鑑に載ります。</p>
    <p>タラやサケの代わりに釣れるのは、全<b>{len(fish)}種</b>の灯魚。1匹ごとに名前・大きさ・値段があります。</p>
    <div class="rars">{rows}</div>
    <h3 class="h3 disp" style="margin-top:28px">釣りのひととおり</h3>
    {cards([("star", "#55FFFF", "① 当たり！", "10投に1回くらい、稀以上の魚がかかる。浮きが光って沈み、まん中に「当たり！」"),
            ("fish", "#4FD8C8", "② 勝負", "まん中の文字に合わせる。巻け！＝竿を使い続ける・ゆるめろ！＝手を止める・来るぞ！＝暴れる前ぶれ"),
            ("trophy", "#F2B544", "③ 大きさで競う", "並・大・特大・記録（灯原でいちばん）。稀・秘・幻の大きさで「今週の大物番付」"),
            ("map", "#FF55FF", "④ 遠くほど良い", "近場・遠出・秘境。遠いほど珍しい魚が出て、高く売れる。どの釣り場にも看板魚が1匹")], cols=4)}
    {_shot("isaribi-1_home.png", "釣りの入口の画面。上に釣り人の段・次にやること・手引き、下に釣る・稼ぐ・整えるの3つの区画", "入口の画面。迷ったら、まん中の「次にやること」を押せば、次の一手がわかります。")}
  </div>
</section>

<section class="stratum s-dusk" id="grounds">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">水の深さと流れで釣り場を見分ける</h2>
    <p class="lead">釣り場は全{len(HW["grounds"])}か所。<b>近場 → 遠出 → 秘境</b>の順に、珍しい魚が出やすくなり、もらえる灯銭も増えます。</p>
    <p>川の浅い所は瀬、深い所は淵。流れのない水は池や湖、海辺は浜です。舟に乗れば沖・外洋・深海まで行けます。</p>
    <dl class="conds">{grounds}</dl>
    {cards([("fish", "#4FD8C8", "竿を持つと、下に出る", "ここ（釣り場と遠さの段）・ヌシまでの数・看板魚"), ("map", "#4FD8C8", "釣り場帳", "近場・遠出・秘境の札で切りかえ。まだの釣り場はヒントつき"), ("star", "#F2B544", "看板魚", "どの釣り場にも1匹。その釣り場の、いちばん珍しい魚。23匹ぜんぶで称号「看板の釣り手」")])}
    {_shot("isaribi-3_ground.png", "釣り場「池」の画面。上に釣り場・ヌシ・いまの時間、帯の下に住む魚の札", "釣り場の画面。緑の札は、まだ釣っていないけれど、いま釣れる魚です。")}
  </div>
</section>

<section class="stratum s-deep" id="nushi">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">釣り場を極めると、ヌシが目を覚ます。</h2>
    <p class="lead">その釣り場の魚をすべて釣ると「極めた」になり、釣り場のヌシ（幻）がかかるようになります（季節の魚は数えません）。ヌシは釣り場の数だけ、{len(HW["grounds"])}匹。30匹に1匹ほど、大物との勝負で釣り上げます。</p>
    <div class="three">
      <div><h3 class="h3 disp">当たりの勝負</h3><p class="mu">稀・秘・幻とヌシは「当たり」。画面のまん中に「巻け！」が出たら竿を使い続け、「ゆるめろ！」「来るぞ！」で手を止めます。下の張りが赤のまま続くと糸が切れます。竿・糸・針を強くすると楽になります。</p></div>
      <div><h3 class="h3 disp">釣り人の段</h3><p class="mu">図鑑の種類で、見習い → 釣り人 → 一人前 → 腕利き → 名人 → 達人 → 釣りの名手 → 灯原の釣り聖 → 海と灯の主 と上がります。上がるたびに鱗のごほうび。</p></div>
      <div><h3 class="h3 disp">大きさの段と大物番付</h3><p class="mu">釣れた魚は大きさで 並・大・特大・記録（その魚の灯原でいちばん）。値も ×1・×1.5・×3・×5。稀・秘・幻の大きさで競う「今週の大物番付」は、月曜に1〜3位へ灯銭と称号。</p></div>
    </div>
    {_shot("isaribi-2_grounds.png", "釣り場帳の画面。左の色の帯が釣り場の種類、光る札が極めた釣り場", "釣り場帳。光っている釣り場は極めた釣り場で、ヌシがかかります。")}
  </div>
</section>

<section class="stratum s-dusk" id="conds">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">いつ釣るかでも、変わる。</h2>
    <p class="lead">同じ釣り場でも、夜だけ・雨の日だけ・満月だけの魚がいます。季節は現実の日本の暦です。釣り場の画面で、それぞれの魚が「いつ」釣れるかがわかります。</p>
    <dl class="conds">{conds}</dl>
    <div class="three">
      <div><h3 class="h3 disp">鱗にも、灯銭にも</h3><p class="mu">灯りの中か港の鱗とり場で、魚を「鱗」か「灯銭」に換えます。珍しいほど・大きいほど・釣ってすぐほど高値。魚の説明に「とれたての値」が出ます。並・珍はその日の灯銭の枠の中、稀・秘・幻・ヌシ・大物（当たりの魚）は、1匹 最高1,500銭で売れます（同じ種類を週に何匹も売ると、半分ずつ下がります）。当たりの魚で入る灯銭は、週に3,000銭までは満額、その先は5分の1で、最高5,000銭まで。月曜に戻ります。枠に入らない魚は、手もとに残ります。遠出・秘境に住む魚は、灯銭が ×1.5・×2.5。並・珍・稀の灯魚は重なるので、持ち物があふれにくくなりました。</p></div>
      <div><h3 class="h3 disp">釣り具・舟・餌</h3><p class="mu">鱗で竿・糸・針（大物との勝負）、浮き（何がかかったか）、魚籠を強くします。舟で沖・外洋・深海へ。餌は寄せ餌（珍しい魚）・新顔の餌（まだ釣っていない魚）・大物の餌。</p></div>
      <div><h3 class="h3 disp">今日の注文と群れ</h3><p class="mu">毎日3つの注文が届き、済むと鱗。ときどき、ある釣り場に群れが来て、珍しい魚がかかりやすくなります。焔の糸で溶岩、虚ろの浮きで虚空にも糸を垂らせます。</p></div>
    </div>
    <a href="wiki-hiuo.html" class="wiki-band" style="margin-top:28px"><span class="wb-k dot">WIKI</span><span class="wb-b"><b class="disp">灯魚図鑑</b><span>{len(fish)}種の珍しさ・大きさ・どこで・いつ（秘・幻とヌシの名前は伏せてあります）。</span></span><span class="wb-go">図鑑を見る<i></i></span></a>
    <p class="note cold"><b>放置した釣り場では、灯魚はかかりません。</b>視点が5分動かないあいだは、ふつうの魚しか釣れず、経験値も出ません。</p>
  </div>
</section>
'''


# ── 市場の章 ──
def _shot(f, alt, cap):
    return f'<figure class="ich-shot"><img src="assets/guide/{f}" alt="{alt}" width="1200" height="600" style="height:auto" loading="lazy" decoding="async"><figcaption>{cap}</figcaption></figure>'


def _ichiba_sec():
    return f'''<section class="stratum s-deep" id="ichiba">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">市場で品物を売り買いする</h2>
    <p class="lead"><span class="kbd">/ichiba</span> で開きます（メニューの「市場」からも）。サーバーは品を売りません。ほしい物は人から買い、余った物は人に売り、手が足りないときは人に頼みます。</p>
    {cards([("chest", "#6FD39A", "買う", "人が売りに出した品を、灯銭で"), ("coin", "#F2B544", "売る", "「売ります」の札を出す・「ほしい」人に渡す"), ("bell", "#5AAAFF", "頼む・手伝う", "運ぶ・建てる・手伝う。お礼は灯銭で")])}
    {_shot("ichiba-1_home.png", "市場の入口の画面。買う・売る・頼むの大きな3つの札と、下の段の財布・自分の札・受け取り箱・店・店の名前", "入口の画面。大きな3つの札が入口、下の段は道具です。")}
    <p class="note"><b>操作は、ぜんぶ画面で。</b>コマンドを覚える必要はありません。統合版は、同じ画面がボタンのフォームになり、数や値段はスライダーで決めます。チャットで打つのは、残高を見る <span class="kbd">/zeni</span> だけです。</p>
    <h3 class="disp vh3">市場と店のちがい</h3>
    <div class="tbl-wrap"><table class="stack"><thead><tr><th></th><th>市場（/ichiba）</th><th>店（/mise）</th></tr></thead><tbody>
      <tr><th>売るもの</th><td data-label="市場">預けた品を、そのまま</td><td data-label="店">自分で作った品（効き目・★・名物）・鍵・手間賃</td></tr>
      <tr><th>場所</th><td data-label="市場">どこからでも買える（出店でも）</td><td data-label="店">店の部屋の中だけ</td></tr>
      <tr><th>はじめるには</th><td data-label="市場">札を出すだけ</td><td data-label="店">部屋を作り、業種を選ぶ（1軒目は無料）</td></tr>
    </tbody></table></div>
    <p style="margin-top:14px"><b>出店。</b>入口の「出店」から、自分の灯籠の灯りか里の土地に<b>村人を1人</b>置けます。押すと、あなたの「売ります」の札が並びます。出店で買っても、市場で買っても、同じ札・同じ残りです。</p>
  </div>
</section>

<section class="stratum s-soil tex" id="zeni">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">灯銭は、日々の務めでたまる。</h2>
    <p class="lead">灯銭は市場のお金です。1日にたまる量が決まっているので、ためこみや荒稼ぎで値打ちが崩れません。</p>
    {bars([("今日の務め（技）", 10, "#5AAAFF", "1つごと・1日3つ", "+10"), ("夜祭に参加", 10, "#C79BFF", "勝つと さらに +20", "+10"), ("里の日課（里）", 5, "#E9824A", "1つごと", "+5"), ("灯喰いを退ける", 5, "#E0453A", "1日 15 まで", "+5"), ("市場のご褒美", 5, "#F2B544", "大きめの取引で", "+5")], maxv=20)}
    {stats([("coin", "#F2B544", "100", "銭", "1日にたまる上限"), ("star", "#F29BB8", "30〜", "銭", "里の週課（上限の外）"), ("trophy", "#6FD39A", "5〜50", "銭", "実績（1回きり）")])}
    <p class="mu" style="font-size:14px;margin-top:16px">はじめて来て3日（遊んだ時間5時間）までは、1日30銭まで・人に渡すのはお休み。財布の「灯銭のもらい方」を押すと、それぞれの画面へ移れます。</p>
  </div>
</section>

<section class="stratum s-dusk" id="buy">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">欲しい品の札を押して、1組買う</h2>
    {steps([("chest", "#6FD39A", "「買う」を押す", "「売ります」の札が並ぶ"), ("map", "#6FD39A", "上の段で分類", "建材・鉱石・道具・食べ物…"), ("eye", "#6FD39A", "札を押す", "売り手・値段・残り"), ("ok", "#6FD39A", "「1組買う」", "品は持ち物へ")])}
    <div class="ich-two">
      {_shot("ichiba-2_browse.png", "品の一覧。上の段に分類のタブ、札の名前に品と数と値段", "札の名前に「品 ×数 ｜ 値段」。急ぎの札は光ります。")}
      {_shot("ichiba-3_card.png", "札を詳しく見る画面。左に品、右に売り手・1組の値段・残り・ふだんの値段、下に1組買う・まとめて買うのボタン", "右の「ふだんの値段」で、高すぎないか確かめられます。")}
    </div>
    {more("くわしく：「1組」とは", "<p>札は「1組」ずつ売り買いします。たとえば石レンガ64個が1組、残り3組なら、1回の「1組買う」で64個が届きます。まとめて買うときは「まとめて買う」で組の数を選びます。</p><p>持ち物に入りきらない分は、<b>受け取り箱</b>（入口の下の段）に届きます。受け取り箱の品は消えません。</p>")}
  </div>
</section>

<section class="stratum s-rock" id="sell">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">品物を出品する2つの方法</h2>
    {cards([("coin", "#F2B544", "ほしい札に渡す（すぐ売れる）", "「これがほしい」札に、持っている品を渡すと、すぐ灯銭が届く"), ("flag", "#F2B544", "「売ります」の札を出す（自分の値段で）", "品と値段を決めて並べる。売れたら灯銭が届く")], cols=2)}
    <h3 class="disp vh3">「売ります」の札は、4歩で出せる</h3>
    {steps([("chest", "#F2B544", "何を", "持ち物から選ぶ"), ("one", "#F2B544", "いくつ", "1組の数と、組の数"), ("coin", "#F2B544", "いくら", "ふだんの値段が最初から入っている"), ("ok", "#F2B544", "確かめて出す", "文章で言い切ってくれる")])}
    <div class="ich-two">
      {_shot("ichiba-4_howmany.png", "いくつを決める画面。1組の数を 1・8・16・32・64 の札から選び、組の数を ± で決める", "1組の数は札から選ぶだけ。組の数は ± で。")}
      <div class="ich-side">
        <p class="note"><b>品は、売れるまで市場が預かります。</b>だれも買っていなければ、いつでも「下げる」で全部戻ります。期限（7日）が来たときも、残りは受け取り箱へ戻ります。</p>
        <p class="note cold"><b>手数料は 5%。</b>売れた灯銭から5%が消えます（灯銭が増えすぎないため）。里の「市の日」は手数料なし。</p>
        <p class="note"><b>値段に迷ったら、そのまま「次へ」。</b>ふだんの値段から大きく外れると「⚠ ふだんの約3倍」のように教えてくれます。</p>
      </div>
    </div>
  </div>
</section>

<section class="stratum s-deep" id="job">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">仕事を頼むときは、お礼を先に預ける</h2>
    <p class="lead">「運ぶ」「建てる・直す」「手伝う」の3種類。品を集めてほしいときは「ほしい札」のほうが早く集まります。</p>
    <div class="ich-flow">
      <div><h3 class="dot ich-flow-h" style="--c:#5AAAFF">頼む人</h3>{steps([("bell", "#5AAAFF", "頼みを出す", "お礼を預ける"), ("chat", "#5AAAFF", "引き受けた知らせ", "ゲームに届く"), ("ok", "#5AAAFF", "「受け取る」", "お礼が渡る")])}</div>
      <div><h3 class="dot ich-flow-h" style="--c:#6FD39A">手伝う人</h3>{steps([("eye", "#6FD39A", "「頼みます」の札を見る", "「引き受ける」"), ("hammer", "#6FD39A", "頼みを果たす", "運ぶ・建てる・手伝う"), ("flag", "#6FD39A", "「終わりました」", "3日で自動でお礼も")])}</div>
    </div>
    {more("くわしく：うまくいかないとき", "<p><b>引き受けた人が動かない</b>：3日たつと、頼んだ人が「引き受けた人を外す」を押せます。札はまた開きます。</p><p><b>受け取ってもらえない</b>：「終わりました」から3日たつと、お礼は自動で届きます。</p><p><b>話がちがう</b>：札の画面の「相談所へ」を押すと、札の番号つきで運営に相談できます。</p>")}
  </div>
</section>

<section class="stratum s-soil tex" id="renown">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">評判と★、店の名前。</h2>
    <p class="lead">取引が終わるたびに、お互いに★をつけ合います。★と取引の数は「評判（ありがとうの数）」になり、名前の横の印になります。評判は渡せず、買えず、減りません。</p>
    {chain(["☆", "灯", "灯灯", "灯灯灯", "✦灯の主"], "#F2B544")}
    {cards([("people", "#F2B544", "はじめての相手 +2", "知らない人との取引ほど、評判が増える"), ("house", "#F2B544", "ほかの里の人 +1", "里の外とつながるほど"), ("star", "#F2B544", "★ の数だけ", "★5 で +4、★1 は増えない")])}
    <h3 class="disp vh3">店の名前：自分の得意を名乗る</h3>
    <p>石工・大工・庭師・農家・漁師・運び屋・付呪師など16から2つまで（7日に1回変えられます）。その店の名前あての札が出ると知らせが届き、「得意な人を探す」で頼む相手を探せます。店の名前ごとの評判も数えます。</p>
  </div>
</section>

<section class="stratum s-dusk" id="shop">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">灯銭の使い道：よそおい。</h2>
    <p class="lead">灯銭で買えるのは、見た目と少しの便利さだけ。強さには関係しません。</p>
    {cards([("star", "#C79BFF", "破る", "ブロックを壊したとき"), ("path", "#C79BFF", "歩く", "足あと"), ("shield", "#C79BFF", "まとう", "立ち止まったとき"), ("sword", "#C79BFF", "倒す", "敵を倒したとき"), ("fish", "#C79BFF", "釣る", "魚が釣れたとき"), ("lantern", "#C79BFF", "灯す", "灯籠を置いたとき"), ("bolt", "#C79BFF", "降りる", "高いところから着地"), ("house", "#C79BFF", "来る", "サーバーに入ったとき")], cols=4)}
    {scale([("一般", "100〜300銭", "#C9D0DC", 2), ("上等", "600〜900銭", "#8FC3E8", 2), ("特上", "1500〜2200銭", "#B79CF2", 2), ("極上", "3000〜5000銭", "#F2B544", 2), ("季節", "その月だけ並ぶ", "#8BD18F", 1)])}
    {cards([("star", "#C9D0DC", "一般 18種", "灯の粉の色ちがい・桜・音符・蛍"), ("star", "#8FC3E8", "上等 10種", "粒を1つ添える。星屑・紅葉・火花"), ("star", "#B79CF2", "特上 10種", "粒を2つ添える。魂の灯・異界・潮"), ("star", "#F2B544", "極上 7種", "決めの形。鳳凰・狐火・天の川・大輪"), ("clock", "#8BD18F", "季節 9種", "花見・蛍火・夏祭・月見・雪見"), ("gift", "#E0453A", "今週の目玉", "場面ごとに1品、毎週かわって2割引き")], cols=3)}
    <h3 class="disp vh3">そのほかの品</h3>
    {cards([("chest", "#F2B544", "札の枠 +1", "300銭・最大10枚"), ("gift", "#F2B544", "福引き", "50銭・まだ持っていない品"), ("fire", "#F2B544", "光の花", "10銭・その場で光がひらく"), ("link", "#F2B544", "かけらの交換", "同じかけら3つ＋20銭")], cols=4)}
    <div class="ich-two">
      {_shot("ichiba-8_scene.png", "よそおいの画面。上の段で位（一般・上等・特上・極上・季節）を選び、下によそおいが並ぶ", "上の段で位を選びます。★は今週の目玉。付けているものは光ります。")}
      <div class="ich-side">
        <p class="note"><b>買う前に、ためしに見られます。</b>シフト＋クリックで5秒だけ、自分にだけ見えます。</p>
        <p class="note cold"><b>多いと感じたら、見え方を変えられます。</b>入口の「よそおいの見え方」で「少なめ」「見せない」。配信中は「配信モード」で、ほかの人のよそおいを全部かくせます。</p>
      </div>
    </div>
  </div>
</section>

<section class="stratum s-stone" id="safe">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">だまされない、なくならない。</h2>
    {cards([("lock", "#6FD39A", "先に預かる", "品もお代もお礼も、市場が預かってから"), ("eye", "#6FD39A", "ふだんの値段", "30日の真ん中の値を、札のとなりに"), ("clock", "#6FD39A", "期限で全部戻る", "7日（10銭で7日のばせる）"), ("chest", "#6FD39A", "受け取り箱", "入りきらない品は消えない"), ("shield", "#6FD39A", "大きな送金は見張り", "運営に知らせが届く"), ("book", "#6FD39A", "帳簿", "灯銭の動きは1つ残らず記録")])}
    <h3 class="disp vh3">よくある質問</h3>
    {more("灯銭はどこで見られる？", "<p>どの市場の画面でも、左上に財布があります。チャットなら <span class=\"kbd\">/zeni</span>。メニュー（<span class=\"kbd\">/menu</span>）の「市場」の札にも出ます。</p>")}
    {more("エメラルドは使える？", "<p>市場では使いません。里の屋台は、前から並んでいる品だけエメラルドのまま。新しく並べた品は灯銭になります。</p>")}
    {more("灯銭を人にあげたい", "<p>財布の「人に渡す」で、相手を選んで額を決めます。1日500銭まで。はじめて3日までの人は渡せません。</p>")}
    {more("季節が変わったら灯銭は？", "<p>灯銭も評判も、そのまま残ります。</p>")}
  </div>
</section>
'''


# ── ボスの章 ──
def _gshot(f, alt, cap):
    return f'<figure class="ich-shot"><img src="assets/guide/{f}" alt="{alt}" width="1600" height="900" style="height:auto" loading="lazy" decoding="async"><figcaption>{cap}</figcaption></figure>'


def _boss_sec():
    return f'''<section class="stratum s-deep" id="boss">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">順番に倒し、夜の先へ。</h2>
    <p class="lead"><span class="kbd">/boss</span> で開きます（メニューの「ボス」からも）。はじめの道を3段越えると開きます。前のボスを倒すと、次のボスが開きます。</p>
    {chain(["森", "地の底", "海", "ネザー", "果て", "深淵", "夜", "夜明けの境", "永夜の主"], "#FF6B6B")}
    {cards([("map", "#FF6B6B", "5つの章 × 6〜7体", "森・地の底・海・ネザー・果て。章の最後は「章の主」"), ("warn", "#B46CFF", "深淵 5体", "5つの章の主をすべて倒すと開く。1体1体がボスのボス"), ("moon", "#F2B544", "夜 1体", "深淵のあと。夜そのものが姿を2回変える"), ("sun", "#FFF1C1", "夜明けの境 6体", "夜を越えた先。章の主は夜明けの番人"), ("trophy", "#E0453A", "永夜の主", "最後のボス。制限60分・6段・姿を4回変える。のこり5分で本気")], cols=3)}
    {stats([("sword", "#FF6B6B", "5", "回", "1日に挑める数（0時に戻る）"), ("people", "#FF6B6B", "4", "人", "組で挑める人数"), ("shield", "#6FD39A", "0", "", "倒れても落とす持ち物・経験値")])}
  </div>
</section>

<section class="stratum s-soil tex" id="boss-fight">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">挑み方：画面で選んで、闘技場へ。</h2>
    {steps([("book", "#FF6B6B", "ボスを選ぶ", "/boss の章のページ"), ("one", "#FF6B6B", "ひとり か 組", "組は近くの人を誘う"), ("map", "#FF6B6B", "闘技場へ", "専用の丸い足場"), ("trophy", "#FF6B6B", "倒す", "コインと品")])}
    <p class="note"><b>倒れても、持ち物は落ちません。</b>元の場所へ戻り、その回は負けになります。場の外に出ると入口へ戻ります。闘技場ではブロックを置けず、こわせません。戦い中は羽（エリトラ）で飛べず、メイスの落下の痛手は12マスぶんまでです。</p>
    <p class="note"><b>一撃では終わりません。</b>1回の攻撃で減らせるのは、ボスの体力の12%まで。ふつうの剣や弓は届かない数字なので、どんな装備でも、技を見てよける戦いになります。</p>
    <p class="note"><b>結界の柱は、先に壊す。</b>柱があるあいだ、ボスには傷が通りにくく、体力も少しずつ戻ります。柱は剣でも弓でも壊せます。全部壊すと、45秒は次の結界が出ません。</p>
    <p class="note"><b>1人でも最後まで行けます。</b>後半のボスは防具と体力をひかえめにしてあります（12/27）。</p>
    <p class="note cold"><b>組で挑むとき。</b>誘われた人はチャットの［加わる］か <span class="kbd">/boss join 名前</span>。人数が多いほどボスの体力が増え（1人ごとに +90%）、技も速く多くなります。ボスは8秒ごとに、いちばん痛手を与えた人へねらいを変えます。呼びかけた人は <span class="kbd">/boss start</span> で待たずに始められます。</p>
  </div>
</section>

<section class="stratum s-dusk" id="boss-skill">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">攻撃の予告を見て、技をよける</h2>
    <p class="lead">見てよけるのが、こつ。体力が減ると本気になり、技がふえます。</p>
    {cards([("warn", "#E0453A", "赤い輪", "足もとを叩く。輪の外へ"), ("bolt", "#F2B544", "光る", "突進が来る。横へ"), ("eye", "#C9D0DC", "白い輪", "入ると遅くなる"), ("bolt", "#5AAAFF", "青い印", "落雷。印から離れる"), ("link", "#B46CFF", "紫の輪", "引きよせられる"), ("fire", "#FF9A3C", "橙の輪", "火の床"), ("map", "#9CA3AF", "灰色の輪", "落石"), ("moon", "#9C8CFF", "うなり声", "闇がくる"), ("star", "#FFFFFF", "白く広がる輪", "跳んでよける")], cols=3)}
    <h3 class="disp vh3">新しい技（12種）</h3>
    {cards([("bolt", "#FFE040", "黄色い線", "光線。線から横へ"), ("sword", "#FF8820", "橙の扇", "なぎ払い。扇の外か、後ろへ"), ("warn", "#E0453A", "跳ぶ＋赤い輪", "跳びかかり。輪から出る"), ("warn", "#FF5050", "頭の上の赤い印", "時限の印。印の人は仲間から離れる"), ("people", "#F2B544", "金の輪", "分け合い。みんなで入るほど軽い"), ("link", "#9CA3AF", "鎖", "ボスから離れて切る"), ("shield", "#60D0FF", "結界の柱", "柱があるあいだ、ボスに傷が通りにくい。先に壊す"), ("eye", "#A0E8FF", "水色の輪", "凍てつく息。輪から出る"), ("moon", "#B46CFF", "紫に光る", "はね返し。攻めると返ってくる"), ("star", "#B040FF", "紫の玉", "追う玉。走って逃げる"), ("map", "#40FF60", "緑のすき間", "光の壁。すき間を通る"), ("fire", "#CC0000", "暗い赤の輪", "吸い取り。輪から出る")], cols=3)}
    <p class="note"><b>のこり1分で本気</b>（最後のボスはのこり5分で、もっと強く）。速さと攻めが上がります。<b>段が変わるときは、2.5秒くずれる</b>（動かず、痛手が通りやすい攻めどき）。</p>
    <h3 class="disp vh3">必殺技：画面に「必殺「○○」」</h3>
    {cards([("shield", "#6FD39A", "緑の輪に逃げこむ", "輪の中にいれば、ほとんど受けない"), ("sword", "#FF6B6B", "ためている間に攻めて止める", "ゲージぶん攻めると止まり、ボスは数秒動けない")], cols=2)}
  </div>
</section>

<section class="stratum s-rock" id="boss-drop">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">倒すほど、いい品が落ちる。</h2>
    {stats([("chest", "#F2B544", "100", "%", "ボスの素材（○○の核 など）"), ("gift", "#B79CF2", "10", "%", "そのボスだけの品（章の主 6%・最後 3%）"), ("star", "#F29BB8", "1", "%", "とてもまれな称号")])}
    {scale([("緑", "森", "#6FD39A", 1), ("青", "地の底", "#5AAAFF", 1), ("紫", "海", "#B79CF2", 1), ("橙", "ネザー", "#FF9A3C", 1), ("赤", "果て", "#E0453A", 1), ("虹", "深淵・最後", "#F2B544", 1)])}
    <div class="ich-two">
      {_gshot("boss-2_drop.webp", "落とすものの確率と、むずかしいの説明", "素材は必ず落ちる。集めれば、運が悪くても品が手に入ります。")}
      <div class="ich-side">
        <p class="note"><b>交換所。</b>素材を集めて、ボスの画面の「交換所」で、そのボスの品と交換（ふつう20個・章の主30・最後40）。</p>
        <p class="note cold"><b>むずかしい。</b>一度倒したボスだけ。体力1.5倍・攻め1.3倍・技が速い。そのかわり品が2倍、★つきの品（効き目が1段強い・持ち主だけに効く）も落ちます。</p>
        <p class="note"><b>受け取り待ち。</b>持ち物に入らない品は、ボスの画面の左上にたまります。</p>
        <p class="note cold"><b>今週の強敵。</b>月曜ごとに1体（章の主と最後のボスはのぞく）。加護が2つつくかわりに、コイン2倍・素材 +3・品が2倍落ちます。ボスの画面の上のまん中。</p>
        <p class="note"><b>加護。</b>むずかしいでは、ボスに加護が1つつきます（硬い・速い・再生・雷・分身・火の足あと・怒りやすい・地雷・結界・鎖）。</p>
      </div>
    </div>
    {more("くわしく：倒したときにもらえるもの", "<p>コイン（はじめて倒したときは3倍）と今週の点。章の主は称号つき。灯原ではじめて倒した人は、みんなに知らされます。ボスの画面には、ひとり・組それぞれのいちばん速い記録が残ります。</p><p>1日5回を使いきったら、カジノのコイン300枚で1回ふやせます（1日5回まで）。</p>")}
  </div>
</section>
'''


# ── 灯し直しの章 ──
def _naoshi_sec():
    return f'''<section class="stratum s-deep" id="naoshi">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">灯し直す前に、失うものを確認する</h2>
    <p class="lead">10の道のうち5つを Lv50 にすると、<span class="kbd">/naoshi</span> が開きます（メニューの「灯原の歩み」からも）。育てたものを<b>熾（おき）</b>にかえ、熾で<b>灯宝（ひだから）</b>を手に入れます。</p>
    {steps([("book", "#D98CFF", "見積もり", "消えるもの・もらえる熾"), ("warn", "#E0453A", "2回押す", "統合版は「灯し直す」と打つ"), ("star", "#F2B544", "熾を受け取る", "1,200〜2,400"), ("gift", "#D98CFF", "灯宝を選ぶ", "1つ 1,200 熾")])}
    {cards([("warn", "#E0453A", "消えるもの", "技（道の Lv・★・極意・技）・灯魚図鑑（季節の魚は残る）・紋の図鑑・倒したボス・加護の Lv"), ("shield", "#6FD39A", "残るもの", "実績・位・称号・灯籠と光の道・里・灯銭・持ち物ぜんぶ（刻んだ紋も、ボスの品も）")], cols=2)}
    {stats([("star", "#F2B544", "1", "つ", "線に届いた人がもらえる灯宝（最低）"), ("star", "#D98CFF", "2", "つ", "とことんやり込んだ人（1回の上限）"), ("path", "#6FD39A", "+10", "%", "灯し直すたびに道の伸びが速く（+30% まで）")])}
    {more("くわしく：熾の計算", "<p>道の Lv 1つで2、★1つで5、灯魚1種で2、紋1種で3、ボス1体で15（むずかしい25）、加護の Lv 1つで10。合計が熾になります。線に届いた人は最低1,200、1回の上限は2,400。使わなかった熾は、次の灯し直しの分と足せます。次の灯し直しは30日あと。</p>")}
  </div>
</section>

<section class="stratum s-dusk" id="hidakara">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">灯宝：持った瞬間に、遊び方が変わる。</h2>
    {cards([("sword", "#FF6B6B", "夜断ち（剣）", "攻撃力ネザライト+6、夜の敵に2倍。前の敵をまとめて斬る。しゃがんで右クリックで、まわりの敵を吹き飛ばして止める"),
            ("shield", "#F2B544", "灯衣（胸当て）", "敵からのダメージ −25%、夜の敵からは −40%。落ちてもけがをしない。倒れそうなとき1回だけ耐える"),
            ("map", "#5AAAFF", "千手（道具）", "掘るものに合わせて、つるはし・斧・シャベル・くわに変わる。効率Ⅶ・壊れない。しゃがんで3×3、木は1本まるごと"),
            ("lantern", "#FFD98A", "携え灯", "持っているだけで、まわり6ブロックが灯りの中。右クリックで5分間、半径16の大きな灯り"),
            ("path", "#6FD39A", "渡り羅針", "灯渡りの待ち時間なし。どこからでも名前つき灯籠・家・里・はじまりの場所へ3秒"),
            ("moon", "#D98CFF", "夜翔け（沓）", "足が速く、ジャンプ2回で空を飛べる（灯りの中でたまる・3分）。しゃがんで跳ぶと10ブロック上へ")], cols=3)}
    <p class="note"><b>本人だけの品。</b>渡せない・売れない・箱に入れられない・倒れても手元に残る。なくしたら画面から受け取り直せます。</p>
    <p class="note cold"><b>ずるくならないように。</b>夜祭ではふつうの道具になり、ボスでは力が半分。人には効きません。6つそろったら、熾で磨けます（3段まで）。灯し直した人の名前には <b style="color:#FF55FF">◈</b> がつきます。</p>
  </div>
</section>
'''


# ── カジノの章 ──
def _casino_plan():
    def X(lx):
        return (lx + 13) * 20 + 10

    def Y(lz):
        return (25 - lz) * 20

    r = ['<rect x="10" y="20" width="520" height="440" rx="6" fill="#1a1426" stroke="#D98CFF" stroke-width="3"/>']
    r.append(f'<rect x="{X(-2)}" y="{Y(2) - 4}" width="100" height="8" fill="#E9C46A"/><text x="270" y="{Y(2) + 24}" text-anchor="middle" font-size="15" fill="#E9C46A">入口</text>')
    for lx, t, c in [(-6, "福引き", "#F2B544"), (6, "景品所", "#6FD39A")]:
        r.append(f'<rect x="{X(lx) - 10}" y="{Y(2) - 30}" width="20" height="20" fill="{c}"/><text x="{X(lx)}" y="{Y(2) - 38}" text-anchor="middle" font-size="13" fill="{c}">{t}</text>')
    cols = ["#E0453A", "#3C6FE0", "#5BD34A", "#F2C230"]
    for i, lx in enumerate([-4, -2, 2, 4]):
        r.append(f'<rect x="{X(lx) - 9}" y="{Y(4) - 9}" width="18" height="18" fill="{cols[i]}"/>')
    r.append(f'<text x="270" y="{Y(4) + 4}" text-anchor="middle" font-size="12" fill="#C9D0DC">大輪の札</text>')
    r.append(f'<circle cx="270" cy="{Y(12)}" r="92" fill="none" stroke="#E0453A" stroke-width="40" stroke-dasharray="24 24"/><circle cx="270" cy="{Y(12)}" r="92" fill="none" stroke="#3C6FE0" stroke-width="40" stroke-dasharray="24 24" stroke-dashoffset="24"/>')
    r.append(f'<circle cx="270" cy="{Y(12)}" r="114" fill="none" stroke="#E9C46A" stroke-width="4"/><text x="270" y="{Y(12) + 7}" text-anchor="middle" font-size="22" font-weight="700" fill="#F2B544">大輪</text>')
    for side in (-1, 1):
        for k in range(3):
            lz = 5 + k * 6
            r.append(f'<rect x="{X(12 * side) - 14}" y="{Y(lz) - 46}" width="28" height="92" rx="3" fill="#2a1f3d" stroke="#D98CFF" stroke-width="2"/>')
        r.append(f'<text x="{X(12 * side) - side * 34}" y="{Y(11) + 5}" text-anchor="middle" font-size="13" fill="#D98CFF" transform="rotate({side * 90} {X(12 * side) - side * 34} {Y(11)})">スロット</text>')
    for side in (-1, 1):
        for lz in (5, 11, 17):
            r.append(f'<rect x="{X(7 * side) - 9}" y="{Y(lz) - 9}" width="18" height="18" rx="3" fill="#5BD34A"/>')
        r.append(f'<text x="{X(7 * side)}" y="{Y(17) + 26}" text-anchor="middle" font-size="12" fill="#5BD34A">遊技卓</text>')
        for lz in (20.3, 22.3):
            r.append(f'<rect x="{X(12 * side) - 14}" y="{Y(lz) - 12}" width="28" height="24" rx="3" fill="#2a1f3d" stroke="#D98CFF" stroke-width="2"/>')
    for i, lz in enumerate([20, 21, 22, 23]):
        r.append(f'<rect x="{X(-10) - 10}" y="{Y(lz) - 8}" width="{X(10) - X(-10)}" height="16" fill="#0c0a12" stroke="{cols[i]}" stroke-width="1.5"/><rect x="{X(-10) - 10}" y="{Y(lz) - 8}" width="20" height="16" fill="{cols[i]}"/>')
        r.append(f'<rect x="{X(-9 + i * 2) - 8}" y="{Y(19) - 8}" width="16" height="16" fill="{cols[i]}"/>')
    r.append(f'<rect x="{X(10) - 10}" y="{Y(23) - 8}" width="20" height="80" fill="#fff"/><text x="{X(10) - 20}" y="{Y(19) + 5}" text-anchor="end" font-size="13" fill="#4FD8C8">灯魚レース</text>')
    return '<svg class="cz-plan" viewBox="0 0 540 470" role="img" aria-label="会場を上から見た図">' + "".join(r) + '</svg>'


def _casino_sec():
    return f'''<section class="stratum s-deep" id="casino">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">会場に入って台を選ぶ</h2>
    <p class="lead">「はじめの道」をすべて終えると、Java版でも統合版でも同じ会場で遊べます。</p>
    <ol class="read-steps">
      <li><b>会場に行く</b>メニューの「カジノの会場へ」か <span class="kbd">/casino</span> を選び、3秒間その場で待ちます。移動は30秒に1回です。</li>
      <li><b>遊びたい台を右クリック</b>遊び方と配当は、台の上の光る看板と、近づくと画面下に出る案内で確認できます。</li>
      <li><b>元の場所に戻る</b>入口の上の絵を右クリックするか、もう一度 <span class="kbd">/casino</span> を使います。</li>
    </ol>
    <div class="ich-two">
      {_casino_plan()}
      <div class="ich-side">
        {cards([("flag", "#E9C46A", "入口の壁", "左に毎日の福引き、右に景品所"), ("coin", "#D98CFF", "まん中", "手前に大輪の札、その奥に大輪"), ("star", "#D98CFF", "両わき", "スロット10台（10・100・1000）"), ("ok", "#5BD34A", "大輪の左右", "緑の遊技卓6つ（何人でも同時に）"), ("fish", "#4FD8C8", "いちばん奥", "灯魚レースの4本の水路")], cols=1)}
      </div>
    </div>
    {stats([("coin", "#F2B544", "500", "枚", "毎日もらえるコイン"), ("star", "#D98CFF", "2,000", "枚", "ふだんの遊びで1日にたまる上限（1回40）"), ("lock", "#C9D0DC", "0", "", "灯銭との交換（できません）")])}
    <p class="note cold"><b>コインは遊び専用です。</b>灯銭とは交換できず、人にも渡せません。会場は運営のほかはこわせません。</p>
  </div>
</section>

<section class="stratum s-dusk" id="slot">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">スロット：赤い印の段で、そろえる。</h2>
    {steps([("one", "#D98CFF", "台を右クリック", "1回 10・100・1000"), ("eye", "#D98CFF", "リーチ", "2つそろうと最後がゆっくり"), ("clock", "#D98CFF", "ひと呼吸", "音も光も止まって…"), ("trophy", "#D98CFF", "当たり", "和音とコインの噴水")])}
    <div class="ich-two">
      {_gshot("casino-1_slot.webp", "スロットの遊び方：回す・リーチ・ひと呼吸・当たり、と灯り時間のメーター", "当たりは、赤い印のある、まん中の段だけ。")}
      <div class="ich-side">
        <p class="note"><b>左からそろうと当たり。</b>2つでも少し当たり、3つで大きく。<b>灯籠が3つ</b>そろうと、積み立てがまるごともらえます。</p>
        <p class="note"><b>灯り時間。</b>回すたびにメーターがたまり、満ちるか（300回）、たまにいきなり始まります。8回無料で、ほとんど当たります。</p>
      </div>
    </div>
  </div>
</section>

<section class="stratum s-deep" id="taku">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">遊技卓の7種目は何人でも同時に遊べる</h2>
    <p class="lead">会場の大輪の左右にある<b>緑の台</b>を右クリック（<span class="kbd">/casino asobi</span>・カジノの画面の「遊技卓」からも）。ひとりずつの画面で遊ぶので、会場がこんでいても待ちません。賭ける額は 10・100・500・1,000・5,000。</p>
    {cards([("gift", "#F2B544", "宝箱", "3つから1つ。×2.4・×0.5・空っぽ"), ("book", "#F4F1EA", "けずり札", "同じ絵が3つで当たり。灯籠×3 は ×20"), ("warn", "#B46CFF", "灯喰い探し", "20マスに灯喰い3つ。開けるほど倍、いつでも降りる"), ("lantern", "#F2B544", "灯籠あげ", "上がるほど倍。消える前に「降りる」（最大 ×100）")], cols=4)}
    {cards([("path", "#5AAAFF", "塔のぼり", "3つの扉のうち1つが外れ。8階で ×24"), ("star", "#F4F1EA", "玉おとし", "8段の釘。はしの受けは ×9"), ("coin", "#E0453A", "大小", "サイコロ3つ。×1.95・ぞろ目 ×34")], cols=3)}
    <p class="note"><b>どれも、戻りはだいたい 95〜97%。</b>運しだいの遊びです。大きく当たると（×15 より上）、みんなに知らせが出ます。灯籠あげ・灯喰い探し・塔のぼりは、画面を閉じるとそのときの倍で降ります。統合版は、同じきまりをフォームで（灯籠あげは、降りる倍を先に選ぶ）。</p>
  </div>
</section>

<section class="stratum s-stone" id="kai">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">会員の位と、今日の遊び。</h2>
    <p class="lead">遊ぶほど、もらえるものが増えます。カジノの画面の左下に会員の位、右下に今日の遊び。</p>
    <div class="tbl-wrap"><table><thead><tr><th>会員の位</th><th>賭けた合計</th><th>毎日のコイン</th><th>福引き</th><th>週の戻り</th></tr></thead><tbody>
      <tr><th>灯客</th><td class="n">0</td><td class="n">500</td><td class="n">1日1回</td><td class="n">—</td></tr>
      <tr><th>常連</th><td class="n">3万</td><td class="n">650</td><td class="n">1日1回</td><td class="n">2%</td></tr>
      <tr><th>上客</th><td class="n">20万</td><td class="n">800</td><td class="n">1日2回</td><td class="n">3%</td></tr>
      <tr><th>旦那</th><td class="n">100万</td><td class="n">1,000</td><td class="n">1日2回</td><td class="n">5%</td></tr>
      <tr><th>大旦那</th><td class="n">500万</td><td class="n">1,250</td><td class="n">1日3回</td><td class="n">7%</td></tr>
      <tr><th>灯原の豪客</th><td class="n">2,000万</td><td class="n">1,500</td><td class="n">1日3回</td><td class="n">10%</td></tr>
    </tbody></table></div>
    <p class="mu" style="margin-top:8px">週の戻り＝その週に負けた分の何%かが、月曜に戻ります。上客から、位の称号ももらえます。</p>
    {cards([("book", "#F2B544", "今日の遊び", "毎日3つの目当て。果たすと 400〜800 コイン"), ("gift", "#F29BB8", "3つそろえる", "+1,500 コインと福引き券"), ("star", "#5BD4F0", "灯の大当たり", "遊技卓のどの賭けにも、積み立ての半分が当たる見こみ"), ("trophy", "#E9C46A", "倍の番付", "週でいちばん大きい倍。3位まで称号と 3万・1.5万・7,500")], cols=4)}
    <p class="note">目当ての例：スロットを20回・遊技卓で3種類・×5より大きく当てる・灯籠あげを×2以上で降りる・塔のぼりで4階・灯魚レースに2回賭ける など（12種から毎日3つ）。</p>
  </div>
</section>

<section class="stratum s-rock" id="wheel">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">大輪：みんなで回す、光の輪。</h2>
    {cards([("coin", "#E0453A", "赤 ×2.2", "24マス中10"), ("coin", "#3C6FE0", "青 ×2.2", "24マス中10"), ("coin", "#5BD34A", "緑 ×7.5", "24マス中3"), ("coin", "#F2C230", "金 ×22", "24マス中1")], cols=4)}
    <div class="ich-two">
      {_gshot("casino-2_wheel.webp", "大輪の色と倍率、毎日の福引き、景品所", "色の札を右クリックで100、しゃがんで1000。")}
      <div class="ich-side">
        <p class="note"><b>最初の賭けから20秒で回ります。</b>上のバーに残りの秒と、色ごとの賭けの合計。だんだん遅くなって、止まる直前にひと呼吸。金なら会場じゅうが光ります。</p>
        <p class="note cold">1回に賭けられるのは 50,000 まで。いくつの色に分けて賭けてもかまいません。</p>
      </div>
    </div>
  </div>
</section>

<section class="stratum s-soil tex" id="race">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">灯魚レース：1着を、当てるだけ。</h2>
    <p class="lead">会場のいちばん奥、4本の水路を4匹の灯魚が泳ぎます。当たると <b>×3.7</b>。会場にいるみんなで、同じレースを見て応援します。</p>
    {cards([("fish", "#E0453A", "赤鯛", "いちばん左の札"), ("fish", "#3C6FE0", "青鰭", ""), ("fish", "#5BD34A", "若竹", ""), ("fish", "#F2C230", "金鱗", "いちばん右の札")], cols=4)}
    {steps([("fish", "#4FD8C8", "魚を選ぶ", "水路の手前の色の札"), ("coin", "#4FD8C8", "賭ける", "右クリック 100・しゃがんで 1000"), ("clock", "#4FD8C8", "20秒後にドン", "3・2・1の合図"), ("trophy", "#4FD8C8", "1着なら ×3.7", "水路が光って花火")])}
    <p class="note"><b>どの魚も、1着になる見こみは同じ（4分の1）。</b>調子はレースの中でふらふら変わるので、抜きつ抜かれつ。画面の下に、先頭と「自分の魚は何番手」が出ます。ゴールの前に、ひと呼吸。</p>
  </div>
</section>

<section class="stratum s-stone" id="prize">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">福引きと景品所。</h2>
    {cards([("gift", "#F2B544", "毎日の福引き", "1日1〜3回無料（会員の位で）。100〜20,000コイン"), ("star", "#F29BB8", "カジノだけのよそおい 8つ", "金貨の足あと・黄金の輪・大当たりの登場 など。2万〜10万"), ("lantern", "#FFD640", "灯りの色 3つ", "金運・福色・幸運。5万〜15万"), ("trophy", "#F2B544", "高い称号", "灯の大旦那 100万・黄金の手 300万・幸運の化身 800万"), ("chest", "#F2B544", "福引き券・大花火", "500・5,000"), ("lantern", "#F2B544", "灯籠の上限 +1", "最大 +20。1万〜8万コイン"), ("chest", "#F2B544", "市場の札の枠 +1", "1万コイン"), ("house", "#F2B544", "里・みんなの目標に奉納", "10枚で1"), ("fire", "#F2B544", "ふるまい花火", "まわりのみんなにお祝い"), ("star", "#F2B544", "称号", "遊び人・勝負好き・勝負師・大勝負師")])}
    <h3 class="disp vh3">よくある質問</h3>
    {more("コインはどこで見られる？", "<p><span class=\"kbd\">/casino coin</span> で残り、<span class=\"kbd\">/casino screen</span> で画面。会場の上のバーにも出ます。</p>")}
    {more("会場がない／遠い", "<p><span class=\"kbd\">/casino</span> で、いちばん近い会場へ移動します。ボスの闘技場からは移動できません。</p>")}
    {more("統合版でも遊べる？", "<p>はい。台や札をタップするだけで、絵の看板も同じに見えます。しゃがむ（1000賭け）は、スニークのボタンを押したままタップ。</p>")}
  </div>
</section>
'''


def _mise_sec():
    kinds = [
        ("食べ物屋", "#F2B544", "かまど（焚き火・燻製器も）1・席 2", "出かける前の支度", "定食／弁当／大皿"),
        ("薬屋", "#6FD39A", "醸造台 1・大釜 1", "危ないときの一手", "飲み薬／塗り薬／投げ薬"),
        ("酒場", "#D98CFF", "樽 1・席 4", "みんなで出かける景気づけ", "杯／樽（8杯）／祝い酒"),
        ("服屋", "#F29BB8", "織機 1・防具立て 1", "着ているあいだ効く服", "上着／帽子・はかま・履物／ひとそろい"),
        ("釣具屋", "#4FD8C8", "樽 1・水 1", "釣りの支度", "餌／仕掛け／撒き餌"),
        ("鍛冶屋", "#C9D0DC", "金床 1・砥石 1", "武器と道具", "鍛える・紋／研ぎ／銘入れ"),
        ("温泉", "#5AAAFF", "水 4・焚き火かかまど 1", "傷・弱り・腹が戻る", "湯／湯の素／湯めぐり札"),
        ("宿", "#E9824A", "ベッド 2", "弱りが消える", "泊まる／上の部屋／朝ごはん付き"),
        ("よろず屋", "#B7D36F", "チェスト 2", "建材・素材・飾り", "持ちこみの品／詰め合わせ／引き札"),
        ("からくり工房", "#E9C46A", "作業台 1・チェスト 1", "装置を動かす鍵", "回数の鍵／時限の鍵"),
        ("素材屋", "#FFD98A", "作業台 1・砥石 1", "品に仕込む素材", "並／良／珍（格4で極）"),
    ]
    rows = "".join(f'<tr><th style="color:{c}">{n}</th><td data-label="部屋に要る物">{need}</td><td data-label="ひとことで">{what}</td><td data-label="格1／格2／格3で作れる">{sp}</td></tr>' for n, c, need, what, sp in kinds)
    import json as _sj
    soz = _sj.loads((pathlib.Path(__file__).parent / "data" / "sozai.json").read_text(encoding="utf-8"))
    rk = [("並", "#E6E9EF"), ("良", "#8BD18F"), ("珍", "#8FC3E8"), ("極", "#F2B544")]
    sozai = "".join(more(f'{t["do"]}：{t["when"]}（〜{t["end"]}）', f'<p class="mu">{t["note"]}</p><div class="tbl-wrap"><table class="stack"><thead><tr><th>素材</th><th>位</th><th>起きること</th></tr></thead><tbody>' + "".join(f'<tr><th style="color:{rk[r][1]}">{n}</th><td data-label="位">{rk[r][0]}</td><td data-label="起きること">{e}</td></tr>' for r, n, e in t["items"]) + '</tbody></table></div>') for t in soz)
    return f'''<section class="stratum s-deep" id="mise">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">建てた部屋が、そのまま店になる。</h2>
    <p class="lead"><span class="kbd">/mise</span>（メニューの「店」）で、だれでも自分の店を開けます。売り買いは<b>その店の部屋の中だけ</b>。買った品の効き目は、どこでも使えます。組み立てた品のほか、<b>店に合う品を持ちこんで</b>売ることもできます。</p>
    {steps([("flag", "#F0C35A", "店を開く", "名前と種類を決める（1軒目は無料）"), ("house", "#F0C35A", "部屋を店にする", "部屋の中で「ここを店に」"), ("chest", "#F0C35A", "売り台を決める", "ブロックを見て「売り台にする」"), ("book", "#F0C35A", "品を並べる", "組み立てる・持ちこむ"), ("coin", "#F0C35A", "客が来る", "店の人がいなくても買える")])}
    {cards([("lantern", "#F2B544", "置ける場所", "自分の灯籠の灯りの中か、自分の里の土地"), ("people", "#6FD39A", "1人3軒まで", "1軒目は無料・2軒目 3,000銭・3軒目 10,000銭（たたんでも戻らない）"), ("star", "#F29BB8", "店の格 1〜5", "部屋の広さ・設備・売上の点で上がる。あといくつかは「店のようす」に"), ("warn", "#E0453A", "休み", "要る物をこわす・土地がなくなると売れない。直せば戻る")], cols=4)}
    <div class="ich-two">
      <p class="note"><b>品は、自分で組み立てる。</b>土台（パン・焼き魚・革の服など）に材料を4つまで入れると、材料の組み合わせで効き目が決まります。名前・説明・名前の色・光らせる・見た目（270種）も自分で決められ、一度作った品は品書きに残ります。</p>
      <p class="note"><b>店の得手。</b>どの店にも、生まれつき<b>点が2倍になる材料が2つ</b>あります（店ごとにちがい、選び直せません）。同じ材料でも、店によってできる品が変わります。</p>
    </div>
    <p class="note"><b>帳場は6枚の札。</b>品を作る・品書き・店のようす・店番・店員・決めごと。押せばすぐその操作です。<b>次にすることの札が光る</b>ので、光る札を順に押せば店が開けます（ここを店に → 売り台にする → 品を作る → 開ける）。品書きでは<b>シフト＋クリックでその品をすぐ足せます</b>。</p>
    <p class="note"><b>持ちこみの品。</b>帳場の「品を並べる」（服屋などは品書きの下の段）で、手に持った品をそのまま並べて売れます（シフトで、持ち物の同じ品を全部）。並べられるのは<b>その店に合う品だけ</b>で、種類は店の格1で3種〜格5で15種。なんでも・どこからでも売り買いしたいときは<a href="guide-ichiba.html">市場</a>へ。</p>
    <p class="note cold">店の品は市場の札には出せません。売れた灯銭は店の財布へ（市場と同じく 5% が消えます）。30日だれも来ない店（主がその店に来ず、帳場も開かない）は閉じます。7日前から主に知らせます。</p>
  </div>
</section>

<section class="stratum s-soil tex" id="sodateru">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">作るほど、腕が上がる。</h2>
    <p class="lead">同じ品でも、作った人の腕で<b>★</b>がつきます。鍛冶屋では武器・道具・防具を<b>+5</b>まで鍛えられます。</p>
    {cards([("star", "#F2C230", "品の★（1〜3）", "作るたびに腕（作った数）で決まる。★2は時間1.15倍・★3は1.3倍"), ("flag", "#E9824A", "名物", "店の看板の品。客の画面のいちばん上に出て、★が出やすい（格で1〜3つ）"), ("hammer", "#C9D0DC", "鍛える +1〜+5", "鉄・金・ダイヤ・ネザライトのかけらと手間賃。失敗しても品は壊れない"), ("trophy", "#F2B544", "鍛えた品", "武器は攻め +0.5／段、防具は受ける傷が減る（30%まで）、どれも傷みにくい")], cols=4)}
    <h3 class="disp vh3">売り方を決める</h3>
    {cards([("chest", "#6FD39A", "まとめ売り", "「3つで25銭」のように、まとめると安く"), ("moon", "#9C8CFF", "時間の値段", "夜だけ・昼だけ、店の品をみんな割り引く"), ("bell", "#E0453A", "今日の目玉", "1品を、1日の数まで割り引く（格2から）"), ("heart", "#F29BB8", "上得意", "20回以上使った人への割引（常連は5回〜）")], cols=4)}
    <h3 class="disp vh3">頼んで作ってもらう</h3>
    {steps([("book", "#F0C35A", "品を頼む", "客の画面の下。品・数・★・灯銭・期限"), ("coin", "#F0C35A", "市場が預かる", "店が断る・期限切れなら、そのまま戻る"), ("hammer", "#F0C35A", "店が作って渡す", "帳場の「頼まれごと」"), ("gift", "#F0C35A", "どこでも受け取る", "/mise の「頼んだ品」")])}
    <h3 class="disp vh3">仕入れ：店が材料を買い取る</h3>
    {steps([("chest", "#6FD39A", "手に持って札を出す", "帳場の「仕入れ」。値段と数を書く"), ("coin", "#6FD39A", "市場が預かる", "値段×数。やめると残りが戻る"), ("bell", "#6FD39A", "客が売りに来る", "客の画面の「店に売る」（部屋の中で）"), ("gift", "#6FD39A", "届いた品を受け取る", "札を押すと受け取れる")])}
    <p class="note"><b>店は作り手の看板、市場は取引所。</b>店が買い取るのは、<b>その店で使う品だけ</b>です（作る店は材料、並べる店は並べられる品）。名前や飾りのない、ふつうの品だけ。札は格で2〜6枚、1枚で買う数は 64×格まで。売った人には灯銭が渡ります（手数料5%が消える）。ほかの品を売りたいときは、市場の「買います」へ。</p>
    <div class="ich-two">
      <p class="note"><b>店の声。</b>店を使った人は、評判の★と一緒に<b>ひとこと</b>（40字）を残せます。店の人は返事ができます。</p>
      <p class="note"><b>格の得。</b>格2で今日の目玉、格3で名物2つ、格4で得意を2つ・鍛える+5、格5で名物3つ。「店のようす」で一覧が見られます。売り切れの品は「入ったら知らせて」を頼めます。</p>
    </div>
  </div>
</section>

<section class="stratum s-dusk" id="kinds">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">店は11種類。格が上がると、作れる物がふえる。</h2>
    <p class="lead">足りない物は、店の画面に ✕ で出ます。要る物を<b>多く置くほど腕が上がり</b>ます（金床が多い鍛冶屋は紋が安い・湯が広い温泉は早く戻る など）。</p>
    <div class="tbl-wrap"><table class="stack"><thead><tr><th>種類</th><th>部屋に要る物</th><th>ひとことで</th><th>格1／格2／格3で作れる</th></tr></thead><tbody>{rows}</tbody></table></div>
    <p class="mu" style="margin-top:8px">どの店も、ほかに「売り台」を1つ決めます。得意を選ぶと、その効き目が強く（1.5倍など）なります。選び直しは7日に1回。どの店でも、業種に合う品なら持ちこんで並べられます（食べ物屋＝食べ物・飲み物、鍛冶屋＝武器・道具・防具、釣具屋＝釣り具・魚・舟、服屋＝服・布・染料・旗、薬屋＝薬と材料、よろず屋＝建材・素材・飾り）。</p>
    <h3 class="disp vh3">食べ物屋・薬屋・酒場は、使う場面で選ぶ</h3>
    {cards([("fire", "#F2B544", "出かける前は、食べ物屋", "5〜20分。腹持ち・掘るのが速い・運・経験 など。効く食事は1つだけ"), ("heart", "#6FD39A", "危ないときは、薬屋", "30〜90秒。手当て・体力・守り・姿を消す。深い傷も治る"), ("people", "#D98CFF", "みんなで行くなら、酒場", "2〜8分。飲むと、まわりの人にも効く")], cols=3)}
    <p class="mu" style="margin-top:8px">30の効き目は、この3つの店のどれか1つだけが持ちます。食事と杯は、倒れても、出入りしても消えません。作る画面の「だれのため？」で場面を選ぶと、合う材料が入ります。</p>
    <div class="ich-two">
      <p class="note"><b>町の注文。</b>毎日「掘りに行く日に、弁当を3つ」のような注文が届きます。お礼は売上の点と珍しい材料。今日の町の好みも1日1つ。食べ物屋・薬屋・酒場・服屋・釣具屋だけです。</p>
      <p class="note"><b>看板の品。</b>格4で、名前も見た目も自分で決めた品を1つ作れます。一覧と客の画面のいちばん上に出ます。</p>
    </div>
    <h3 class="disp vh3">からくり工房と鍵</h3>
    {steps([("book", "#E9C46A", "鍵の型を作る", "帳場の「からくりと鍵」。回数（1・3・10・いつまでも）か、格2で時限（1時間・1日・1週間）"), ("lock", "#E9C46A", "鍵穴をつける", "自分の土地のレバー・ボタン・感圧板・扉・トラップドア・柵の戸を見て押す"), ("chest", "#E9C46A", "鍵を作って売る", "鉄の粒1つで1本。そのまま店に並ぶ"), ("ok", "#E9C46A", "鍵を持つ人だけ動かせる", "鉄の扉も鍵で開く")])}
    <p class="mu" style="margin-top:8px">鍵は、その工房の店主だけが作れます。遊び場の入口・通行料のある扉・会員の部屋などに。鍵穴のついた装置は、店主と店員のほかは壊せません。感圧板は、レッドストーンや敵が踏んでも動きます。</p>
    <p class="note"><b>投入口。</b>ホッパー・樽・チェストなどを「投入口」にすると、その工房の鍵を手に持って押したときだけ鍵が1つ入ります。決めた数（1・2・3・5・10）がそろうと、出口のマスに1秒だけレッドストーンの信号が出ます。ゲームのコイン・入場の切符などに。入れた鍵は消すか、入れ物にためるかを選べます。ほかの品やにせの鍵は受け付けません。</p>
  </div>
</section>

<section class="stratum s-stone" id="kimegoto">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">同じ種類でも、店ごとにちがう。</h2>
    <p class="lead">帳場の「店の決めごと」で、店主が決めます。安くする・得意をしぼる・常連を大事にする。どの店で買うかは、客が選びます。</p>
    {cards([("coin", "#F2B544", "値段・手間賃", "品ごとの値段。鍛冶・湯・宿は1回の手間賃"), ("star", "#E9C46A", "得意", "種類ごとに1つ。7日に1回選び直せる"), ("gift", "#F29BB8", "割引", "常連（5回〜）・同じ里の民・はじめての客。0〜50%"), ("heart", "#E0453A", "評判", "使った人が ★1〜5（1人1つ・つけ直せる）"), ("flag", "#5AAAFF", "看板と印", "名前の色・印（1〜2字）・ひとこと・紹介"), ("bell", "#E9C46A", "あいさつ", "部屋に入った人に、上に出る一言"), ("pin", "#4FD8C8", "目当て", "45の中から3つ（甘い物・釣りむけ など）"), ("people", "#6FD39A", "町の人の客", "店の人が近くにいると来る。売上の点で格と番付が上がる")], cols=4)}
    <h3 class="disp vh3">店くらべと道案内</h3>
    {steps([("map", "#F0C35A", "店の一覧を開く", "/mise の「店の一覧」"), ("pin", "#F0C35A", "しぼる・並べる", "種類・目当て／点・安い・評判・近い"), ("path", "#F0C35A", "店を押す", "上のバーに矢印と距離"), ("ok", "#F0C35A", "着いた！", "部屋に入ると知らせ")])}
    <p style="margin-top:18px">札には値段・得意・★・距離・看板のひとこと・目当て。<b>シフト＋クリック</b>で品書きだけ見られます。案内をやめるときは、もう一度押すか <span class="kbd">/mise stop</span>。<span class="kbd">/mise go 店の名前</span> でも案内できます。週の番付の上位は、今週のことの点と実績に。</p>
    <h3 class="disp vh3">店番と買い方</h3>
    {steps([("people", "#F0C35A", "店番を押す", "売り台でもよい"), ("book", "#F0C35A", "品を選ぶ", "値段と残りが見える"), ("coin", "#F0C35A", "数を決める", "−と＋・いっぱい・数を書く"), ("ok", "#F0C35A", "合計を見て買う", "払ったあとの灯銭も出る")])}
    <p style="margin-top:18px">店主は帳場の<b>「店番」</b>から、部屋の中に人を1人立たせられます。姿は<b>自分の姿</b>か<b>村人</b>。近くの客のほうを向きます。買えないときは「買う」の札が赤くなり、わけ（灯銭がいくら足りない・持ち物の空き・部屋の外 など）が出ます。</p>
    <p class="note"><b>公の店。</b>運営が置いた鍛冶場・湯・宿です（一覧に「公」と出ます）。だれの店もないときでも使えますが、手間賃は高めで得意もありません。人の店のほうが、安く・よく効くことが多いです。</p>
  </div>
</section>

<section class="stratum s-rock" id="kizu">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">深い傷と弱り：店に行く理由。</h2>
    <p class="lead">ふつうの料理でも体力は戻りますが、<b>腹持ちは半分</b>。店の料理は長く続き、効き目もつきます。</p>
    {cards([("warn", "#E0453A", "深い傷", "灯りの外で一度に大きな傷（体力の4割〜）。体力が6割までしか戻らない"), ("heart", "#6FD39A", "深い傷を治す", "薬屋の手当ての薬ですぐ／温泉の湯で早く／灯りの中で休むと3分／何もしなくても30分"), ("moon", "#9C8CFF", "弱り", "深い傷のまま倒れるとつく。体力が少なく、足が遅い"), ("house", "#E9824A", "弱りを消す", "宿に泊まる・温泉につかる／何もしなくても20分")], cols=4)}
    <p class="mu" style="margin-top:10px">持ち物は失いません。来たばかりの人（はじめの24時間）と、ボスの世界・深層では起きません。</p>
  </div>
</section>

<section class="stratum s-soil tex" id="kaji">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">紋は鍛冶屋で、魚は釣具屋の餌で。</h2>
    {cards([("hammer", "#C9D0DC", "紋を刻む・写す・移す", "鍛冶屋（公の鍛冶場も）の中でだけ。ほかでは近い鍛冶屋を教えてくれる"), ("book", "#E9C46A", "紋書を引く", "今までどおり、どこでも"), ("coin", "#F2B544", "手間賃と経験値", "手間賃は店主へ。金床の数と得意で、経験値が安くなる（得意の品は3割引き）")], cols=3)}
    {cards([("fish", "#4FD8C8", "釣具屋の餌", "左手に持って釣ると、1回に1つ減る"), ("star", "#4FD8C8", "効き目", "珍しい魚・まだ釣っていない魚・大物が出やすい（Ⅰ〜Ⅲ）"), ("fire", "#D98CFF", "酒場の飲み物", "飲むと、まわり6ブロック（にぎわいは10）のみんなにも同じ効き目")], cols=3)}
    <p class="note cold">鍛冶屋がまだ1つも開いていないあいだは、紋は今までどおりどこでも刻めます。</p>
    <h3 class="disp vh3">よくある質問</h3>
    {more("前に買った品は？", "<p>前の品は、前のとおりの効き目と時間で使えます。食べ物屋・薬屋・酒場の主は、入れかえから30日のあいだ1回だけ、ただで業種を変えられます。</p>")}
    {more("店主がいないときも買える？", "<p>はい。店が休みでなければ、店番か売り台を押すだけで買えます。町の人の客は、店の人が近くにいるときだけ来ます。</p>")}
    {more("統合版でも使える？", "<p>はい。店を開く・品を作る・決めごとは、すべてフォームでできます。</p>")}
    {more("部屋が店にならない", "<p><b>屋根の下</b>で押してください。入口や窓など、空が見えるすき間は少しなら（24マスか部屋の広さまで）かまいません。広すぎる部屋（空気のマス 8,000 まで）は壁で区切ってください。わけは画面に出ます。</p>")}
  </div>
</section>

<section class="stratum s-deep" id="sozai">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">素材を仕込むと、次に「何か」が起きる。</h2>
    <p class="lead">店の品に<b>素材</b>を1つ入れると、買った人に「<b>次に〇〇したとき、△△が起きる</b>」が付きます。素材は100種。名前の<b>終わりの字が「いつ」</b>、<b>頭の言葉が「何が」</b>です。</p>
    {steps([("chest", "#FFD98A", "素材を手に入れる", "素材屋で買う。素材屋を開けば作れる"), ("hammer", "#FFD98A", "品に仕込む", "「品を作る」の画面で1つ選ぶ"), ("coin", "#FFD98A", "客が使う", "食べる・着る・釣る・泊まる など"), ("star", "#FFD98A", "その時に起きる", "例　ふたえ石：良い鉱石を掘ると、出る物が2倍")])}
    <p class="note"><b>公式の素材屋</b>は、100種が売り切れなし（並30・良120・珍400・極2,000銭。極は1週に1つまで）。プレイヤーの素材屋が作って安く売ることもできます。1人が作れる数は店の格でふえ、格1で1日に並10・良3・珍1、格5で並30・良9・珍3（極は1週に1つ、格5で2つ）です。</p>
    <p class="note cold">使うとなくなります。むだになるときは、はたらかずに待ちます。人どうしの戦い・ボス・夜祭・深層でははたらきません。<span class="kbd">/mise sozai</span> で、起きることからさがせます。</p>
    <h3 class="disp vh3">100種の一覧（10のきっかけ）</h3>
    {sozai}
  </div>
</section>'''


def _moyooshi_sec():
    kinds = [("⚔", "腕比べ", "かけっこ・迷路・PvP の場"), ("🧱", "建築", "お題を出して見せ合う"), ("🎣", "釣り", "大物の大きさくらべ"),
             ("🎲", "遊び", "かくれんぼ・宝さがし"), ("🏮", "集まり", "お茶会・案内の会"), ("🔨", "競売", "品を見せて声をかけ合う"), ("🎆", "夜祭の遊び", "夜祭の7つから1〜3つを選ぶ。参加した人だけで夜祭の会場へ。順位は祭の点で自動"), ("✨", "そのほか", "なんでも")]
    kind_rows = "".join(f'<tr><th>{i} {n}</th><td data-label="たとえば">{ex}</td></tr>' for i, n, ex in kinds)
    return f'''<section class="stratum s-dusk" id="moyooshi">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">遊び方は、開く人が決める。</h2>
    <p class="lead"><span class="kbd">/moyo</span>（メニューのいちばん下の段「催し」）で、だれでも<b>催し</b>を開けます。決めるのは日時・会場・人数・参加費・賞品だけ。何をするかは自由です。開くと全体と Discord に知らせが届き、近くなると参加した人に知らせが出ます。</p>
    {steps([("flag", "#FFB347", "催しを開く", "名前・種類・日時・会場"), ("coin", "#FFB347", "賞品を出す", "灯銭と品。市場があずかる"), ("people", "#FFB347", "人が参加する", "ゲームか Discord から"), ("path", "#FFB347", "会場へ行く", "始まると［会場へ行く］"), ("trophy", "#FFB347", "順位を決める", "賞品が自動で渡る")])}
    <div class="tbl-wrap"><table class="stack"><thead><tr><th>種類</th><th>たとえば</th></tr></thead><tbody>{kind_rows}</tbody></table></div>
    <p class="mu" style="margin-top:8px">種類は知らせの印が変わるだけで、動きは同じです。</p>
  </div>
</section>

<section class="stratum s-stone" id="hiraku">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">開くときの決まり。</h2>
    <p class="lead">会場は<b>開くときに立っている場所</b>です（あとで直せます）。どの札も、押すと<b>よく使う値</b>が出て、自分で書くこともできます。日時は「あした 21:00」「土 20時半」「12/20 21:00」のように書けば決まります。</p>
    {cards([("coin", "#F2B544", "開く代 100銭", "消える。むやみに開かれないように"), ("clock", "#5AAAFF", "14日先まで", "始まる30分より後の時刻を選ぶ"), ("people", "#6FD39A", "2人〜50人", "上限と、最低の人数（そろわなければ自動で取りやめ）"), ("house", "#E9824A", "同じ里の人だけ", "決めれば、里の民だけの催しに")], cols=4)}
    {cards([("star", "#F29BB8", "来て7日から", "灯原にはじめて来てから7日たった人が開ける"), ("flag", "#FFB347", "同時に2つまで", "1人が開ける催しは2つまで"), ("moon", "#9C8CFF", "夜祭と重ねない", "夜祭の30分前〜2時間後は開けない"), ("x", "#E0453A", "開けない場所", "ボスの世界・深層")], cols=4)}
    <p class="note"><b>参加費と賞品の上限。</b>参加費は0〜1,000銭で、「賞品に足す」か「主催がもらう」か選べます（主催がもらうときは5%が消えます）。賞品の灯銭は10万銭まで、品は始まる前ならいくつでも足せます。</p>
    <p class="note"><b>開いたあとに直せること。</b>始まる前なら、題・ひとこと・会場（いまの場所に）を直せます。日時は、まだだれも参加していないときだけ。「前の写し」で、前の催しと同じ中身から作ることもできます。</p>
    <p class="note"><b>手伝いと毎週。</b>主催は手伝いを1人選べます（参加していない人）。手伝いは始める・終える・合図・知らせを主催のかわりにできます。「毎週」にすると、終わったあと次の週の同じ時刻に同じ中身で自動で開きます（開く代と賞品はそのたびに預かり、足りなければ止まります）。</p>
    <h3 class="disp vh3">始まってから</h3>
    <p>主催は始まる10分前から［始める］を押せます。始まると参加した人に<b>［会場へ行く］</b>が出て、押すと会場へ（あとで［戻る］か <span class="kbd">/moyo back</span> で、もとの場所へ）。会場の64ブロック以内に来た人が「来た人」になります。30分すぎても始めなければ、自動で取りやめになります。</p>
    {cards([("bell", "#FFB347", "主催の道具", "知らせる（ひとこと）・3・2・1の合図・まだ来ない人を呼び直す"), ("eye", "#5AAAFF", "見に行く", "参加していない人も、開催中なら見物できる（賞品なし）"), ("people", "#6FD39A", "空き待ち", "いっぱいでも待てる。空いたら待った順に自動で参加"), ("x", "#E0453A", "行けないとき", "ボスの世界・深層の中、傷を受けて10秒。［戻る］は終わって30分まで")], cols=4)}
  </div>
</section>

<section class="stratum s-rock" id="kekka">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">賞品は、市場があずかる。</h2>
    <p class="lead">賞品と参加費は、開いた時・参加した時に<b>市場があずかり</b>ます。持ち逃げも、払い忘れもありません。</p>
    {cards([("trophy", "#F2B544", "順位で分ける", "1位がぜんぶ／1〜3位（60・30・10%）／1〜5位（40・25・15・12・8%）。決めない順位の分は1位へ"), ("people", "#6FD39A", "来た人で分ける", "来た人みんなで同じ額ずつ"), ("gift", "#F29BB8", "品の賞品", "1位へ。持ちきれないときは受け取り箱へ"), ("ok", "#5AAAFF", "取りやめ", "人が集まらない・主催が始めないときも自動で。参加費も賞品も全部もどる")], cols=4)}
    <p class="note"><b>投票で決める。</b>開くときに「決め方」を投票にすると、終わったあと来た人どうしで、いちばんよかった人に1票ずつ入れます（自分には入れられない）。15分で締まり、票の多い順に順位がつきます。</p>
    <p class="note">終わってから24時間、主催が順位を決めないときは、順位なしで終わります（賞品は主催へ、参加費は参加した人へ）。来た人は、終わったあとに「よかった／いまひとつ」を1回送れます。</p>
    <h3 class="disp vh3">実績と週の点</h3>
    <p>来た人（主催をのぞく）が<b>2人以上</b>の催しだけ、実績と<a href="events.html">今週のこと</a>の点が入ります。開いて終えた 8点・来た 3点・入賞 4点。実績は「催しの名人」「どこにでもいる人」「灯原の顔」など10。</p>
    <h3 class="disp vh3">よくある質問</h3>
    {more("ゲームにいなくても参加できる？", "<p>はい。Discord の「催し」のチャンネルの札の［参加する］で参加できます（Discord とマイクラの連携が要ります）。参加費はそのとき市場があずかります。</p>")}
    {more("参加をやめたい", "<p>始まる前なら、/moyo の「自分の催し」からやめられます。参加費はもどります。</p>")}
    {more("いっぱいで参加できなかった", "<p>「空き待ち」を押しておくと、やめる人が出たとき、待った順に自動で参加します（参加費はそのときに預かります）。</p>")}
    {more("統合版でも開ける？", "<p>はい。開く・参加・順位を決めるは、すべてフォームでできます。数はまとめて入力できます。</p>")}
  </div>
</section>'''


def _body(k):
    c = CH[k]
    if c["id"] == "akashi":
        b = "\n".join(_clean(_SEC[s]) for s in c["sec"])
        i = b.rfind("\n  </div>\n</section>")
        return b[:i] + '\n    <a href="akashi.html" class="wiki-band ak-band" style="margin-top:44px"><span class="wb-k dot">WIKI</span><span class="wb-b"><b class="disp">実績の条件と報酬を探す</b><span>目標・報酬・段の道・秘められた実績の手がかり。名前や報酬で探せます。</span></span><span class="wb-go">実績 Wiki へ<i></i></span></a>' + b[i:]
    if c["id"] == "hiwaza":
        return _hiwaza_sec()
    if c["id"] == "fish":
        return _fish_sec()
    if c["id"] == "himon":
        return _himon_sec()
    if c["id"] == "sato":
        return _sato_sec() + '\n<script src="assets/sato.js" defer></script>'
    if c["id"] == "shoku":
        return _shoku_sec()
    if c["id"] == "musubi":
        return _musubi_sec()
    if c["id"] == "ichiba":
        return _ichiba_sec()
    if c["id"] == "mise":
        return _mise_sec()
    if c["id"] == "moyooshi":
        return _moyooshi_sec()
    if c["id"] == "boss":
        return _boss_sec()
    if c["id"] == "casino":
        return _casino_sec()
    if c["id"] == "deep":
        return deep_sec() + '\n<script src="assets/deep.js" defer></script>'
    if c["id"] == "naoshi":
        return _naoshi_sec()
    return "\n".join(_clean(_SEC[s]) for s in c["sec"])


# 目的から選ぶ。一覧には操作を、記事の中にはその章だけの目次を出す。
GUIDE_GOALS = {
    "lantern": ("灯籠を置く", "拠点を守る最初の一歩"),
    "night": ("夜に備える", "昼は4分、夜は24分"),
    "higui": ("灯喰いから守る", "狙われた灯籠を助ける"),
    "buff": ("加護を得る", "かけらを集めて強くなる"),
    "hiwaza": ("技を育てる", "採掘や釣りで育つ10の道"),
    "himon": ("紋を刻む", "道具に好きな力を加える"),
    "fish": ("灯魚を釣る", "釣り場と時間で変わる魚"),
    "akashi": ("実績を集める", "次の目標と報酬を探す"),
    "more": ("灯籠を彩る・大釜・催し", "名前・灯りの色・招待・大釜・資源ワールド・エンドシティ・季節の催し"),
    "sato": ("里を開く", "仲間3人で始める里づくり"),
    "shoku": ("仕事を選ぶ", "5つの職と里からの依頼"),
    "musubi": ("友達と遊ぶ", "合流・手紙・小包の送り方"),
    "ichiba": ("市場で売買する", "灯銭のため方と出品の手順"),
    "mise": ("店を開く", "部屋にそろえる物と店番"),
    "moyooshi": ("催しを開く", "人を集めて遊ぶ・遊びに行く"),
    "boss": ("ボスに挑む", "技の予告を見てよける"),
    "deep": ("深層に潜る", "毎回変わるダンジョンへ"),
    "casino": ("カジノで遊ぶ", "スロット・大輪・灯魚レース"),
    "naoshi": ("灯し直す", "熾と灯宝、失うものを確認"),
}

# 章ごとの行き先。複数セクションの章は既存の URL をそのまま使う。
GUIDE_SECTIONS = {
    "lantern": "置き方 作り方 効果 範囲 設置条件 育ち",
    "night": "昼と夜 敵の強さ 朱月の夜 種火",
    "higui": "守り方 残り時間",
    "buff": "加護のしくみ 入手確率 必要数 加護一覧",
    "hiwaza": "10の道 技の木 気力",
    "himon": "紋書 旅立ちの紋 刻み方 かけら おすすめ",
    "fish": "釣り方 釣り場 ヌシ 時間と条件",
    "akashi": "実績のしくみ 点と位",
    "more": "名前つき灯籠 灯りの色 招待 大釜 資源ワールド エンドシティ 季節の催し",
    "sato": "土地 開き方 格 灯運び 夜襲 屋敷と掟",
    "shoku": "職を選ぶ 位 依頼 転職",
    "musubi": "フレンド 暮らし 操作方法",
    "ichiba": "市場 灯銭 買う 売る 依頼 評判 よそおい 注意点",
    "mise": "開き方 ★と鍛える 必要な物 店番と買い方 傷と弱り 鍛冶と釣り 素材と仕込み",
    "moyooshi": "催しとは 開き方 賞品と順位",
    "boss": "ボス一覧 挑み方 よけ方 報酬",
    "deep": "深層とは 潜り方 部屋 持ち物 構え 育成 防具 仲間 今週の地図 困ったら",
    "casino": "会場 スロット 遊技卓 会員 大輪 レース 景品",
    "naoshi": "灯し直す前に 灯宝",
}


def _topic_sections(body, key):
    """一つの長い section だった章を小見出しで分け、従来のリンク先を保つ。"""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(body, "html.parser")
    sec = soup.select_one("section")
    wrap = sec.select_one(".wrap")
    for grid in wrap.select(":scope > .vgrid2"):
        for col in grid.find_all("div", recursive=False):
            if col.select_one(":scope > h3.vh3"):
                col.unwrap()
        grid.unwrap()
    for i, h in enumerate(wrap.select(":scope > h3.vh3"), 1):
        h["id"] = h.get("id") or f"{key}-part-{i}"
    if key == "night":
        warning = wrap.select_one("p.note.warn")
        title = warning.find("b").extract()
        title.name, title["id"] = "h3", "red-moon"
        warning.insert_before(title)
    current = wrap
    for node in list(wrap.children):
        if node.name == "h3" and node.has_attr("id"):
            nxt = soup.new_tag("section", attrs={"id": node["id"], "class": sec["class"]})
            current = soup.new_tag("div", attrs={"class": "wrap"})
            nxt.append(current)
            soup.append(nxt)
            node.name, node.attrs = "h2", {"class": "disp h2"}
        if current is not wrap:
            current.append(node.extract())
    return str(soup)


def chapter_contents(k, body):
    c = CH[k]
    pattern = r'<section [^>]*id="([^"]+)"'
    anchors = _re.findall(pattern, body)
    if len(anchors) == 1:
        body = _topic_sections(body, c["id"])
        anchors = _re.findall(pattern, body)
    return _chapter_reader(body, anchors, GUIDE_SECTIONS[c["id"]].split(), c, f"第{k+1}章")


def _chapter_reader(body, anchors, labels, c, chapter):
    items = list(zip(anchors, labels, strict=True))
    links = "".join(f'<a href="#{key}"><span aria-hidden="true">{i:02d}</span>{name}</a>'
                    for i, (key, name) in enumerate(items, 1))
    options = "".join(f'<option value="{key}">{i:02d}　{name}</option>'
                      for i, (key, name) in enumerate(items, 1))
    blocks = iter(enumerate(items, 1))

    def intro(m):
        i, (_, label) = next(blocks)
        return f'<p class="read-label"><span aria-hidden="true">{i:02d}</span>{label}</p>' + m[0]

    body, count = _re.subn(r'<h2 class="disp h2">', intro, body)
    if count != len(anchors):
        raise ValueError(f'{c["id"]}: 項目と見出しの数が一致しません')
    return f'''<div class="chapter-reader" id="chapter-notes" style="--accent:{c["c"]};--blocks:{len(anchors)}">
    <div class="wiki-nav"><nav class="wrap" aria-label="この章の目次">
      <div class="read-title">{island_art(c["id"], "read-art")}<span>{chapter}<b>{c["t"]}</b></span></div>
      <div class="topics-links">{links}</div>
      <select aria-label="項目を選ぶ" hidden>{options}</select>
      <button class="read-mode" type="button" aria-pressed="false" hidden>全文を表示</button>
    </nav></div>{body}
    <nav class="read-step" aria-label="前後の項目" hidden><a></a><a></a></nav></div>''', anchors


# 章の表紙から直接開ける項目。章内目次と同じ ID を使う。
GUIDE_PICKS = {
    "lantern": [("lantern-part-1", "himon", "灯籠の作り方", "材料と作業台の並べ方"),
                ("lantern-part-3", "lantern", "守れる範囲", "灯籠をつないで広げる")],
    "night": [("night-part-1", "higui", "敵の強さ", "夜を重ねるとどうなる？"),
              ("red-moon", "boss", "朱月の夜", "赤い月が出たら"),
              ("tanebi", "lantern", "夜の種火", "火を人から人へつなぐ")],
    "higui": [("higui-part-1", "night", "残り時間", "灯籠が消えるまで")],
    "buff": [("buff-part-2", "buff", "かけらの必要数", "解放にいくつ必要？"),
             ("buff-part-3", "hiwaza", "加護の一覧", "効果を見比べる")],
    "hiwaza": [("tree", "hiwaza", "技の木", "次に育てる技を選ぶ"),
               ("gauge", "buff", "気力", "技を使うために")],
    "himon": [("kari", "akashi", "旅立ちの紋", "最初の1つを選ぶ"),
              ("engrave", "himon", "紋の刻み方", "道具に力を加える")],
    "fish": [("grounds", "fish", "釣り場を探す", "水の深さや広さで見分ける"),
             ("nushi", "akashi", "ヌシを狙う", "大物に出会う条件")],
    "akashi": [("akashi-part-1", "akashi", "実績の点と位", "達成して位を上げる")],
    "more": [("more-part-1", "lantern", "灯りの色", "17色の手に入れ方"),
             ("more-part-2", "musubi", "友達を招待する", "招待コードの使い方"),
             ("ookama", "buff", "大釜", "薬と矢をまとめて作る"),
             ("shigen", "hiwaza", "資源ワールド", "敵のいない土地でブロック集め"),
             ("hane", "akashi", "エンドシティ", "着いた人へエリトラ"),
             ("kisetsu", "akashi", "季節の催し", "年越し・お年玉・合言葉")],
    "sato": [("found", "sato", "里の開き方", "必要な人数と礎"),
             ("yoru", "night", "夜襲に備える", "仲間と里を守る")],
    "shoku": [("quest", "shoku", "依頼を受ける", "日課と週課"),
              ("change", "musubi", "転職する", "別の職に変えるには")],
    "musubi": [("life", "sato", "仲間との暮らし", "里の外でできること"),
               ("gui", "shoku", "操作方法", "メニューから選ぶ")],
    "ichiba": [("buy", "ichiba", "品物を買う", "市場で探す"),
               ("sell", "mise", "品物を売る", "出品の手順")],
    "mise": [("kinds", "mise", "必要な物", "店の種類ごとに確認"),
             ("kimegoto", "ichiba", "店番と買い方", "店で取引する")],
    "moyooshi": [("hiraku", "moyooshi", "催しを開く", "日時・賞品・決まり"),
                 ("kekka", "akashi", "賞品と順位", "分け方と返金")],
    "boss": [("boss-fight", "boss", "挑み方", "戦いを始めるには"),
             ("boss-skill", "hiwaza", "技のよけ方", "予告を見分ける")],
    "deep": [("deep-run", "deep", "潜り方", "出発から帰還まで"),
             ("deep-rooms", "sato", "部屋の種類", "罠や隠し部屋を見分ける")],
    "casino": [("slot", "casino", "スロット", "台の遊び方"),
               ("taku", "ichiba", "遊技卓", "遊べる種目を探す")],
    "naoshi": [("hidakara", "naoshi", "灯宝の一覧", "熾と交換できるもの")],
}


def _way(href, key, title, note):
    color = next(c["c"] for c in CH if c["id"] == key)
    return f'''<a class="way" href="{href}" style="--c:{color}">
      {pix(CH_ICONS[key], "ch-ic lit")}<span><b>{title}</b><small>{note}</small></span></a>'''


def _picks(key, prefix=""):
    return "".join(_way(f"{prefix}#{anchor}", icon_key, title, note)
                   for anchor, icon_key, title, note in GUIDE_PICKS[key])


def _cover(k, label=""):
    c = CH[k]
    key = c["id"]
    title, caption = GUIDE_GOALS[key]
    art = island_art(key, "isle-art")
    href = f"guide-{key}.html"
    start = k == 0 and label == "最初の夜"
    if start:
        href += "?start=1"
    action = "ここから始める" if start else "この章を開く"
    tag = f"{label}　/　第{k+1}章" if label else f"第{k+1}章　/　{c['t']}"
    return f'''<a class="isle isle-{key}" style="--c:{c["c"]}" href="{href}">
      {art}<small>{tag}</small><strong>{title}</strong>
      <span>{caption}</span><b>{action}</b></a>'''


# ゲーム内の用語が分からなくても、知りたい項目へ直接移動できるようにする。
_TOPIC_WORDS = {
    "lantern": "灯籠 距離 範囲 16ブロック つながらない", "lantern-part-1": "レシピ 素材 ランタン",
    "lantern-part-2": "守り 爆発 安全", "lantern-part-3": "半径 格 10ブロック",
    "lantern-part-4": "置けない 制限 チャンク 経験値 何個", "lantern-part-5": "育ち 育つ 十夜 三十夜 百夜 夜明け", "higui": "青い火 復旧 灯し直す",
    "higui-part-1": "時間 何秒", "night": "寝る ベッド 時間", "red-moon": "赤い月",
    "buff-part-1": "確率 ドロップ", "buff-part-2": "解放 レベル", "tree": "覚える 技の種",
    "hiwaza": "採掘 釣り 型 スキル waza", "gauge": "回復", "kari": "鉤縄 二段跳び",
    "fish": "釣り 当たり 巻く 図鑑 isaribi", "conds": "夜 雨 季節 釣り", "grounds": "池 海",
    "more-part-2": "コード 友達", "sato": "地図 土地", "found": "人数 庵 礎", "yoru": "朱月",
    "jobs": "大工 灯守 商人 運び手", "musubi": "手紙 合流 小包 フレンド 組",
    "sell": "手数料 出品 売ります 価格", "buy": "まとめ買い 値段", "zeni": "入手 残高 稼ぐ お金",
    "kinds": "材料 部屋 店舗", "kizu": "回復 温泉", "hiraku": "日時 参加費 主催",
    "boss-skill": "必殺技 予告 輪", "deep-run": "油 回復 泉", "deep-kit": "装備",
    "deep-rooms": "罠 マップ 地図", "naoshi": "残る 消える リセット 熾", "prize": "コイン 交換",
}


def chapter_pages():
    """遊び方にはその場で使える答えだけ。本文と既存の節 ID は章別 Wiki に置く。"""
    from html import escape as _esc
    pages, rows = [], []
    for k, c in enumerate(CH):
        key, name = c["id"], c["t"]
        guide, wiki = f"guide-{key}.html", f"wiki-guide-{key}.html"
        contents, anchors = chapter_contents(k, _body(k))
        labels = GUIDE_SECTIONS[key].split()
        if any(a not in anchors for a, *_ in GUIDE_PICKS[key]):
            raise ValueError(f"{key}: 表紙のリンク先が目次にありません")

        def turn(index, direction):
            if not 0 <= index < len(CH):
                return '<a href="guide.html"><span>遊び方の一覧</span></a>'
            dest = CH[index]
            return f'''<a href="guide-{dest["id"]}.html">
              {island_art(dest["id"], "turn-art")}<span><small>{direction}</small>{GUIDE_GOALS[dest["id"]][0]}</span></a>'''

        pager = f'''<nav class="book-turn" aria-label="前後の章">
          {turn(k-1, "前の章")}{turn(k+1, "次の章")}</nav>'''
        brief = guide_play.render(c, anchors, labels, island_art, HW, f"assets/first-light.svg?v={_ART_V}",
                                  lantern_recipe() if key == "lantern" else "", wiki)
        if key == "moyooshi":
            brief += '<nav class="book-turn" aria-label="いつでも遊べる作品"><a href="guide-asobiba.html">' + island_art("lantern", "turn-art") + '<span><small>いつでも</small>遊び場で遊ぶ・作る ›</span></a></nav>'
        pages.append((guide, f"{name}｜遊び方｜灯原", c["desc"], brief + pager))
        bar = f'''<div class="book-bar" id="content">
          <div class="wrap"><a href="{guide}">‹ 遊び方に戻る</a>
          <h1>{name}<span> くわしく</span></h1><a href="wiki-guide.html">全章の索引</a></div></div>'''
        back = f'<nav class="book-back"><a href="{guide}">‹ {name}の遊び方</a><a href="wiki-guide.html">くわしい遊び方の索引へ ›</a></nav>'
        pages.append((wiki, f"{name}｜くわしい遊び方｜灯原", c["desc"], bar + contents + back))
        # 検索できる語を実際の見出しと、プレイヤーが使う言い方から作る。
        heads = _re.findall(r'<h2 class="disp h2">(.*?)</h2>', contents, _re.S)
        topics = ""
        for a, label, head in zip(anchors, labels, heads, strict=True):
            aliases = [item[0] for item in guide_play.LESSONS[key] if anchors[item[4]-1] == a]
            words = " ".join([_re.sub("<[^>]+>", "", head), _TOPIC_WORDS.get(a, ""), *aliases])
            topics += f'<a href="{wiki}#{a}" data-words="{_esc(words, quote=True)}">{label}</a>'
        rows.append(f'''<article data-group="{c['layer']}" data-words="{GUIDE_GOALS[key][0]}">
          <a class="book-name" href="{wiki}">{island_art(key, "book-art")}<h2>{name}</h2></a>
          <div>{topics}</div></article>''')
    # 催しの別冊。章番号や従来のリンク先はそのまま。
    wiki = "wiki-guide-asobiba.html"
    anchors = ["visit", "make", "link", "modes", "money"]
    labels = ["遊びに行く", "5分で作る", "線でつなぐ", "6つの遊び方", "公開と灯銭"]
    intro = guide_play.render({"id": "asobiba", "t": "遊び場"}, anchors, labels, island_art, HW, "", "", wiki)
    desc = "/asobu でみんなの遊び場へ。部品を置くだけで、謎とき・戦い・競走・鬼ごっこを自分の灯りの中に作れます。"
    import asobiba_wiki
    intro += asobiba_wiki.doors_strip()
    pages.append(("guide-asobiba.html", "遊び場｜遊び方｜灯原", desc, intro))
    pages.append(("asobiba-wiki.html", "遊び場3.0 完全攻略Wiki｜灯原", "部品41種・きっかけ37通りの図鑑、線のつなぎ方、レシピ10選、ひな形10。AI相談メーカーで一緒に考えよう。", asobiba_wiki.render(island_art)))
    pages.append((wiki, "遊び場｜くわしい遊び方｜灯原", desc, _asobiba_guide(anchors, labels)))
    rows.append(f'''<article data-group="3" data-words="遊び場 asobiba asobu">
        <a class="book-name" href="{wiki}">{island_art("moyooshi", "book-art")}<h2>遊び場</h2></a>
        <div><a href="asobiba-wiki.html" data-words="3.0 部品 仕掛け レシピ ひな形">完全攻略Wiki</a>
        <a href="asobiba-wiki.html#ai" data-words="AI 相談 ChatGPT">AI相談メーカー</a>
        <a href="{wiki}#visit" data-words="仲間 協力 退出 参加">遊びに行く</a>
        <a href="{wiki}#make" data-words="作る ひな形 道具 試す 公開">5分で作る</a>
        <a href="{wiki}#link" data-words="線 つなぐ 合図 敵 扉 なぞなぞ 宝箱">線でつなぐ</a>
        <a href="{wiki}#modes" data-words="競走 対戦 鬼ごっこ かくれんぼ 役わけ鬼">6つの遊び方</a>
        <a href="{wiki}#money" data-words="入場料 灯銭 共同制作 星 公開">公開と灯銭</a></div></article>''')
    groups = "".join(f'<button type="button" data-group="{i}" aria-pressed="false">{name}</button>'
                     for i, name in enumerate(["最初の夜", "技と装備", "収集と装飾", "里と暮らし", "冒険と遊び"]))
    index = f'''<div class="book-index" id="content">
      <a href="guide.html">‹ 遊び方の一覧</a>
      <div class="book-search"><h1 class="disp">くわしい<span>遊び方</span></h1>
      <label hidden><input type="search" aria-label="章・項目を検索" placeholder="例　灯籠、手数料、転職" autocomplete="off"></label></div>
      <nav class="book-groups" aria-label="分野を選ぶ" hidden><button type="button" data-group="" aria-pressed="true">すべて</button>{groups}</nav>
      <p hidden role="status">見つかりません。短い言葉で試してください。</p>
      <div class="book-rows">{"".join(rows)}</div></div>'''
    pages.append(("wiki-guide.html", "くわしい遊び方｜灯原", "遊び方の詳細な手順・条件・数値を章や項目から探す。", index))
    return pages


def _asobiba_guide(anchors, labels):
    bar = f'''<div class="book-bar" id="content"><div class="wrap"><a href="guide-asobiba.html">‹ 遊び場に戻る</a>
      <h1>遊び場<span> くわしく</span></h1><a href="asobiba-wiki.html">攻略Wiki ›</a></div></div>'''
    body = f'''<section class="stratum s-dusk" id="visit"><div class="wrap">
      <h2 class="disp h2">だれかが作った冒険へ。</h2>
      <p class="lead">遊び場は、作った人が留守でも遊べる、謎とき・戦い・競走・鬼ごっこなどです。<span class="kbd">/asobu</span> で開きます。</p>
      {steps([("map","#FFB347","遊びに行く","/asobu →「遊びに行く」で選ぶ"),("path","#FFB347","入口へ歩く","入口に着くと始められる"),("people","#FFB347","遊ぶ","1人でも、8人までの組でも"),("star","#FFB347","星をつける","終わったら、一人一票")])}
      <p class="note"><b>倒れても、持ち物は落ちません。</b>貸してもらった道具は、終わると返ります。途中でやめるときは <span class="kbd">/asobu leave</span>。</p>
      <p class="note cold">敵からは、落とし物も経験値も出ません。作った人が宝箱や敵に入れた本物の品だけは、もらえます。</p></div></section>
    <section class="stratum s-deep" id="make"><div class="wrap">
      <h2 class="disp h2">部品を置くと、そのまま動く。</h2>
      <p class="lead">自分の灯籠の明かりの中で <span class="kbd">/asobu</span> →「作る」。ひな形を選ぶと、手元の9つが道具にかわります。もとの品は預かり、終わると返ります。</p>
      {steps([("book","#6FD39A","ひな形を選ぶ","立っている所が入口に"),("hammer","#6FD39A","2番で置く","次に置く物が、画面の上に出る"),("ok","#6FD39A","7番で試す","最後まで遊んでみる"),("flag","#6FD39A","8番で公開","みんなが遊べる")])}
      <h3 class="vh3">手元の9つの道具</h3>
      <div class="tbl-wrap"><table class="stack"><thead><tr><th>番</th><th>道具</th><th>使い方</th></tr></thead><tbody>
      {"".join(f'<tr><th class="n">{i}</th><td data-label="道具"><b>{n}</b></td><td data-label="使い方">{t}</td></tr>' for i, (n, t) in enumerate([("部品箱", "置く部品を選ぶ（5つの組・41種）"), ("置く・なおす", "右クリックで置く。置いた部品を押すと設定"), ("つなぐ", "部品 → 部品 の順に押す。もう一度で外れる"), ("動かす", "部品 → 場所。しゃがんで場所を押すと写し"), ("消す", "部品を押す"), ("もどす", "一つ前へ。しゃがむと、やり直す"), ("試す", "入口から。しゃがむと、いまの場所から"), ("まとめ", "名前・遊び方・決まり・公開"), ("終わる", "手元の品にもどる")], 1))}
      </tbody></table></div>
      <p class="note">部品の光・名前・線は、作る人だけに見えます。統合版でも、置く・つなぐは同じ操作で、設定はフォームです。</p></div></section>
    <section class="stratum s-dusk" id="link"><div class="wrap">
      <h2 class="disp h2">線でつなぐと、しかけになる。</h2>
      <p class="lead">きまりは2つだけです。</p>
      {cards([("bolt", "#FFB347", "動く部品へつなぐ", "合図が来た時に動く。敵 → 扉：全部倒すと開く"), ("lock", "#5AAAFF", "ゴールや宝箱へつなぐ", "合図が来るまで使えない。なぞなぞ → 宝箱：答えると開く")], cols=2)}
      <h3 class="vh3">組み合わせの例</h3>
      <div class="tbl-wrap"><table class="stack"><thead><tr><th>作りたい物</th><th>つなぎ方</th></tr></thead><tbody>
      {"".join(f'<tr><th>{a}</th><td data-label="つなぎ方">{b}</td></tr>' for a, b in [("踏むとボスが出て、倒すと宝", "踏む所 → 敵（ボス）→ 宝箱"), ("3つのしかけで開く門", "押す所・的・なぞなぞ → 数える（3）→ 扉"), ("当たりは宝、はずれは敵", "押す所 → くじ → 宝箱／敵"), ("夜だけ現れる橋", "踏む所 → 見分け（いまが夜か）→ 出る橋"), ("建物のレッドストーンを動かす", "押す所 → 回路")])}
      </tbody></table></div>
      <p><a href="asobiba-wiki.html#effects">部品41種の図鑑 ›</a>　<a href="asobiba-wiki.html#recipes">レシピ10選 ›</a></p></div></section>
    <section class="stratum s-deep" id="modes"><div class="wrap">
      <h2 class="disp h2">遊び方は、6つから。</h2>
      <p class="lead">8番「まとめ」で、いつでも変えられます。時間・命・持ちこみ・名札などは「決まり」で。</p>
      {cards([("path", "#FFB347", "ふつう", "一人でも、仲間とでも"), ("clock", "#F29BB8", "競走", "早くゴールした順に順位"), ("flag", "#FF8A7A", "組で対戦", "赤組と青組で点を取り合う"), ("people", "#6FD39A", "鬼ごっこ", "さわられたら鬼が交代"), ("eye", "#C9B8FF", "かくれんぼ", "鬼が数えて、さがす"), ("moon", "#5AAAFF", "役わけ鬼", "鬼から逃げて、出口から抜け出す")], cols=3)}
      </div></section>
    <section class="stratum s-dusk" id="money"><div class="wrap">
      <h2 class="disp h2">公開して、みんなを呼ぶ。</h2>
      {stats([("chest", "#FFB347", "12", "作", "1人が作れる数"), ("people", "#6FD39A", "5", "人", "いっしょに作れる人（自分も入れて）"), ("coin", "#F2B544", "0〜1000", "銭", "入場料（5%が消えて主人へ）")])}
      <p class="note"><b>直したいときは「つくる続き」から。</b>公開とお休みは、主人だけができます。宝箱に入れる本物の品は「預けた品」へ。なくなると出なくなります。</p>
      <p class="note cold"><b>前の版（2.x）で作った作品</b>は、名前・入口・預けた品だけを引きついで、公開していない下書きにもどっています。預かっていた灯銭は返しました。お手数ですが、部品を置き直してください。</p></div></section>
    '''
    reader, _ = _chapter_reader(body, anchors, labels, {"id": "moyooshi", "t": "遊び場", "c": "#FFB347"}, "別冊")
    import asobiba_wiki
    return bar + reader + asobiba_wiki.doors_strip() + '''<nav class="book-back"><a href="guide-asobiba.html">‹ 遊び場へ</a><a href="guide.html">遊び方の一覧へ ›</a></nav>'''


def _guide_index():
    def first_link(i):
        c = CH[i]
        return _way(f'guide-{c["id"]}.html', c["id"], GUIDE_GOALS[c["id"]][0], f'{i+1:02d}　{c["t"]}')

    first_links = first_link(1) + first_link(2)
    sections = [("grow", "技と装備を育てる"), ("collect", "集める・飾る"), ("village", "仲間と暮らす"), ("challenge", "冒険と遊び")]
    paths = ""
    jumps = ""
    for li, (anchor, label) in enumerate(sections, 1):
        entries = [i for i, c in enumerate(CH) if c["layer"] == li]
        feature = ""
        if len(entries) % 2:
            i = entries.pop(0)
            key = CH[i]["id"]
            shortcuts = _picks(key, f"wiki-guide-{key}.html")
            feature = f'<div class="isle-set">{_cover(i)}{shortcuts}</div>'
        pairs = "".join(_cover(i) for i in entries)
        paths += f'<section id="{anchor}" class="isle-group"><h3>{label}</h3>{feature}<div class="isle-pair">{pairs}</div></section>'
        if anchor == "village":
            paths += '<nav class="guide-refs" aria-label="催しの別冊">' + _way("guide-asobiba.html", "moyooshi", "遊び場を作る", "部品を置くだけ ・ 謎とき・戦い・鬼ごっこ") + '</nav>'
        jumps += f'<a href="#{anchor}">{label}</a>'
    refs = [("wiki-guide", "lantern", "くわしい遊び方", "全章の手順・条件・数値"), ("wiki", "hiwaza", "技 Wiki", "効果・必要レベル"), ("akashi", "akashi", "実績 Wiki", "達成条件・報酬"),
            ("himon", "himon", "紋 Wiki", "効果・刻める道具"), ("hisato", "sato", "里 Wiki", "施設の素材・維持費"),
            ("wiki-hiuo", "fish", "灯魚図鑑", "釣り場・時間帯"), ("commands", "more", "コマンド一覧", "名前や用途で検索")]
    refs = "".join(_way(f"{slug}.html", key, title, note) for slug, key, title, note in refs)
    return f'''<div class="hero field-guide">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div>
  <div class="wrap phead" id="content">
    <div class="guide-tools"><h1 class="disp h1-sub">遊び方</h1><button type="button" data-qs>ことばで探す</button></div>
    <nav class="isle-set" aria-label="最初の夜に読む3章">
      {_cover(0, "最初の夜")}
      {first_links}
    </nav>
    <nav class="guide-shortcuts" aria-label="目的から探す">{jumps}<a href="#reference">Wiki・コマンド</a></nav>
  </div>
</div>
<section class="stratum s-deep field-index">
  <div class="edge"></div><div class="wrap">
    <h2 class="disp h2">やりたいことから探す</h2>
    {paths}
    <section id="reference" class="isle-group"><h3>Wiki・コマンド</h3><div class="guide-refs">{refs}</div></section>
  </div>
</section>'''


# ───────────────────────── 夜祭 ─────────────────────────
events = f'''<div class="hero">
  <div class="sky" style="background:linear-gradient(180deg,#0B0C24 0%,#211A46 55%,#4A2F66 100%)"></div><div class="stars" aria-hidden="true"></div>
  <div class="garland" data-garland aria-hidden="true" style="margin-top:8px"></div>
  <div class="wrap phead" id="content" style="padding-top:8px">
    <h1 class="disp h1-sub">毎週土曜21時は、夜祭。</h1>
    <p class="lead">この時間にログインすれば、かならずだれかがいます。人数がそろうと「祭の町」に集まって、遊びを3つ続けて遊びます。</p>
    <div style="display:flex;flex-wrap:wrap;gap:32px 56px;align-items:flex-end;margin-top:32px">
      <div><p class="depth">次の夜祭</p><p class="disp" style="font-size:clamp(26px,3.4vw,40px);line-height:1.3;margin:6px 0 14px" data-fest-date>夜祭は毎週土曜 21:00</p>{cd("fest", "次の夜祭まで")}</div>
      <div class="pn" style="flex:1 1 320px;min-width:0;background:rgba(10,8,30,.6)"><p class="mu" style="font-size:14px;font-weight:700">この日の遊び</p><h2 class="disp" style="margin:6px 0 8px;font-size:30px;line-height:1.3;color:#F6B8CE" data-fest-game>今週の3つの遊び</h2><p style="font-size:16px" data-fest-desc>遊びを3つ続けて、合計の点で順位。最後は櫓の上で表彰。</p></div>
    </div>
  </div>
</div>

<section class="stratum tex s-soil" id="how">
  <div class="wrap">
    <p class="depth">始まり方</p>
    <h2 class="disp h2">何もしなければ、参加です。</h2>
    {steps([("clock", "#F29BB8", "21時、120秒の募集", "画面の上にバー"), ("people", "#F2B544", "そのまま待つ", "見送るなら <span class=\"kbd\">/yomatsuri out</span>"), ("bolt", "#6FD39A", "そろえば自動で開始", "いる人の4割（最大8人）"), ("map", "#5AAAFF", "祭の町へ移動", "3つ遊んで表彰。終われば元の場所・持ち物に戻る")])}
    <h3 class="disp vh3">始まるのに必要な人数</h3>
    {bars([("5人いるとき", 2, "#F29BB8"), ("10人", 4, "#F29BB8"), ("15人", 6, "#F29BB8"), ("20人〜", 8, "#F29BB8")], unit="人", maxv=8)}
    <h3 class="disp vh3">全員、同じ条件で</h3>
    {cards([("chest", "#F2B544", "持ち物は預かる", "始まるときに預かり、全員に同じ道具。技・紋・職の力も止まる"), ("ok", "#6FD39A", "終われば元どおり", "持ち物も場所も戻る。サーバーが落ちても、次に入ったときに戻る"), ("hammer", "#5AAAFF", "会場も自動で直る", "壊したり置いたりした所は、終わると元どおり。運営の手はいらない")], cols=3)}
  </div>
</section>

<section class="stratum s-dusk" id="map">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">会場の見取り図</p>
    <h2 class="disp h2">山にかこまれた、夜祭だけの世界。</h2>
    <p class="lead">まん中が祭の町。まわりの7つの会場へは、遊びが始まると自動で運ばれます。名前を押すと、その遊びの説明へ。</p>
    <figure class="vmap">
      <img src="assets/yomatsuri/map.webp" alt="夜祭の世界の見取り図。まん中に祭の町、まわりに色合わせ・空島合戦・消える床・灯籠づくり・釣り大会・夜明けまで・狐の面の会場が、山にかこまれて並ぶ" width="2000" height="1116" loading="lazy" decoding="async">
      <span class="vpin plaza" style="left:50.0%;top:51.8%"><b>祭の町</b></span>
      <a class="vpin" href="#g-iro" style="left:50.0%;top:21.1%;--c:#6FD39A"><b>色合わせ</b></a>
      <a class="vpin" href="#g-sora" style="left:17.9%;top:46.6%;--c:#5AAAFF"><b>空島合戦</b></a>
      <a class="vpin" href="#g-yuka" style="left:34.0%;top:32.5%;--c:#F29BB8"><b>消える床</b></a>
      <a class="vpin" href="#g-toro" style="left:34.0%;top:64.0%;--c:#F2B544"><b>灯籠づくり</b></a>
      <a class="vpin" href="#g-tsuri" style="left:82.0%;top:52.8%;--c:#4FC3D9"><b>釣り大会</b></a>
      <a class="vpin" href="#g-dawn" style="left:66.0%;top:37.6%;--c:#E0453A"><b>夜明けまで</b></a>
      <a class="vpin" href="#g-kitsune" style="left:58.0%;top:71.1%;--c:#9C8CFF"><b>狐の面</b></a>
    </figure>
    <p class="mu vnote">夜祭のないときも <span class="kbd">/yomatsuri visit</span> で祭の町を見学できます。</p>
  </div>
</section>

<section class="stratum s-dusk" id="games">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">祭の夜</p>
    <h2 class="disp h2">3つ遊んで、合計で決まる。</h2>
    <p class="lead">遊びごとの順位で「祭の点」。苦手な遊びがあっても、ほかの2つで取りかえせます。</p>
    {bars([("1位", 10, "#FFD98A"), ("2位", 8, "#F2B544"), ("3位", 7, "#F29BB8"), ("4位", 6, "#C79BFF"), ("5位", 5, "#9C8CFF"), ("参加するだけで", 2, "#6FD39A")], unit="点", maxv=10)}
    <h3 class="disp vh3">7つの遊び（毎週3つ・3週に1度は狐の夜）</h3>
    <ul class="vgames" data-rot>
      <li data-g="0" style="--c:#6FD39A"><a href="#g-iro"><img class="vthumb" src="assets/yomatsuri/iro.webp" alt="色合わせの会場" width="900" height="900" loading="lazy" decoding="async"><h3 class="disp">色合わせ</h3><p>曲が止まったら、その色へ。</p><span class="vtags"><span class="vtag">{ic("clock", "#6FD39A")}最大5分・30回まで</span><span class="vtag">{ic("people", "#6FD39A")}ひとりずつ</span></span></a></li>
      <li data-g="1" style="--c:#5AAAFF"><a href="#g-sora"><img class="vthumb" src="assets/yomatsuri/sora.webp" alt="空島合戦の会場" width="900" height="900" loading="lazy" decoding="async"><h3 class="disp">空島合戦</h3><p>空の島で、最後のひとりに。</p><span class="vtags"><span class="vtag">{ic("clock", "#5AAAFF")}6分</span><span class="vtag">{ic("people", "#5AAAFF")}みんな敵</span></span></a></li>
      <li data-g="2" style="--c:#F29BB8"><a href="#g-yuka"><img class="vthumb" src="assets/yomatsuri/yuka.webp" alt="消える床の会場" width="900" height="900" loading="lazy" decoding="async"><h3 class="disp">消える床</h3><p>踏んだ床は、すぐ消える。</p><span class="vtags"><span class="vtag">{ic("clock", "#F29BB8")}2回戦</span><span class="vtag">{ic("people", "#F29BB8")}ひとりずつ</span></span></a></li>
      <li data-g="3" style="--c:#F2B544"><a href="#g-toro"><img class="vthumb" src="assets/yomatsuri/toro.webp" alt="灯籠づくりの会場" width="900" height="900" loading="lazy" decoding="async"><h3 class="disp">灯籠づくり</h3><p>お題を、形にする。</p><span class="vtags"><span class="vtag">{ic("clock", "#F2B544")}4分＋見て回る</span><span class="vtag">{ic("people", "#F2B544")}作って見せる</span></span></a></li>
      <li data-g="4" style="--c:#4FC3D9"><a href="#g-tsuri"><img class="vthumb" src="assets/yomatsuri/tsuri.webp" alt="釣り大会の会場" width="900" height="900" loading="lazy" decoding="async"><h3 class="disp">釣り大会</h3><p>珍しく、大きく、たくさん。</p><span class="vtags"><span class="vtag">{ic("clock", "#4FC3D9")}4分</span><span class="vtag">{ic("people", "#4FC3D9")}ひとりずつ</span></span></a></li>
      <li data-g="5" style="--c:#E0453A"><a href="#g-dawn"><img class="vthumb" src="assets/yomatsuri/dawn.webp" alt="夜明けまでの会場" width="900" height="900" loading="lazy" decoding="async"><h3 class="disp">夜明けまで</h3><p>みんなで、朝まで。</p><span class="vtags"><span class="vtag">{ic("clock", "#E0453A")}5分</span><span class="vtag">{ic("people", "#E0453A")}力を合わせる</span></span></a></li>
      <li data-g="6" style="--c:#9C8CFF"><a href="#g-kitsune"><img class="vthumb" src="assets/yomatsuri/kitsune.webp" alt="狐の面の会場" width="900" height="900" loading="lazy" decoding="async"><h3 class="disp">狐の面</h3><p>つとめを終えるか、狐を射るか。</p><span class="vtags"><span class="vtag">{ic("clock", "#9C8CFF")}12分・狐の夜</span><span class="vtag">{ic("people", "#9C8CFF")}見ぬき合い</span></span></a></li>
    </ul>
    <p class="mu vnote">札を押すと、下の「遊びの図鑑」へ。</p>
  </div>
</section>

<section class="stratum s-deep" id="zukan">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">遊びの図鑑</p>
    <h2 class="disp h2">7つの会場と、遊び方。</h2>
    <p class="lead">どれも、はじめてでもすぐ遊べます。こつを知っていると、少し有利。</p>
    <article class="vz" id="g-iro" style="--c:#6FD39A">
      <figure class="vz-art"><img src="assets/yomatsuri/iro.webp" alt="色合わせの会場（桜の山にかこまれた、光る色の床の大舞台。）" width="900" height="900" loading="lazy" decoding="async"></figure>
      <div class="vz-b">
        <p class="vz-no">{ic("bell", "#6FD39A")}<span>01</span>色合わせ</p>
        <h3 class="disp">曲が止まったら、その色へ。</h3>
        <p class="vz-venue">桜の山にかこまれた、光る色の床の大舞台。</p>
        <ol class="vz-steps"><li>曲のあいだは、色とりどりの床を自由に歩く</li><li>曲が止まると、色が1つ示される（手もとと、真上の箱がその色に）</li><li>少しすると、ほかの色の床が消える。それまでに、その色の上へ</li></ol>
        <div class="vz-pt"><b>点</b><p>残った回ごとに1点。最後の1人は +3。回を重ねるほど色はふえ（8色→16色）、乗るまでの時間は短く（3.5秒→1秒）。3回目から床に穴があき、選ばれるのは床に少ない色。</p></div>
        <p class="vz-tip"><b>こつ</b>床に出る「灯り玉」に触れると、跳ぶ・速い・守り（1度だけ落ちても戻れる）のどれか。</p>
        <span class="vtags"><span class="vtag">{ic("clock", "#6FD39A")}最大5分・30回まで</span><span class="vtag">{ic("people", "#6FD39A")}ひとりずつ</span></span>
      </div>
    </article>
    <article class="vz" id="g-sora" style="--c:#5AAAFF">
      <figure class="vz-art"><img src="assets/yomatsuri/sora.webp" alt="空島合戦の会場（雲の海に浮かぶ島々。まん中の島には、八本柱のあずまやと塔。）" width="900" height="900" loading="lazy" decoding="async"></figure>
      <div class="vz-b">
        <p class="vz-no">{ic("sword", "#5AAAFF")}<span>02</span>空島合戦</p>
        <h3 class="disp">空の島で、最後のひとりに。</h3>
        <p class="vz-venue">雲の海に浮かぶ島々。まん中の島には、八本柱のあずまやと塔。</p>
        <ol class="vz-steps"><li>1人1つの島から始まる（はじめの5秒はガラスのかこいの中）</li><li>島の宝箱は2つ。武器・よろいの箱と、ブロック・食べ物・道具の箱でそろえる</li><li>ブロックで橋をかけて、ほかの島へ。下へ落ちるか、たおれるとおしまい</li></ol>
        <div class="vz-pt"><b>点</b><p>長く残るほど点。たおすと +2。おしまいになった人は、空から見物。</p></div>
        <p class="vz-tip"><b>こつ</b>まん中の島の宝箱は、もっと強い。とちゅうで宝箱が満ち、最後の1分はみんなが光る。</p>
        <span class="vtags"><span class="vtag">{ic("clock", "#5AAAFF")}6分</span><span class="vtag">{ic("people", "#5AAAFF")}みんな敵</span></span>
      </div>
    </article>
    <article class="vz" id="g-yuka" style="--c:#F29BB8">
      <figure class="vz-art"><img src="assets/yomatsuri/yuka.webp" alt="消える床の会場（緑の山にそびえる、4段の円い舞台。いちばん下は水。）" width="900" height="900" loading="lazy" decoding="async"></figure>
      <div class="vz-b">
        <p class="vz-no">{ic("warn", "#F29BB8")}<span>03</span>消える床</p>
        <h3 class="disp">踏んだ床は、すぐ消える。</h3>
        <p class="vz-venue">緑の山にそびえる、4段の円い舞台。いちばん下は水。</p>
        <ol class="vz-steps"><li>半径20の舞台が4段。踏んだ床は赤くなって、すぐ消える</li><li>落ちても、下の段でまだ生き残れる</li><li>いちばん下の水に落ちたら、見物席へ</li></ol>
        <div class="vz-pt"><b>点</b><p>長く残った人ほど点。2回戦の合計で決まる。</p></div>
        <p class="vz-tip"><b>こつ</b>跳ねる羽（前へ大きく跳ぶ）は1回戦に3回。終わりが近いと、床が外からせまる。</p>
        <span class="vtags"><span class="vtag">{ic("clock", "#F29BB8")}2回戦</span><span class="vtag">{ic("people", "#F29BB8")}ひとりずつ</span></span>
      </div>
    </article>
    <article class="vz" id="g-toro" style="--c:#F2B544">
      <figure class="vz-art"><img src="assets/yomatsuri/toro.webp" alt="灯籠づくりの会場（提灯の綱がわたる町並み。北と南に町家、四すみに鐘の櫓。）" width="900" height="900" loading="lazy" decoding="async"></figure>
      <div class="vz-b">
        <p class="vz-no">{ic("hammer", "#F2B544")}<span>04</span>灯籠づくり</p>
        <h3 class="disp">お題を、形にする。</h3>
        <p class="vz-venue">提灯の綱がわたる町並み。北と南に町家、四すみに鐘の櫓。</p>
        <ol class="vz-steps"><li>お題が出る（50種類から1つ）</li><li>自分の区画（16×16・高さ24）に作る。ブロックは何でも出せて、空も飛べる</li><li>区画を1つ12秒ずつ見て回り、手もとの6つの札で点をつける</li></ol>
        <div class="vz-pt"><b>点</b><p>いまいち1点〜最高6点。合計がいちばん多い人の勝ち。自分の区画には点をつけられない。</p></div>
        <p class="vz-tip"><b>こつ</b>見て回る時間は12秒。ひと目でお題とわかる形を、大きく。</p>
        <span class="vtags"><span class="vtag">{ic("clock", "#F2B544")}4分＋見て回る</span><span class="vtag">{ic("people", "#F2B544")}作って見せる</span></span>
      </div>
    </article>
    <article class="vz" id="g-tsuri" style="--c:#4FC3D9">
      <figure class="vz-art"><img src="assets/yomatsuri/tsuri.webp" alt="釣り大会の会場（もみじの山の庭。苔の庭・太鼓橋・滝の岩山・茶屋・目方の小屋。）" width="900" height="900" loading="lazy" decoding="async"></figure>
      <div class="vz-b">
        <p class="vz-no">{ic("fish", "#4FC3D9")}<span>05</span>釣り大会</p>
        <h3 class="disp">珍しく、大きく、たくさん。</h3>
        <p class="vz-venue">もみじの山の庭。苔の庭・太鼓橋・滝の岩山・茶屋・目方の小屋。</p>
        <ol class="vz-steps"><li>全員に同じ竿</li><li>祭だけの13種の魚を釣る</li><li>最後の60秒は「金の時間」。点が2倍</li></ol>
        <div class="vz-pt"><b>点</b><p>並1・よい2・めずらしい4・まれ8・ぬし15・幻30点。大きいと1.5倍、特大は2倍。</p></div>
        <p class="vz-tip"><b>こつ</b>池に泡の立つ「ぬしの影」の近くで釣ると、まれな魚がかかりやすい。技の釣りの記録には数えない。</p>
        <span class="vtags"><span class="vtag">{ic("clock", "#4FC3D9")}4分</span><span class="vtag">{ic("people", "#4FC3D9")}ひとりずつ</span></span>
      </div>
    </article>
    <article class="vz" id="g-dawn" style="--c:#E0453A">
      <figure class="vz-art"><img src="assets/yomatsuri/dawn.webp" alt="夜明けまでの会場（白い壁と瓦の砦。四すみに二階の櫓、館と蔵、まわりは戦の跡。）" width="900" height="900" loading="lazy" decoding="async"></figure>
      <div class="vz-b">
        <p class="vz-no">{ic("moon", "#E0453A")}<span>06</span>夜明けまで</p>
        <h3 class="disp">みんなで、朝まで。</h3>
        <p class="vz-venue">白い壁と瓦の砦。四すみに二階の櫓、館と蔵、まわりは戦の跡。</p>
        <ol class="vz-steps"><li>全員同じ装備（くさりのよろい・鉄の剣・弓・盾・矢24本・牛肉6つ）</li><li>敵の波は45秒ごと。波ごとに敵がふえ、硬く・強く・速くなり、よろいを着た敵もまざる</li><li>残り1分で「夜の主」が来る</li></ol>
        <div class="vz-pt"><b>点</b><p>立っていた時間・倒した敵・夜の主で点。</p></div>
        <p class="vz-tip"><b>こつ</b>倒れても25秒はその場で待つだけ。仲間がそばでしゃがんで3秒で起こせる。離れすぎないこと。</p>
        <span class="vtags"><span class="vtag">{ic("clock", "#E0453A")}5分</span><span class="vtag">{ic("people", "#E0453A")}力を合わせる</span></span>
      </div>
    </article>
    <article class="vz" id="g-kitsune" style="--c:#9C8CFF">
      <figure class="vz-art"><img src="assets/yomatsuri/kitsune.webp" alt="狐の面の会場（2区画ぶんの大きな狐の屋敷。座敷・庭・蔵・竹林・千本鳥居のお社）" width="900" height="900" loading="lazy" decoding="async"></figure>
      <div class="vz-b">
        <p class="vz-no">{ic("eye", "#9C8CFF")}<span>07</span>狐の面</p>
        <h3 class="disp">つとめを終えるか、狐を射るか。</h3>
        <p class="vz-venue">2区画ぶんの大きな「狐の屋敷」。表座敷・奥座敷・風呂・離れ・池の庭・茶室・蔵・畑・竹林、奥に千本鳥居のお社。</p>
        <ol class="vz-steps"><li>はじめに自分の役が出る（狐・見回り・村人）。頭の上の名前は消える</li><li>村の人は屋敷じゅうの「つとめ」（灯をともす・火をおこす・水をくむ・運ぶ…）をみんなで終わらせる。方角の針と光る印が場所を教える</li><li>狐はつとめのふりをしながら、ふれてたおす（25秒に1回）。狐火・霧も使う</li><li>つとめを全部終えるか、弓で狐を射れば村の勝ち。12分たつか、村がたおれきれば狐の勝ち</li></ol>
        <div class="vz-pt"><b>点</b><p>つとめ1つで +2。勝った側に点。狐を射た人は +8。</p></div>
        <p class="vz-tip"><b>こつ</b>狐のつとめでは灯がともらない。そばで見ていればわかる。つとめを4つ終えると弓がもらえる。狐でない人を射ると、射た人もたおれる。長いので、3週に1度の「狐の夜」に狐の面だけを遊ぶ。</p>
        <span class="vtags"><span class="vtag">{ic("clock", "#9C8CFF")}12分</span><span class="vtag">{ic("people", "#9C8CFF")}見ぬき合い</span></span>
      </div>
    </article>
  </div>
</section>

<section class="stratum s-deep" id="reward">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">ごほうび</p>
    <h2 class="disp h2">強くはならない。だから、だれでも同じ条件。</h2>
    <p class="lead">もらえるのは、見た目と少しの灯銭。強くなる品は出ません。</p>
    <div class="vrow" style="margin-top:28px;align-items:flex-start">
      <div class="vgrow"><h3 class="disp vh3" style="margin-top:0">参加した回数で、色がふえる</h3>
        <div class="vcolors"><span style="--c:#F29BB8"><i></i><b>桜</b><small>5回</small></span><span style="--c:#8FC3E8"><i></i><b>水縹</b><small>10回</small></span><span style="--c:#8BD18F"><i></i><b>若竹</b><small>20回</small></span></div>
        <p class="mu" style="font-size:14px;margin-top:10px">勝ち負けは関係なし。参加した回数だけ。</p></div>
      <div class="vgrow">{cards([("people", "#6FD39A", "最後まで遊んだ全員に", "灯銭 10"), ("star", "#F2B544", "今夜の1番に", "灯銭 +20・次の夜祭まで名前の横に ✦"), ("trophy", "#FFD98A", "合計の上位3人に", "櫓の上で表彰・賞金 300・150・80 銭（同じ点なら同じ順位）"), ("book", "#F29BB8", "実績「祭の章」", "遊びごとに1位・5種類で1位・50回1番 など")], cols=2)}</div>
    </div>
    <p class="mu" style="font-size:14px;margin-top:14px">参加と勝ちの灯銭は、1日に稼げる灯銭の上限（100）に数えます。賞金は上限の外です。</p>
  </div>
</section>

<section class="stratum s-blood" id="calendar">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">シーズン1の予定</p>
    <h2 class="disp h2">おぼえておく夜。</h2>
    {timeline([("11月7日", "flag", "#F2B544", "開幕の夜", "全員に「はじまりの灯」"), ("毎週土曜", "star", "#F29BB8", "夜祭", "21時から、遊びを3つ"), ("7夜ごと", "moon", "#E0453A", "朱月の夜", "現実でおよそ3時間ごと")])}
  </div>
</section>
'''


# ───────── きまり：違反の表（data/ritsu.json ＝ 通報とルールの rules.yaml から作る。数字は手で書かない） ─────────
import json as _rj, html as _rh

RITSU = _rj.loads((pathlib.Path(__file__).parent / "data" / "ritsu.json").read_text(encoding="utf-8"))


def _ritsu_html():
    R = RITSU
    e = _rh.escape
    _cols = ["#6FD39A", "#B7D36F", "#E9C46A", "#EE9A4A", "#E9824A", "#E0603A", "#B0233A"]
    _scale = [(e(x["label"]), f'レベル {x["min"]}{"〜" + str(x["max"]) if x["max"] else "〜"}', _cols[min(i, 6)], 1) for i, x in enumerate(R["steps"])]
    tiers = [("重度", "16〜20", "s16"), ("中度", "9〜15", "s9"), ("軽度", "4〜8", "s4"), ("注意", "1〜3", "s1")]
    tb = ""
    for t, rng, cls in tiers:
        rows = "".join(f'<tr><th class="n">{e(v["code"])}</th><td data-label="行為"><b>{e(v["name"])}</b></td><td data-label="ここから">{e(v["from"])}</td>'
                       f'<td data-label="レベル" class="n">{v["level"]}</td></tr>' for v in R["violations"] if v["tier"] == t)
        n = sum(1 for v in R["violations"] if v["tier"] == t)
        tb += (f'<details class="rt-tier {cls}"><summary><b>{t}</b><span>レベル {rng}・{n}項目</span></summary>'
               f'<div class="tbl-wrap"><table class="stack rt-tbl"><thead><tr><th>番号</th><th>行為</th><th>ここから</th><th>レベル</th></tr></thead><tbody>{rows}</tbody></table></div></details>')
    mods = "".join(f'<tr><th class="n">{e(m["code"])}</th><td data-label="内容">{e(m["name"])}</td><td data-label="補正" class="n">{"+" if m["add"] > 0 else "−"}{abs(m["add"])}</td></tr>' for m in R["modifiers"])
    notv = "".join(f"<li>{e(x)}</li>" for x in R["not_violations"])
    sp = "".join(f"<li>{e(x)}</li>" for x in R["special"])
    kinds = "".join(f'<li><b>{e(r["label"])}</b><span>{e("・".join(r["need"]))}</span></li>' for r in R["report_types"])
    monthly = ""
    md = sorted((pathlib.Path(__file__).parent / "data").glob("ritsu-monthly-*.json"))
    if md:
        m = _rj.loads(md[-1].read_text(encoding="utf-8"))
        items = "".join(f'<tr><th class="n">{e(x["code"])}</th><td>{e(x["name"])}</td><td class="n">{x["n"]}</td></tr>' for x in m["by_code"][:12])
        monthly = (f'<h3 class="h3 disp" style="margin-top:56px">{e(m["month"])} のまとめ</h3><p class="mu">通報 {m["reports"]} 件・罰 {m["punished"]} 件・違反なし {m["no_violation"]} 件・取り消し {m["revoked"]} 件（名前は出しません）</p>'
                   f'<div class="tbl-wrap"><table><thead><tr><th>番号</th><th>違反</th><th>件数</th></tr></thead><tbody>{items}</tbody></table></div>')
    return f"""<section class="stratum s-deep" id="penalty">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">対応の流れ</p>
    <h2 class="disp h2">きまりをやぶったとき</h2>
    <p class="lead">したことを「レベル」にして、合計で罰が決まります。だれにでも同じ表です。</p>
    {scale(_scale)}
    {cards([("lock", "#E9C46A", "制限のあいだ", "<b>自分の土地では遊べる</b>。人とのやりとりが止まる"),
            ("warn", "#FF8A80", "入ったときに分かる", "理由・番号・いつまで・異議の出し方"),
            ("hammer", "#6FD39A", "こわされた物は戻す", "建物は記録から、物と灯籠は持ち主へ"),
            ("eye", "#BFC9DB", "名前が出るのは永久BANだけ", "毎月、名前なしの件数を公開")], cols=4)}
    {more("くわしく：制限で止まるもの・表示", "<p><b>ことばの違反</b>（暴言・連投・煽りなど）：チャット・里と組のチャット・手紙・看板・本・合図と Discord の発言が止まります。</p><p><b>それ以外の違反</b>：他人の土地で建てる・壊す、他人の箱を開ける、取引・屋台・小包・旅の依頼、PvP、合流・呼ぶが止まります。自分の土地で遊ぶこと・灯渡り・帰里は止まりません。</p><p>罰を受けた人には、画面のまん中とチャットに、理由・件の番号・いつまでか・異議の出し方が出ます。制限中は画面の上に残り時間。BAN は入ろうとした画面に出ます。注意は「わかった」を押すまで、入るたびに出ます。</p><p>永久BANに決まった人だけを、Discord の #処罰の記録 に名前と番号で載せます。</p>")}
  </div>
</section>

<section class="stratum s-rock" id="levels">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">違反の表</p>
    <h2 class="disp h2">どこからが、どのレベルか</h2>
    <p class="lead">数で決めてあります。表にないことは、近いものに当てはめて運営が確かめます。</p>
    {tb}
    {more("足す・引く（補正）と、重なったとき", f'<div class="tbl-wrap"><table class="stack"><thead><tr><th>番号</th><th>内容</th><th>補正</th></tr></thead><tbody>{mods}</tbody></table></div><p style="margin-top:14px">いくつも重なったときは、いちばん重いものに、ほか1つごとに +2。合計は1より下がりません。16以上には引く補正をかけません。同じ違反の3回目は、罰を1段上げます。軽い違反だけで永久BANにはなりません。違反の回数は90日で数え直します（BAN の歴は残ります）。</p>')}
    {more("違反にならないこと・特別なきまり", f'<h3 class="dot" style="font-size:15px;color:var(--paper)">違反にならないこと</h3><ul class="rt-list">{notv}</ul><h3 class="dot" style="font-size:15px;color:var(--paper);margin-top:18px">特別なきまり</h3><ul class="rt-list">{sp}</ul>')}
    {monthly}
  </div>
</section>

<section class="stratum s-dusk" id="help">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">連絡先</p>
    <h2 class="disp h2">困ったとき：通報と異議</h2>
    <p class="lead">こわされた・とられた・いやなことをされた。どれも Discord の <b>/通報</b> へ。<b>やり返さない</b>のが、いちばん早い解決です。</p>
    {steps([("camera", "#5AAAFF", "その場をはなれて、画面を写す", "名前・言葉・場所が分かるように"), ("chat", "#8EA2FF", "Discord で /通報", "相手の MCID・画像1〜5枚・何をされたか"), ("house", "#6FD39A", "専用のスレッドで待つ", "記録と照らして、結果をそこで")])}
    {more("種類ごとに、あるとよいもの", f'<ul class="rt-kinds">{kinds}</ul>')}
    {cards([("flag", "#F2B544", "罰が違うと思ったら", "#異議 で「異議を出す」。1つの罰に1回、72時間を目安に返事"), ("warn", "#FF8A80", "うその通報は違反", "画像だけでは罰を出さず、かならず記録と照らす。通報は1人1日5件まで")], cols=2)}
    <div class="btns" style="margin-top:24px"><a href="{DISCORD}" class="pbtn dbtn" target="_blank" rel="noopener">{DISCORD_USE}Discord を開く</a></div>
  </div>
</section>"""

# ───────────────────────── きまり ─────────────────────────
rules = sub_hero("rules.html", "きまり", "むずかしいことはありません。人のものをこわさない。人をいやな気持ちにさせない。この二つです。",
                 [("dont", "してはいけないこと"), ("safe", "守られていること"), ("seichi", "整地してよい所"), ("penalty", "やぶったとき"), ("levels", "違反の表"), ("help", "通報と異議"), ("parents", "保護者の方へ")]) + f'''
<section class="stratum tex s-soil" id="dont">
  <div class="wrap">
    <p class="depth">6つのきまり</p>
    <h2 class="disp h2">してはいけないこと</h2>
    {cards([("hammer", "#E0453A", "人のものを、こわさない・とらない", "だれのものか分からないなら、/seichi で確かめる"),
            ("eye", "#E0453A", "ずるをしない", "透視・自動・速く動く改造は使えない"),
            ("chat", "#E0453A", "人をいやな気持ちにさせない", "悪口・仲間はずれ・つきまとい・差別"),
            ("lock", "#E0453A", "くわしく書かない・聞かない", "本名・住所・学校・電話・SNS"),
            ("coin", "#E0453A", "宣伝や勧誘をしない", "ほかのサーバー・商品・お金のやりとり"),
            ("people", "#E0453A", "招待を水増ししない", "別のアカウントで自分を招待しない")])}
    <p class="note">書いていないことでも、「されたらいやだな」と思うことはしない。迷ったら Discord で。</p>
    {more("くわしく", "<p>ほかの人が建てたもの、チェストの中身、畑や動物に、ことわりなく手を出さないでください。長く使われていない建物は、<a href=\"#seichi\">整地してよい所</a>の決まりで片づけられます。</p><p>不具合を見つけたら、使わずに Discord で知らせてください。見た目を変えるだけのものや、動きを軽くするものはかまいません。</p><p>チャットでも Discord でも同じです。招待の水増しが見つかった場合、色と記録を取り消します。</p>")}
  </div>
</section>

<section class="stratum s-stone" id="safe">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">しくみで守られていること</p>
    <h2 class="disp h2">守られていること</h2>
    {cards([("lantern", "#6FD39A", "灯籠は、なくならない", "どかされても、持ち主の手元に戻る"),
            ("shield", "#6FD39A", "灯りの中は、襲われない", "灯喰いとボスをのぞく"),
            ("fire", "#6FD39A", "灯りの中は、爆発で壊れない", "クリーパーも TNT も"),
            ("chest", "#6FD39A", "灯りの中で倒れても、失わない", "持ち物も経験値も"),
            ("moon", "#6FD39A", "いない間は、灯りが消えない", "灯喰いは人のそばだけ"),
            ("seed", "#6FD39A", "来たばかりは、狙われない", "はじめの24時間"),
            ("coin", "#6FD39A", "強さは、売っていない", "色や印は見た目だけ")], cols=4)}
    <p class="note cold"><b>建物は「壊せない」ようにはなっていません。</b>こわされたら、運営が記録から元に戻します。</p>
  </div>
</section>

<section class="stratum tex s-soil" id="seichi">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">散らかった所の片づけ</p>
    <h2 class="disp h2">整地してよい所・だめな所</h2>
    <p class="lead"><b>片づけに、許しはいりません。</b>迷ったら <span class="kbd">/seichi</span> と打って、<b>しゃがんで見たい所に目を止める</b>と、まわりの物が<b>色で見えます</b>。</p>
    <div class="tbl-wrap" style="margin-top:22px"><table class="stack"><thead><tr><th>色</th><th>もの</th></tr></thead><tbody>
      <tr><th><span style="color:#6FD39A">●</span> 片づけてよい</th><td data-label="もの：">丸石の橋・土の柱・浮いた原木などの捨て置き、<b>30日</b>より長く来ていない人の物（箱や醸造台は、中が空のときだけ）</td></tr>
      <tr><th><span style="color:#FFD83A">●</span> 迷う物</th><td data-label="もの：">使っているか分からない物。使っていそうなら、そのままに</td></tr>
      <tr><th><span style="color:#E0453A">●</span> 守る物</th><td data-label="もの：">建物・箱とその中身・里の土地・<b>7日</b>以内に置かれた物・お休み届の人の物</td></tr>
    </tbody></table></div>
    {steps([("bell", "#FFD83A", "うっかり守る物を壊した", "「守る物です」と出る"), ("ok", "#6FD39A", "そこでやめる", "違反にはならない"), ("x", "#E0453A", "それでも続ける", "運営に知らせが届き、運営が見て決める")])}
    <p class="note"><b>しばらく来られないときは <span class="kbd">/oyasumi 日数</span>。</b>180日まで、あなたの建物は整地されません。戻ったら <span class="kbd">/oyasumi owari</span>。</p>
    {more("くわしく", "<p>壊して同じ物を置き直したり、畑を植え直したりしても、持ち主ははじめに置いた人のままです。</p><p>色が出ない所は、自然の地形です。はじまりの場所のまわりも同じ決まりで、運営が守っている所は赤く見えます。何人もで建てた建物は、おもに建てた人が全員30日来ていないときに緑になります。</p><p>片づけられた物があると、持ち主が次に来たときに場所と数をお知らせします。大事な物だったときは、相談所か <span class='kbd'>/ticket</span> へ。運営が記録から戻せます。</p><p>灯籠は、しゃがんで壊すとどかせて、持ち主の手元に戻ります。人の灯籠は1日10基まで（30日来ていない人の灯籠と、消えたままの灯籠は数えません）。使われている灯籠は、近くに置き直してください。置き直さずに5基以上は違反（14-B）です。</p>")}
  </div>
</section>

{_ritsu_html()}

<section class="stratum s-rock" id="parents">
  <div class="edge"></div>
  <div class="wrap narrow">
    <p class="depth">保護者の方へ</p>
    <h2 class="disp h2">お子さまが遊ぶ前に</h2>
    <div class="faq">
      <details open><summary>費用はかかりますか</summary><p>かかりません。サーバーへの参加は無料で、ゲーム内に課金の仕組みはありません。マインクラフト本体と、機種によってはオンラインプレイの加入が別に必要です。</p></details>
      <details><summary>知らない人と話すことになりますか</summary><p>ほかの参加者と文字で会話できます。本名や住所、学校などを書いたり聞いたりすることは禁止しており、見つけた場合は運営が対応します。マインクラフトの設定で、チャットを表示しないようにもできます。</p></details>
      <details><summary>Discord は必要ですか</summary><p>遊ぶだけなら必要ありません。お知らせと問い合わせに使っています。Discord は利用規約で13歳以上が対象です。13歳未満のお子さまの場合は、保護者の方が代わりにご連絡ください。</p></details>
      <details><summary>どんな情報が保存されますか</summary><p>ゲーム内の名前、接続の記録（IPアドレスを含みます）、ゲーム内での行動の記録（チャット・看板・本・箱の出し入れ・ブロックなど）です。細かい記録は30日で消え、処罰に使った記録だけを残します。運営と不正への対応のためだけに使い、外部に提供しません。</p></details>
      <details><summary>通報は AI が判断するのですか</summary><p>通報された件では、関係するゲーム内の記録（その時間・その場所・関係する人の分だけ）と通報の文章・画像を、AI（Anthropic 社の Claude）に送って、きまりの表に当てはめます。IP アドレスや、関係のない人の記録は送りません。数を数える・罰の重さを決めるのはプログラムで、重い件や迷う件は運営が確かめます。永久BANは、かならず運営が決めます。</p></details>
      <details><summary>ゲーム機から入るときの設定変更は安全ですか</summary><p>本体のネットワーク設定のうち、DNS という項目を変更します。いつでも元に戻せますが、かならず保護者の方が内容を確かめたうえで行ってください。</p></details>
      <details><summary>このサーバーは公式のものですか</summary><p>いいえ。灯原は有志が運営する非公式のサーバーで、Mojang Studios および Microsoft とは関係ありません。</p></details>
    </div>
  </div>
</section>
'''

# ───────────────────────── 技 Wiki ─────────────────────────
# data/hiwaza.json（プラグインの定義から書き出したもの）から作る。数字は手で書かない。
import json as _wj, html as _wh

HW = _wj.loads((pathlib.Path(__file__).parent / "data" / "hiwaza.json").read_text(encoding="utf-8"))
_KIND = ["常時", "切替", "発動"]
_KIND_C = ["#C9CFDA", "#55FFFF", "#FF7AE6"]
_KIND_HELP = ["覚えれば、いつも働く", "右クリックでオン／オフ", "主技・副技にして使う"]
_TIER = ["", "一の段", "二の段", "三の段", "奥義"]
_ROMAN = ["", "Ⅰ", "Ⅱ", "Ⅲ"]
_PCOL = ["#FFAA00", "#B46CFF", "#55FFFF", "#55FF55", "#FFFF55", "#3CC8C8", "#FF55FF", "#FFFFFF", "#FF5555", "#7C7CFF"]
_E = _wh.escape


def _sec(s):
    if s >= 60 and s % 60 == 0:
        return f"{s // 60}分"
    if s >= 60:
        return f"{s // 60}分{s % 60}秒"
    return f"{s}秒"


def _desc(n):
    return "".join(n["desc"])


def _num(v):
    return f"{v:,}"


# 道ごとの「育つこと」（経験値の入り口）。プラグインの数え方と同じ。
def _xp_rows(i):
    mx, wx, cx = HW["mineXp"], HW["woodXp"], HW["cropXp"]
    if i == 2:
        groups = {}
        for k, v in mx.items():
            groups.setdefault(v, []).append(k)
        names = {1: "石・深層岩・花崗岩・ネザーラックなど", 2: "黒曜石・アメジストの塊", 4: "石炭・銅・石英・ネザー金", 5: "レッドストーン", 6: "鉄", 7: "ラピスラズリ", 10: "金",
                 25: "ダイヤモンド・エメラルド", 50: "古代の残骸"}
        return [(names.get(v, "ほか"), f"+{v}") for v in sorted(groups)]
    if i == 3:
        return [("原木・幹（オーク・トウヒ・桜・ペールオークなど、すべて）", f"+{max(wx.values())}"), ("巨大キノコのかさ", "+2")]
    if i == 4:
        return [("小麦・ニンジン・ジャガイモ・ビートルート・ネザーウォート・カカオ（実ったもの）", "+3"), ("スイカ・カボチャ", "+4"), ("トーチフラワー・ウツボカズラ", "+6")]
    return {
        0: [("灯籠を置く", "+25"), ("灯喰いから灯籠を守りきる", "+60"), ("消えた灯籠を灯し直す", "+30"), ("灯喰いを倒す", "+60"), ("夜、灯りの中で過ごす", "+2 ／分")],
        1: [("夜を越えて夜明けを迎える", "+40"), ("朱月の夜を越える", "+150"), ("夜、灯りの外で過ごす", "+3 ／分"), ("夜哭きの精鋭を倒す", "+20")],
        5: [("魚を釣る（なんでも）", "+15"), ("灯魚：並 ／ 珍 ／ 稀", f"+{HW['rarityXp'][1]} ／ +{HW['rarityXp'][2]} ／ +{HW['rarityXp'][3]}"),
            ("灯魚：秘 ／ 幻", f"+{HW['rarityXp'][4]} ／ +{HW['rarityXp'][5]}")],
        6: [("ものを作る", "+2"), ("灯籠を作る", "+15"), ("かまどから取り出す", "1個 +1"), ("（作る・かまどは合わせて1分に60まで）", "")],
        7: [("遠くへ進む（10秒ごと、まっすぐ進んだ距離 6ブロックにつき）", "+1"), ("はじめての土地（バイオーム）を訪れる", "+40"), ("（10秒で数えるのは120ブロックまで）", "")],
        8: [("動物を殖やす", "+15"), ("動物を手なずける", "+60"), ("羊の毛を刈る", "+3"), ("卵集めで卵を拾う", "+1"), ("（1分に150まで）", "")],
        9: [("付呪する", "+15×段 ＋ 使ったLv"), ("薬を醸造する", "1本 +8（1分に120まで）"), ("経験値オーブを拾う", "半分（1分に40まで）")],
    }[i]


_WIKIS = [("waza", "技", "技", "wiki.html", "#5AAAFF", "guide-hiwaza.html"), ("akashi", "実績", "実績", "akashi.html", "#F29BB8", "guide-akashi.html"),
          ("himon", "紋", "紋", "himon.html", "#F2B544", "guide-himon.html"), ("hisato", "里", "里", "hisato.html", "#E9824A", "guide-sato.html"),
          ("hiuo", "魚", "灯魚", "wiki-hiuo.html", "#4FD8C8", "guide-fish.html")]


def _wiki_switch(cur):
    """どの Wiki にも、同じ場所に同じ切り替えを出す。"""
    tabs = "".join(f'<a href="{u}" style="--c:{c}"{" aria-current=\"page\"" if k == cur else ""}><span class="ws-k">{ch}</span>{t}<small>Wiki</small></a>' for k, ch, t, u, c, _ in _WIKIS)
    tabs += f'<a href="commands.html" class="wsw-cmd" style="--c:#C9D0DC"{" aria-current=\"page\"" if cur == "cmd" else ""}><span class="ws-k">令</span>コマンド</a>'
    return f'<nav class="wsw" aria-label="Wiki の切り替え">{tabs}</nav>'


def _wiki_crumb(cur, tail=""):
    w = next(x for x in _WIKIS if x[0] == cur)
    return f'<nav class="crumb" aria-label="現在地"><a href="guide.html">遊び方</a><span aria-hidden="true">›</span><a href="{w[3]}">{w[2]} Wiki</a>{tail}</nav>'


def _wiki_others(cur):
    w = next(x for x in _WIKIS if x[0] == cur)
    out = f'<p class="dot wside-h wside-x">ほかの Wiki</p>'
    out += "".join(f'<a href="{u}" class="ws-o" style="--c:{c}"><span class="ws-k">{ch}</span>{t} Wiki</a>' for k, ch, t, u, c, _ in _WIKIS if k != cur)
    out += f'<a href="{w[5]}" class="ws-o" style="--c:{w[4]}"><span class="ws-k">章</span>遊び方の「{w[2]}」の章</a>'
    return out


def _wiki_side(cur):
    items = f'<a href="wiki.html"{" aria-current=\"page\"" if cur == "top" else ""}><span class="ws-k" style="--c:var(--amber)">≡</span>Wiki のはじめ</a>'
    for i, p in enumerate(HW["paths"]):
        items += f'<a href="wiki-{p["id"]}.html" style="--c:{_PCOL[i]}"{" aria-current=\"page\"" if cur == p["id"] else ""}><span class="ws-k">{p["k"]}</span>{p["name"]}</a>'
    items += f'<a href="wiki-build.html" style="--c:var(--amber)"{" aria-current=\"page\"" if cur == "build" else ""}><span class="ws-k">組</span>技の組み立て</a>'
    items += '<a href="wiki-combo.html" style="--c:var(--amber)"><span class="ws-k">合</span>合わせ技と熟練</a><a href="wiki-hiden.html" style="--c:var(--amber)"><span class="ws-k">秘</span>秘伝</a><a href="wiki-ude.html" style="--c:var(--amber)"><span class="ws-k">腕</span>腕試し</a><a href="wiki-oowaza.html" style="--c:var(--amber)"><span class="ws-k">大</span>大技</a>'
    items += _wiki_others("waza")
    return f'<nav class="wside" aria-label="Wiki の目次"><p class="dot wside-h">技 Wiki</p>{items}</nav>'


def _wiki_hero(title, lead, color, crumb, icon_rows=None, sub="", wk="waza"):
    ic = pix(icon_rows, "ch-ic big") if icon_rows else ""
    return f'''<div class="hero ch-hero wk-hero" style="--c:{color}">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div>
  <div class="wrap phead" id="content">
    {_wiki_switch(wk)}
    {_wiki_crumb(wk, crumb)}
    <div class="ch-head">{ic}<div><p class="ch-big dot">{sub}</p><h1 class="disp h1-sub">{title}</h1></div></div>
    <p class="lead">{lead}</p>
  </div>
</div>'''


def _tile(n, color):
    k = n["kind"]
    ranks = "".join("<i></i>" for _ in range(len(n["req"])))
    return f'''<a href="#{n["id"]}" class="tn k{k}" style="--c:{color}" title="{_E(n["name"])}"><span class="tn-k">{"自動の技" if n.get("ground") else _KIND[k]}</span><b>{_E(n["name"])}</b><span class="tn-r">{ranks}</span><small class="dot">Lv{n["req"][0]}〜</small></a>'''


def _tree(p, color):
    nodes = p["nodes"]
    head = '<div class="tg-h"></div>' + "".join(f'<div class="tg-b"><span class="dot">枝{"一二三四"[b]}</span><b>{_E(p["branches"][b])}</b></div>' for b in range(4))
    rows = ""
    for t in (1, 2, 3):
        rows += f'<div class="tg-t dot">{_TIER[t]}</div>'
        for b in range(4):
            n = next((x for x in nodes if x["branch"] == b and x["tier"] == t), None)
            rows += f'<div class="tg-c">{_tile(n, color) if n else ""}</div>'
    cap = next(x for x in nodes if x["tier"] == 4)
    rows += f'<div class="tg-t dot cap">奥義</div><div class="tg-cap">{_tile(cap, color)}<p class="mu">三の段を {HW["capNeeds"]} つ覚え、Lv{cap["req"][0]} と「奥義の試練」を果たすと開く</p></div>'
    return f'<div class="tg" role="group" aria-label="技の木">{head}{rows}</div>'


def _node_card(p, n, color):
    k = n["kind"]
    parent = next((x for x in p["nodes"] if x["id"] == n["parent"]), None) if n["parent"] else None
    if n["tier"] == 4:
        need = f'三の段の技を {HW["capNeeds"]} つ ＋ 奥義の試練「{_E(p["trial"])}」' + ("（灯籠プラグインがなければ試練なし）" if p["trialTomo"] else "")
    elif parent:
        need = f'同じ枝の「<a href="#{parent["id"]}">{_E(parent["name"])}</a>」を先に覚える'
    else:
        need = "なし（一の段）"
    rows = ""
    for r in range(len(n["req"])):
        cd = f'<td class="n">{_sec(n["cooldown"][min(r, len(n["cooldown"]) - 1)])}</td>' if k == 2 else ""
        rows += f'<tr><th class="n">{_ROMAN[r + 1] if len(n["req"]) > 1 else "—"}</th><td>{_E(n["effect"][r])}</td><td class="n">Lv{n["req"][r]}</td><td class="n">{"自動" if n.get("ground") else n["cost"][r]}</td>{cd}</tr>'
    act = f'<p class="nc-act"><span>気力</span><b class="dot">{n["gauge"]}</b><span>待ち時間</span><b class="dot">{" → ".join(_sec(c) for c in n["cooldown"])}</b></p>' if k == 2 else ""
    total = sum(n["cost"])
    place = "奥義" if n["tier"] == 4 else f'{_E(p["branches"][n["branch"]])}の枝 ・ {_TIER[n["tier"]]}'
    gr = n.get("ground")
    if gr:
        need = "なし（道の Lv で自動で身につく・技の種は要らない）"
    return f'''<article class="nc t{n["tier"]}" id="{n["id"]}" style="--c:{color}" data-name="{_E(n["name"])}">
      <header><span class="nc-tag k{k}">〔{"自動の技" if gr else _KIND[k]}〕</span><h3 class="disp">{_E(n["name"])}</h3><span class="nc-place dot">{place}</span></header>
      <p class="nc-desc">{_E(_desc(n))}</p>
      {act}
      <div class="tbl-wrap"><table class="nc-t"><thead><tr><th>段</th><th>効き目</th><th>要る Lv</th><th>技の種</th>{"<th>待ち</th>" if k == 2 else ""}</tr></thead><tbody>{rows}</tbody></table></div>
      <p class="nc-need"><span>覚える条件</span>{need}</p>
      <p class="nc-foot mu"><span>{"自動の技：道の Lv が届くと、その段に自動でなる。前に技の種で覚えた分は技の種が戻った（4.1.0〜）" if gr else _KIND_HELP[k]}</span><span>{"技の種は要らない" if gr else f"すべての段で技の種 {total}"}</span><span class="dot">id: {n["id"]}</span></p>
    </article>'''


def wiki_path(i):
    p = HW["paths"][i]
    color = _PCOL[i]
    nodes = p["nodes"]
    xp = "".join(f'<tr><th>{_E(a)}</th><td class="n">{_E(b)}</td></tr>' for a, b in _xp_rows(i))
    acts = sum(1 for n in nodes if n["kind"] == 2)
    order = sorted(nodes, key=lambda n: (n["tier"] == 4, n["branch"], n["tier"]))
    cards = ""
    for b in range(4):
        cards += f'<h2 class="disp h3 br-h" style="--c:{color}"><span class="dot">枝{"一二三四"[b]}</span>{_E(p["branches"][b])}の枝</h2>'
        cards += "".join(_node_card(p, n, color) for n in order if n["branch"] == b)
    cards += f'<h2 class="disp h3 br-h cap" style="--c:{color}"><span class="dot">奥義</span>この道の極み</h2>' + "".join(_node_card(p, n, color) for n in order if n["tier"] == 4)
    nb = HW["paths"]
    prev, nxt = nb[i - 1] if i > 0 else None, nb[i + 1] if i + 1 < len(nb) else None
    pg = lambda x, j, cls, lab: (f'<a href="wiki-{x["id"]}.html" class="pg {cls}" style="--c:{_PCOL[j]}"><small class="dot">{lab}</small><b>{x["name"]}</b><span class="mu">{_E(x["desc"][0])}</span></a>' if x else
                                 f'<a href="wiki-build.html" class="pg {cls}" style="--c:var(--amber)"><small class="dot">{lab}</small><b>技の組み立て</b><span class="mu">技を選んで、組み立てを人に見せる。</span></a>' if cls == "next" else
                                 f'<a href="wiki.html" class="pg {cls}" style="--c:var(--amber)"><small class="dot">{lab}</small><b>Wiki のはじめ</b><span class="mu">すべての技の一覧と、育て方。</span></a>')
    hero = _wiki_hero(p["name"], _E(p["desc"][0] + p["desc"][1]), color, f'<span aria-hidden="true">›</span><span>{p["name"]}</span>', None, f'PATH {i + 1:02d} ／ 10')
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    {_wiki_side(p["id"])}
    <div class="wk-main">
      <div class="wk-stats" style="--c:{color}">
        <div><b class="dot">13</b><span>技</span></div><div><b class="dot">{acts}</b><span>使う技（発動）</span></div><div><b class="dot">{p["cost"]}</b><span>すべて覚える技の種</span></div><div><b class="dot">50</b><span>最大 Lv</span></div>
      </div>
      <h2 class="disp h2 wk-h">技の木</h2>
      <p class="mu wk-p">上から順に開きます。技をおすと、その技の説明へ飛びます。</p>
      {_tree(p, color)}
      <div class="two wk-two">
        <div><h2 class="disp h3">育つこと</h2><div class="tbl-wrap"><table class="xpt"><tbody>{xp}</tbody></table></div>
          <p class="mu wk-small">技がいっしょに壊したブロック（まとめ掘り・一本切り・一斉収穫など）は半分。1日 {_num(HW["dailyXp"])} を超えた分は {int(HW["overflow"] * 100)}%。放置中は育ちません。</p></div>
        <div><h2 class="disp h3">奥義の試練</h2><p class="trial" style="--c:{color}"><b>{_E(p["trial"])}</b><span>奥義を覚えるには、Lv と三の段2つに加えてこの積み重ねが要ります。務めと同じ数え方です。{"灯籠プラグインがないサーバーでは試練なし。" if p["trialTomo"] else ""}</span></p></div>
      </div>
      <h2 class="disp h2 wk-h">技のすべて</h2>
      <div class="ncs">{cards}</div>
      <nav class="pager wk-pager" aria-label="前後の道">{pg(prev, i - 1, "prev", "← 前の道")}{pg(nxt, i + 1, "next", "次の道 →")}</nav>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


def _curve_svg():
    tot = HW["total"]
    W, H, L, B, T, R = 640, 270, 54, 34, 30, 14
    mx = tot[-1]
    pts = []
    for lv in range(1, 51):
        x = L + (W - L - R) * (lv - 1) / 49
        y = T + (H - T - B) * (1 - tot[lv] / mx)
        pts.append(f"{x:.1f},{y:.1f}")
    grid = ""
    for v in (50000, 100000, 150000, 200000):
        if v > mx:
            continue
        y = T + (H - T - B) * (1 - v / mx)
        grid += f'<line x1="{L}" x2="{W - R}" y1="{y:.1f}" y2="{y:.1f}" class="cg"/><text x="{L - 8}" y="{y + 4:.1f}" class="ct" text-anchor="end">{v // 10000}万</text>'
    marks = ""
    for lv in (10, 20, 30, 40, 50):
        x = L + (W - L - R) * (lv - 1) / 49
        y = T + (H - T - B) * (1 - tot[lv] / mx)
        marks += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" class="cm"/><text x="{x:.1f}" y="{H - 12}" class="ct" text-anchor="middle">Lv{lv}</text>'
        marks += f'<text x="{x - 6:.1f}" y="{y - 10:.1f}" class="cv" text-anchor="end">{_num(tot[lv])}</text>'
    return f'''<svg class="curve" viewBox="0 0 {W} {H}" role="img" aria-label="Lv ごとの、そこまでに要る経験値の合計。Lv10 で {_num(tot[10])}、Lv40 で {_num(tot[40])}、Lv50 で {_num(tot[50])}。">
      {grid}<line x1="{L}" x2="{W - R}" y1="{H - B}" y2="{H - B}" class="ca"/><polyline points="{" ".join(pts)}" class="cl"/>{marks}</svg>'''


def wiki_index():
    allnodes = [(i, p, n) for i, p in enumerate(HW["paths"]) for n in p["nodes"]]
    cards = ""
    for i, p in enumerate(HW["paths"]):
        cap = next(x for x in p["nodes"] if x["tier"] == 4)
        cards += f'''<a href="wiki-{p["id"]}.html" class="wpc" style="--c:{_PCOL[i]}">
        <span class="wpc-k">{p["k"]}</span>
        <span class="wpc-b"><b class="disp">{p["name"]}</b><span>{_E(p["desc"][0])}</span><small>奥義「{_E(cap["name"])}」</small></span>
        <span class="wpc-arrow" aria-hidden="true"></span>
      </a>'''
    rows = ""
    for i, p, n in allnodes:
        k = n["kind"]
        tier = "奥義" if n["tier"] == 4 else _TIER[n["tier"]]
        rows += f'''<a href="wiki-{p["id"]}.html#{n["id"]}" class="sk" style="--c:{_PCOL[i]}" data-path="{p["id"]}" data-kind="{k}" data-tier="{n["tier"]}" data-q="{_E(n["name"] + " " + _desc(n) + " " + " ".join(n["effect"]) + " " + p["name"] + " " + n["id"])}">
        <span class="sk-p">{p["k"]}</span><span class="sk-n"><b>{_E(n["name"])}</b><small>{_E(_desc(n))}</small></span><span class="sk-k k{k}">{_KIND[k]}</span><span class="sk-t dot">{tier}</span><span class="sk-l dot">Lv{n["req"][0]}{"〜" + str(n["req"][-1]) if len(n["req"]) > 1 else ""}</span>
      </a>'''
    pchips = "".join(f'<button type="button" class="chip-f" data-f="path" data-v="{p["id"]}" style="--c:{_PCOL[i]}">{p["k"]}</button>' for i, p in enumerate(HW["paths"]))
    kchips = "".join(f'<button type="button" class="chip-f" data-f="kind" data-v="{k}" style="--c:{_KIND_C[k]}">{_KIND[k]}</button>' for k in range(3))
    tchips = "".join(f'<button type="button" class="chip-f" data-f="tier" data-v="{t}" style="--c:var(--amber)">{_TIER[t]}</button>' for t in (1, 2, 3, 4))
    acts = [(i, p, n) for i, p, n in allnodes if n["kind"] == 2]
    arows = "".join(f'<tr><th><a href="wiki-{p["id"]}.html#{n["id"]}" style="color:{_PCOL[i]}">{_E(n["name"])}</a></th><td>{p["name"]}</td><td class="n">{n["gauge"]}</td><td class="n">{" → ".join(_sec(c) for c in n["cooldown"])}</td><td>{_E(n["effect"][-1])}</td></tr>' for i, p, n in acts)
    togs = [(i, p, n) for i, p, n in allnodes if n["kind"] == 1]
    def _lvs(n):
        return " → ".join(f"Lv{x}" for x in n["req"])
    grows = "".join(f'<tr><th><a href="wiki-{p["id"]}.html#{n["id"]}" style="color:{_PCOL[i]}">{_E(n["name"])}</a></th><td>{p["name"]}</td><td class="n">{_lvs(n)}</td><td>{_E(_desc(n))}</td><td>{_E(n["effect"][-1])}</td></tr>' for i, p, n in togs)
    trows = "".join(f'<tr><th style="color:{_PCOL[i]}">{p["name"]}</th><td>{_E(p["trial"])}</td><td>{_E(next(x for x in p["nodes"] if x["tier"] == 4)["name"])}</td></tr>' for i, p in enumerate(HW["paths"]))
    def _twhen(t):
        w = []
        if t.get("minLv"): w.append(f'Lv{t["minLv"]}から')
        if t.get("maxLv", -1) >= 0: w.append(f'Lv{t["maxLv"]}まで')
        if t.get("need"): w.append("やったことがある人")
        return "・".join(w) or "だれでも"
    taskrows = "".join(f'<tr><th style="color:{_PCOL[t["path"]]}">{HW["paths"][t["path"]]["k"]}</th><td>{_E(t["text"])}</td><td class="mu">{_twhen(t)}</td><td class="n">+{t["xp"]}</td></tr>' for t in HW["tasks"])
    tot = HW["total"]
    hero = _wiki_hero("技 Wiki", "よく遊ぶ道から技を選んで、効果と必要なレベルを確認しよう。", "#5AAAFF", "", CH_ICONS["hiwaza"], "HIWAZA WIKI")
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    {_wiki_side("top")}
    <div class="wk-main">
      <nav class="wk-jump find-first" aria-label="技を探す"><a href="#all">名前・効果で技を探す</a><a href="#actives">発動技</a><a href="#toggles">切替技</a><a href="#tasks">今日の務め</a></nav>
      <details class="totals"><summary>技の数と内訳</summary>
      <div class="wk-stats big">
        <div><b class="dot">10</b><span>道</span></div><div><b class="dot">{len(allnodes)}</b><span>技</span></div><div><b class="dot">{len(acts)}</b><span>使う技（発動）</span></div><div><b class="dot">{len(togs)}</b><span>切り替える技</span></div><div><b class="dot">{len(HW["fish"])}</b><span>灯魚</span></div><div><b class="dot">{len(HW["tasks"])}</b><span>務め</span></div>
      </div>
      </details>

      <h2 class="disp h2 wk-h" id="paths">10の道</h2>
      <div class="wpcs">{cards}</div>

      <div class="wk-bands" style="margin-top:28px"><a href="wiki-combo.html" class="wiki-band"><span class="wb-k dot">5.0</span><span class="wb-b"><b class="disp">合わせ技と熟練</b><span>ちがう道の2つの技で目覚める20種。使うほど育つ技の見た目。</span></span><span class="wb-go">見る<i></i></span></a><a href="wiki-hiden.html" class="wiki-band"><span class="wb-k dot">5.1</span><span class="wb-b"><b class="disp">秘伝</b><span>技を別の形に化けさせる書、20種。読み方・かけら・手に入る所。</span></span><span class="wb-go">見る<i></i></span></a></div>
      <a href="wiki-ude.html" class="wiki-band" style="margin-top:16px"><span class="wb-k dot">5.2</span><span class="wb-b"><b class="disp">腕試し</b><span>道ごとの10の挑戦。並・上・達人・名人と、ごほうび。</span></span><span class="wb-go">見る<i></i></span></a>
      <a href="wiki-build.html" class="wiki-band cmd-band" style="margin-top:16px"><span class="wb-k dot">BUILD</span><span class="wb-b"><b class="disp">技の組み立て</b><span>道の Lv を決めて技を選ぶと、技の種と条件をその場で計算。組み立てはリンクで共有できます。</span></span><span class="wb-go">組み立てる<i></i></span></a>

      <h2 class="disp h2 wk-h" id="all">すべての技を探す</h2>
      <div class="finder">
        <label class="find"><span class="sr">技を探す</span><input type="search" id="wq" placeholder="名前・効き目で探す（例：まとめ、気力、落下）" autocomplete="off"><kbd class="dot">/</kbd></label>
        <div class="filters"><div class="fg"><span class="fl-l">道</span>{pchips}</div><div class="fg"><span class="fl-l">種類</span>{kchips}</div><div class="fg"><span class="fl-l">段</span>{tchips}</div></div>
        <p class="find-n mu" aria-live="polite"><b class="dot" id="wn">{len(allnodes)}</b> の技 <button type="button" class="clear" id="wclear" hidden>しぼりこみを消す</button></p>
        <div class="sks" id="wl">{rows}</div>
        <p class="wk-empty" id="wempty" hidden>見つかりませんでした。ことばを短くしてみてください。</p>
      </div>

      <h2 class="disp h2 wk-h" id="grow">育て方</h2>
      <div class="grow2">
        <div><h3 class="disp h3">Lv と経験値</h3><p class="mu">Lv が1上がるごとに、その道の技の種が1。Lv50 で、その道の技はすべて覚えられます（余る道もあります）。Lv50 の先は「極み」の★（{_num(HW["starNeed"])} ごとに1つ・★10から先は重くなる・★{HW["maxStar"]} まで）。★は、道の先の「極意」を育てるのに使います。</p>{_curve_svg()}
          <div class="lvsteps">{"".join(f'<div><small>Lv{l} まで</small><b>{_num(tot[l])}</b></div>' for l in (10, 20, 40, 50))}</div></div>
        <div><h3 class="disp h3" id="daily">今日の伸び</h3>
          <div class="gtiles">
            <div class="gt wide"><b>{_num(HW["dailyXp"])}<small>／日・道ごと</small></b><strong>ふつうに育つ量</strong><span>道ごとに数えます。掘る日と釣る日を分けても、損はありません。</span></div>
            <div class="gt" style="--c:#E0453A"><b>{int(HW["overflow"] * 100)}<small>%</small></b><strong>超えた分</strong><span>伸びを使い切ったあとも、少しは育ちます。</span></div>
            <div class="gt" style="--c:#6FD39A"><b>{HW["bankDays"]}<small>日ぶん</small></b><strong>貯まる</strong><span>遊べなかった日の伸びは、あとで使えます。</span></div>
            <div class="gt" style="--c:#9AA3B5"><b>{int(HW["chainXp"] * 100)}<small>%</small></b><strong>技がいっしょに壊した分</strong><span>まとめ掘り・一本切りなど。</span></div>
            <div class="gt" style="--c:#5AAAFF"><b>別<small>勘定</small></b><strong>務めのごほうび</strong><span>今日の伸びを使いません。</span></div>
          </div>
          <p class="mu wk-small">放置（視点が5分動かない）中、クリエイティブ、自分で置いたブロック、石の製造機では育ちません。</p></div>
      </div>

      <h2 class="disp h2 wk-h" id="trials">奥義の試練</h2>
      <div class="tbl-wrap"><table><thead><tr><th>道</th><th>試練</th><th>奥義</th></tr></thead><tbody>{trows}</tbody></table></div>

      <h2 class="disp h2 wk-h" id="actives">使う技（発動）の一覧</h2>
      <p class="mu wk-p">主技は <b>しゃがみ2回</b>、副技は <b>しゃがんで F</b>。<span class="kbd">/waza use</span> で一覧から使うこともできます。気力は灯籠の灯りの中でたまります。</p>
      <div class="tbl-wrap"><table><thead><tr><th>技</th><th>道</th><th>気力</th><th>待ち時間（段ごと）</th><th>いちばん上の段</th></tr></thead><tbody>{arows}</tbody></table></div>

      <h2 class="disp h2 wk-h" id="toggles">切り替える技（切替）の一覧</h2>
      <p class="mu wk-p">覚えると、いつでもオン／オフできる技です。<span class="kbd">/waza kiri</span>（技の画面の「切り替える技」）で、覚えた技がまとめて並び、<b>押すだけ</b>でオン／オフできます（ぜんぶオン・ぜんぶオフも）。技の木で右クリックしても切りかわります。まとめ掘りや一本切りなど、いらないときは止めておけます。気力を使うものは説明に書いてあります。</p>
      <div class="tbl-wrap"><table><thead><tr><th>技</th><th>道</th><th>覚える Lv（段ごと）</th><th>どんな技</th><th>いちばん上の段</th></tr></thead><tbody>{grows}</tbody></table></div>

      <h2 class="disp h2 wk-h" id="tasks">今日の務め（{len(HW["tasks"])}種から毎日3つ）</h2>
      <p class="mu wk-p">3つは道がすべてちがいます。1つめは「好きなこと」（はじめの支度）やいちばんよくやっていること、2つめはふだんやっていること、3つめはたまにはちがう道から。道が Lv30 をこえると、大きな務め（ごほうびも多い）に変わります。釣ったことがない人に灯魚の務めは出ません。できない日は、まだ果たしていない務めを <b>1日1回だけ引き直せます</b>（画面でシフト＋クリック・統合版は「引き直す」）。</p>
      <div class="tbl-wrap"><table><thead><tr><th>道</th><th>務め</th><th>出る人</th><th>経験値</th></tr></thead><tbody>{taskrows}</tbody></table></div>
      <p class="mu wk-small">果たすと経験値と気力 +20。3つすべて果たすと加護のかけら。毎日0時（日本時間）に入れ替わります。釣りは視点をあまり動かさないので、20分までは放置にしません。</p>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


def wiki_fish():
    groups = HW["groups"]
    rar = HW["rarity"]
    rc = ["", "#E9EEF6", "#55FF55", "#55FFFF", "#FF55FF", "#FFAA00"]
    gname = {g["id"]: g["name"] for g in HW["grounds"]}
    cards = ""
    for f in HW["fish"]:
        r = f["rarity"]
        secret = f["name"] is None
        name = ("？？？（ヌシ）" if f["nushi"] else "？？？") if secret else _E(f["name"])
        when = "この釣り場の魚をすべて釣ったあと" if f["nushi"] else f["when"]
        tags = ('<span class="fc-g nushi">ヌシ</span>' if f["nushi"] else "") + ('<span class="fc-g season">季節の魚</span>' if f["seasonal"] else "")
        cards += f'''<li class="fc{" secret" if secret else ""}"{"" if secret else f' id="f-{f["id"]}"'} style="--c:{rc[r]}" data-g="{f["group"]}" data-r="{r}">
        <div class="fc-top"><span class="fc-r dot">{"◆" * r}<s>{"◇" * (5 - r)}</s> {rar[r]}</span><span class="fc-tags"><span class="fc-g">{_E(groups[f["group"]])}</span>{tags}</span></div>
        <b class="fc-n">{name}</b>
        <p class="fc-c"><span>どこで</span>{_E(f["where"])}</p>
        <p class="fc-c"><span>いつ</span>{_E(when)}</p>
        {"" if secret else f'<p class="fc-f mu">{_E(f["flavor"])}</p>'}
        <p class="fc-s dot">{("？" if secret else f'{f["min"]:g}〜{f["max"]:g}cm')}</p>
      </li>'''
    gchips = "".join(f'<button type="button" class="chip-f" data-f="g" data-v="{i}" style="--c:#4FD8C8">{_E(g)}</button>' for i, g in enumerate(groups))
    rchips = "".join(f'<button type="button" class="chip-f" data-f="r" data-v="{i}" style="--c:{rc[i]}">{rar[i]}</button>' for i in range(1, 6))
    counts = " ・ ".join(f'{rar[i]} {sum(1 for f in HW["fish"] if f["rarity"] == i)}' for i in range(1, 6))
    hero = _wiki_hero("灯魚図鑑", f"全{len(HW['fish'])}種（{counts}）・{len(HW['grounds'])}の釣り場。どこで・いつ釣れるかは、ゲームの図鑑と同じだけ載せています。秘・幻とヌシの名前は、釣ってからのお楽しみ。", "#4FD8C8",
                      '', CH_ICONS["fish"], "HIUO", wk="hiuo")
    esc = HW["escape"]
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    <nav class="wside" aria-label="Wiki の目次"><p class="dot wside-h">灯魚 Wiki</p><a href="#fl" aria-current="page"><span class="ws-k" style="--c:#4FD8C8">魚</span>灯魚図鑑</a><a href="#how" style="--c:#4FD8C8"><span class="ws-k">理</span>灯魚のしくみ</a>{_wiki_others("hiuo")}</nav>
    <div class="wk-main">
      <div class="finder fishf">
        <div class="filters"><div class="fg"><span class="fl-l">群</span>{gchips}</div><div class="fg"><span class="fl-l">珍しさ</span>{rchips}</div></div>
        <p class="find-n mu" aria-live="polite"><b class="dot" id="fn">{len(HW["fish"])}</b> 種 <button type="button" class="clear" id="fclear" hidden>しぼりこみを消す</button></p>
        <ul class="fcs" id="fl">{cards}</ul>
      </div>
      <h2 class="sr" id="how">灯魚のしくみ</h2>
      <div class="three">
        <div><h3 class="h3 disp">釣り場とヌシ</h3><p class="mu">魚はそれぞれ住む釣り場が決まっています（野山の魚はその土地の水ならどこでも、特別の魚はどこの水でも）。釣り場の魚をすべて釣ると、その釣り場のヌシがかかるようになります。季節の魚は数えません。</p></div>
        <div><h3 class="h3 disp">逃げると大物との勝負</h3><p class="mu">珍は {int(esc[2] * 100)}% ほど逃げます（技「糸さばき」で下がる）。稀・秘・幻とヌシは「大物との勝負」：右クリック長押しで巻き、張りが赤くなったら離す。逃げられた魚は、名前が図鑑に残ります。</p></div>
        <div><h3 class="h3 disp">珍しい魚を出すには</h3><p class="mu">技の「目利き」、竿の付呪「宝釣り」（1段 +20%）、灯りの中、釣りの明かり・群れ、寄せ餌で、珍しい魚がかかりやすくなります。まだ釣っていない魚は「灯釣り」と新顔の餌で。</p></div>
      </div>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


WIKI_PAGES = [("wiki.html", "技 Wiki｜灯原", "技のすべて。10の道・130の技の効き目と要るLv・技の種・気力・待ち時間、奥義の試練、今日の務め、灯魚図鑑。", wiki_index())]
WIKI_PAGES += [(f"wiki-{p['id']}.html", f"{p['name']}｜技 Wiki｜灯原", f"{p['name']}の13の技（{'・'.join(n['name'] for n in p['nodes'][:5])}…）の効き目、要るLv・技の種、技の木、育つこと、奥義の試練。", wiki_path(i))
               for i, p in enumerate(HW["paths"])]
WIKI_PAGES += [("wiki-hiuo.html", "灯魚図鑑｜灯魚 Wiki｜灯原", f"灯魚{len(HW['fish'])}種の珍しさ・大きさ・水辺・手がかり。", wiki_fish())]


# ───────────────────────── 実績 Wiki ─────────────────────────
_MC = {"0": "#3A3F55", "1": "#5A5AFF", "2": "#3CC83C", "3": "#3CC8C8", "4": "#E04848", "5": "#C77DFF", "6": "#FFAA00", "7": "#AAB0BD", "8": "#7A8295", "9": "#7C7CFF",
       "a": "#55FF55", "b": "#55FFFF", "c": "#FF5555", "d": "#FF55FF", "e": "#FFFF55", "f": "#FFFFFF"}
_AK_SLUG = ["light", "night", "hunt", "travel", "craft", "life", "fest", "secret"]
_AK_COL = [_MC[c["mc"][0]] for c in AK["cats"]]
_TCOL = ["", "#55FF55", "#55FFFF", "#FF55FF", "#FFAA00", "#FF5555"]
_TNAME = ["", "易", "並", "難", "極", "伝"]
_TFEEL = ["", "すぐ届く", "少し続ければ", "腰を据えて", "何週間も", "季節をまたいで"]
_AK_ICON = {0: CH_ICONS["lantern"], 1: CH_ICONS["night"], 2: CH_ICONS["higui"], 3: CH_ICONS["more"], 4: CH_ICONS["hiwaza"], 5: CH_ICONS["buff"], 6: ICONS["events.html"], 7: CH_ICONS["akashi"]}


def _dia(t):
    return f'<span class="dia" style="--t:{_TCOL[t]}" aria-label="難度 {_TNAME[t]}">{"◆" * t}<s>{"◇" * (5 - t)}</s></span>'


def _ak_medal(t, hidden=False):
    c = "#5A6070" if hidden else _TCOL[t]
    return pix(CH_ICONS["akashi"], "md").replace('<svg class="md"', f'<svg class="md" style="--t:{c}"')


def _rewards(x, full=True):
    t = AK["tiers"][x["tier"] - 1]
    out = []
    if full:
        out.append(f'<li class="rw-p"><b class="dot">+{t["points"]}</b>実績の点</li>')
        out.append(f'<li class="rw-x"><b class="dot">+{t["xp"]}</b>経験値</li>')
        if t["frag"]:
            out.append(f'<li class="rw-f"><b class="dot">×{t["frag"]}</b>加護のかけら</li>')
    if x.get("title"):
        out.append(f'<li class="rw-t">称号<b>{_E(x["title"])}</b></li>')
    if x.get("tint"):
        r, g, b = x["tint"]["rgb"]
        out.append(f'<li class="rw-c" style="--rgb:rgb({r},{g},{b})">灯りの色<b>{_E(x["tint"]["name"])}</b></li>')
    if x.get("trail"):
        out.append(f'<li class="rw-s">足跡<b>{_E(x["trail"])}</b></li>')
    if x.get("item"):
        out.append(f'<li class="rw-i">品物<b>{_E(x["item"])}</b></li>')
    return "".join(out)


def _rw_keys(x):
    return " ".join(k for k in ("title", "tint", "trail", "item") if x.get(k))


def _ak_defs(c):
    return [x for x in AK["defs"] if x["cat"] == c]


def _ak_series(c):
    """段でつながった実績をひとまとめにする（[最初の段, …]）。ひとつきりのものは長さ1。"""
    ds = _ak_defs(c)
    byid = {x["id"]: x for x in ds if x["id"]}
    nxt = {x["prev"]: x for x in ds if x.get("prev")}
    out = []
    for x in ds:
        if x["hidden"] or x.get("prev"):
            continue
        chain = [x]
        while chain[-1]["id"] in nxt:
            chain.append(nxt[chain[-1]["id"]])
        out.append(chain)
    return out


def _ak_hid_ix(c):
    return [i for i, x in enumerate(_ak_defs(c)) if x["hidden"]]


def _ak_side(cur):
    items = f'<a href="akashi.html"{" aria-current=\"page\"" if cur == "top" else ""}><span class="ws-k" style="--c:var(--pink)">≡</span>実績 Wiki のはじめ</a>'
    for i, c in enumerate(AK["cats"]):
        items += f'<a href="akashi-{_AK_SLUG[i]}.html" style="--c:{_AK_COL[i]}"{" aria-current=\"page\"" if cur == i else ""}><span class="ws-k">{c["k"]}</span>{c["name"]}<small class="dot">{len(_ak_defs(i))}</small></a>'
    items += _wiki_others("akashi")
    return f'<nav class="wside" aria-label="実績 Wiki の目次"><p class="dot wside-h">実績 Wiki</p>{items}</nav>'


def _ak_hero(title, lead, color, crumb, icon_rows, sub):
    ic = pix(icon_rows, "ch-ic big") if icon_rows else ""
    return f'''<div class="hero ch-hero wk-hero" style="--c:{color}">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div>
  <div class="wrap phead" id="content">
    {_wiki_switch("akashi")}
    {_wiki_crumb("akashi", crumb)}
    <div class="ch-head">{ic}<div><p class="ch-big dot">{sub}</p><h1 class="disp h1-sub">{title}</h1></div></div>
    <p class="lead">{lead}</p>
  </div>
</div>'''


def _ak_card(x, c):
    """実績の札（章のページ）。"""
    if x["hidden"]:
        n = _ak_hid_ix(c).index(_ak_defs(c).index(x)) + 1
        return f'''<article class="ac hid" id="h{n}" style="--t:#5A6070">
      <div class="ac-m">{_ak_medal(x["tier"], True)}</div>
      <div class="ac-b"><header><h3 class="disp">？？？</h3>{_dia(x["tier"])}</header>
      <p class="ac-hint">「{_E(x["hint"])}」</p>
      <p class="ac-foot mu"><span>秘められた実績</span><span>得ると、名前と条件が明かされます</span></p></div>
    </article>'''
    stage = f'<span class="ac-st dot">第{x["stage"]}段 / 全{x["stages"]}段</span>' if x["stages"] > 1 else ""
    prev = next((y for y in _ak_defs(c) if y["id"] == x["prev"]), None) if x.get("prev") else None
    need = f'<p class="ac-need"><span>現れる条件</span>前の段「<a href="#{prev["id"]}">{_E(prev["name"])}</a>」を得る</p>' if prev else ""
    return f'''<article class="ac" id="{x["id"]}" style="--t:{_TCOL[x["tier"]]}">
      <div class="ac-m">{_ak_medal(x["tier"])}</div>
      <div class="ac-b"><header><h3 class="disp">{_E(x["name"])}</h3>{_dia(x["tier"])}{stage}</header>
      <p class="ac-d">{"<br>".join(_E(s) for s in x["desc"])}</p>
      {('<p class="ac-tip"><span>ヒント</span>' + _E(x["tip"]) + '</p>') if x.get("tip") else ""}
      <p class="ac-goal"><span>目標</span><b class="dot">{_E(x["goal"])}</b></p>
      <ul class="rw">{_rewards(x)}</ul>
      {need}</div>
    </article>'''


def _ak_track(chain, c):
    nodes = ""
    for x in chain:
        nodes += f'''<a href="#{x["id"]}" class="tk-n" style="--t:{_TCOL[x["tier"]]}"><i class="tk-l"></i><b>{_E(x["name"])}</b><span class="dot">{_E(x["goal"])}</span>{"<em>" + ("称号" if x.get("title") else "色" if x.get("tint") else "足跡" if x.get("trail") else "品物") + "</em>" if _rw_keys(x) else ""}</a>'''
    head = chain[0]["desc"][0]
    return f'<div class="tk" style="--n:{len(chain)}"><p class="tk-h"><span class="dot">{len(chain)}段</span>{_E(head)}</p><div class="tk-r">{nodes}</div></div>'


def akashi_cat(c):
    cat = AK["cats"][c]
    color = _AK_COL[c]
    ds = _ak_defs(c)
    series = _ak_series(c)
    chains = [s for s in series if len(s) > 1]
    singles = [s[0] for s in series if len(s) == 1]
    hid = [x for x in ds if x["hidden"]]
    pts = sum(AK["tiers"][x["tier"] - 1]["points"] for x in ds)
    tracks = "".join(_ak_track(s, c) for s in chains)
    order = [x for s in chains for x in s] + singles
    cards = "".join(_ak_card(x, c) for x in order)
    hcards = "".join(_ak_card(x, c) for x in hid)
    tiers = [sum(1 for x in ds if x["tier"] == t) for t in range(1, 6)]
    tbar = "".join(f'<i style="--t:{_TCOL[t + 1]};flex:{n}" title="{_TNAME[t + 1]} {n}"></i>' for t, n in enumerate(tiers) if n)
    prv, nx = (c - 1, c + 1)
    pg = lambda j, cls, lab: (f'<a href="akashi-{_AK_SLUG[j]}.html" class="pg {cls}" style="--c:{_AK_COL[j]}"><small class="dot">{lab}</small><b>{AK["cats"][j]["name"]}</b><span class="mu">{_E(AK["cats"][j]["desc"][0])}</span></a>' if 0 <= j < 8 else
                              f'<a href="akashi.html" class="pg {cls}" style="--c:var(--pink)"><small class="dot">{lab}</small><b>実績 Wiki のはじめ</b><span class="mu">すべての実績の一覧と、位・報酬。</span></a>')
    hero = _ak_hero(cat["name"], _E(cat["desc"][0] + cat["desc"][1]), color, f'<span aria-hidden="true">›</span><span>{cat["name"]}</span>', _AK_ICON[c], f'CHAPTER {c + 1:02d} ／ 08')
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    {_ak_side(c)}
    <div class="wk-main">
      <div class="wk-stats" style="--c:{color}">
        <div><b class="dot">{len(ds)}</b><span>実績</span></div><div><b class="dot">{len(chains)}</b><span>段の道</span></div><div><b class="dot">{_num(pts)}</b><span>章の実績の点</span></div><div><b class="dot">{len(hid)}</b><span>秘められた実績</span></div>
      </div>
      <div class="tbar" aria-label="難度の内わけ">{tbar}</div>
      <p class="tlg mu">{"".join(f'<span style="--t:{_TCOL[t + 1]}">{_TNAME[t + 1]} {n}</span>' for t, n in enumerate(tiers))}</p>
      {f'<h2 class="disp h2 wk-h">段の道</h2><p class="mu wk-p">同じ記録の実績は段になっていて、前の段を得ると次の段が現れます。押すと、その実績の札へ。</p><div class="tks">{tracks}</div>' if chains else ""}
      <h2 class="disp h2 wk-h">実績のすべて</h2>
      <div class="acs">{cards}</div>
      {f'<h2 class="disp h2 wk-h">秘められた実績</h2><p class="mu wk-p">名前も条件も伏せられた実績。手がかりはひとことだけ。得ると、ゲームの中で明かされます。</p><div class="acs">{hcards}</div>' if hid else ""}
      <nav class="pager wk-pager" aria-label="前後の章">{pg(prv, "prev", "← 前の章")}{pg(nx, "next", "次の章 →")}</nav>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


def akashi_index():
    ds = AK["defs"]
    cards = ""
    for i, c in enumerate(AK["cats"]):
        d = _ak_defs(i)
        cards += f'''<a href="akashi-{_AK_SLUG[i]}.html" class="akc" style="--c:{_AK_COL[i]}">
        <span class="akc-k">{c["k"]}</span>
        <span class="akc-b"><b class="disp">{c["name"]}</b><span>{_E(c["desc"][0])}</span></span>
        <span class="akc-n">{len(d)}件</span>
      </a>'''
    rows = ""
    hidn = {i: 0 for i in range(8)}
    for x in ds:
        c = x["cat"]
        if x["hidden"]:
            hidn[c] += 1
            href = f'akashi-{_AK_SLUG[c]}.html#h{hidn[c]}'
            q = f'秘 ？？？ {x["hint"]} {AK["cats"][c]["name"]}'
            nm, sm = "？？？", "「" + _E(x["hint"]) + "」"
        else:
            href = f'akashi-{_AK_SLUG[c]}.html#{x["id"]}'
            q = " ".join(filter(None, [x["name"], " ".join(x["desc"]), x["goal"], x.get("title"), (x.get("tint") or {}).get("name"), x.get("trail"), x.get("item"), AK["cats"][c]["name"]]))
            nm, sm = _E(x["name"]), _E(x["desc"][0])
        marks = "".join(f'<i class="m-{k}" title="{t}">{t[0]}</i>' for k, t in (("title", "称号"), ("tint", "色"), ("trail", "足跡"), ("item", "品物")) if x.get(k))
        rows += f'''<a href="{href}" class="ak{" hid" if x["hidden"] else ""}" style="--c:{_AK_COL[c]};--t:{_TCOL[x["tier"]]}" data-cat="{c}" data-tier="{x["tier"]}" data-rw="{_rw_keys(x) or "none"}" data-q="{_E(q)}">
        <span class="sk-p">{AK["cats"][c]["k"]}</span><span class="sk-n"><b>{nm}</b><small>{sm}</small></span><span class="ak-r">{marks}</span>{_dia(x["tier"])}<span class="sk-l dot">{_E(x["goal"] or "—")}</span>
      </a>'''
    cchips = "".join(f'<button type="button" class="chip-f" data-f="cat" data-v="{i}" style="--c:{_AK_COL[i]}">{c["k"]}</button>' for i, c in enumerate(AK["cats"]))
    tchips = "".join(f'<button type="button" class="chip-f" data-f="tier" data-v="{t}" style="--c:{_TCOL[t]}">{_TNAME[t]}</button>' for t in range(1, 6))
    rchips = "".join(f'<button type="button" class="chip-f" data-f="rw" data-v="{k}" style="--c:var(--amber)">{t}</button>' for k, t in (("title", "称号"), ("tint", "灯りの色"), ("trail", "足跡"), ("item", "品物")))
    tiles = ""
    for t in range(1, 6):
        ti = AK["tiers"][t - 1]
        n = sum(1 for x in ds if x["tier"] == t)
        tiles += f'''<div class="tt" style="--t:{_TCOL[t]}"><p>{_dia(t)}</p><b class="disp">{_TNAME[t]}</b><span class="tt-f">{_TFEEL[t]}</span>
          <dl><div><dt>実績の点</dt><dd class="dot">{ti["points"]}</dd></div><div><dt>経験値</dt><dd class="dot">{ti["xp"]}</dd></div><div><dt>かけら</dt><dd class="dot">{ti["frag"] or "—"}</dd></div></dl><span class="tt-n dot">{n} 個</span></div>'''
    mx = AK["ranks"][-1]["need"]
    ladder = ""
    for i, r in enumerate(AK["ranks"]):
        rc = _MC[r["mc"][0]]
        rw = []
        if i > 0:
            rw.append(f'称号「{_E(r["name"])}」')
        if r.get("trail"):
            rw.append(f'足跡「{_E(r["trail"])}」')
        if r.get("tint"):
            rw.append(f'灯りの色「{_E(r["tint"]["name"])}」')
        ladder += f'''<li style="--r:{rc};--w:{max(1.2, r["need"] / mx * 100):.1f}%"><span class="rk-i dot">{i + 1:02d}</span><b class="disp">{_E(r["name"])}</b><span class="rk-b"><i></i></span><span class="rk-n dot">{_num(r["need"])}</span><span class="rk-w">{" ・ ".join(rw) or "はじまりの位"}</span></li>'''
    titles = "".join(f'<li{" class=hid" if t["id"] is None else ""}><b>{_E(t["t"]) if t["t"] else "？？？"}</b><span>{_E(t["how"])}</span></li>' for t in AK["titles"])
    trails = "".join(f'<li><b>{_E(t["name"])}</b><span>{_E(t["how"])}</span></li>' for t in AK["trails"])
    tints = [(x["tint"]["name"], x["tint"]["rgb"], x["name"]) for x in ds if x.get("tint")] + [(r["tint"]["name"], r["tint"]["rgb"], "位「" + r["name"] + "」") for r in AK["ranks"] if r.get("tint")] \
        + [(e["tint"]["name"], e["tint"]["rgb"], "絵巻「" + e["name"] + "」") for e in AK.get("emaki", []) if e.get("tint")]
    _by = {x["id"]: x for x in ds}
    _ED = [("はじめ", "#8BD18F"), ("なかば", "#7FD3FF"), ("おく", "#C9A0FF")]
    emk = ""
    for e in AK.get("emaki", []):
        nm, col = _ED[e["depth"]]
        rw = [f'実績の点 +{e["points"]}'] + ([f'称号「{_E(e["title"])}」'] if e.get("title") else []) + ([f'灯りの色「{_E(e["tint"]["name"])}」'] if e.get("tint") else []) + ([f'足跡「{_E(e["trail"])}」'] if e.get("trail") else [])
        items = "・".join(_E(_by[i]["name"]) for i in e["ids"] if i in _by)
        emk += f'<li style="--c:{col}"><span class="em-d dot">{nm}</span><b class="disp">{_E(e["name"])}</b><span class="mu">{_E(e["desc"])}</span><small>{items}</small><em>{" ・ ".join(rw)}</em></li>'
    tintl = "".join(f'<li style="--rgb:rgb({c[0]},{c[1]},{c[2]})"><i></i><b>{_E(n)}</b><span>{_E(h)}</span></li>' for n, c, h in tints)
    hero = _ak_hero("実績 Wiki", f"灯原だけの進捗、{len(ds)}の実績。8つの章・5つの難度・10の位と、称号・灯りの色・足跡の手に入れ方。プラグインの定義からそのまま作りました。", "#F29BB8", "", CH_ICONS["akashi"], "AKASHI WIKI")
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    {_ak_side("top")}
    <div class="wk-main">
      <nav class="wk-jump find-first" aria-label="実績を探す"><a href="#all">条件・報酬で実績を探す</a><a href="#tiers">難度と報酬</a><a href="#emaki">絵巻</a></nav>
      <details class="totals"><summary>実績の数と内訳</summary>
      <div class="wk-stats big" style="--c:var(--pink)">
        <div><b class="dot">{len(ds)}</b><span>実績</span></div><div><b class="dot">8</b><span>章</span></div><div><b class="dot">{_num(AK["total"])}</b><span>実績の点の合計</span></div><div><b class="dot">{len(AK["ranks"])}</b><span>位</span></div><div><b class="dot">{len(AK["titles"])}</b><span>称号</span></div><div><b class="dot">{len(AK["trails"])}</b><span>足跡</span></div>
      </div>
      </details>

      <h2 class="disp h2 wk-h" id="cats">8つの章</h2>
      <div class="akcs">{cards}</div>

      <h2 class="disp h2 wk-h" id="all">すべての実績を探す</h2>
      <div class="finder">
        <label class="find"><span class="sr">実績を探す</span><input type="search" id="aq" placeholder="名前・条件・報酬で探す（例：灯籠、朱月、称号）" autocomplete="off"><kbd class="dot">/</kbd></label>
        <div class="filters"><div class="fg"><span class="fl-l">章</span>{cchips}</div><div class="fg"><span class="fl-l">難度</span>{tchips}</div><div class="fg"><span class="fl-l">報酬</span>{rchips}</div></div>
        <p class="find-n mu" aria-live="polite"><b class="dot" id="an">{len(ds)}</b> の実績 <button type="button" class="clear" id="aclear" hidden>しぼりこみを消す</button></p>
        <div class="sks aks" id="al">{rows}</div>
        <p class="wk-empty" id="aempty" hidden>見つかりませんでした。ことばを短くしてみてください。</p>
      </div>

      <h2 class="disp h2 wk-h" id="tiers">5つの難度</h2>
      <p class="mu wk-p">報酬の実績の点・経験値・加護のかけらは難度で決まります。称号・灯りの色・足跡・品物は、実績ごとに追加でつきます。</p>
      <div class="tts">{tiles}</div>

      <h2 class="disp h2 wk-h" id="emaki">{len(AK.get("emaki", []))}の絵巻</h2>
      <p class="mu wk-p">章をまたいで、テーマで束ねた実績。束の実績をすべて得ると、実績の点と、そこでしか手に入らない称号・灯りの色・足跡がもらえます。前から持っている実績でそろっている絵巻は、入ったときにそろいます。<span class="kbd">/akashi emaki</span></p>
      <ul class="emk">{emk}</ul>

      <h2 class="disp h2 wk-h" id="week">今週の実績・月の実績・飾り棚</h2>
      <p class="mu wk-p">毎週月曜に、その人に合った3つの実績が「今週の実績」に選ばれます。得ると週の点（1つ12点）。<span class="kbd">/akashi week</span> とメニューの「いまやること」から。</p>
      <p class="mu wk-p"><b>月の実績</b>は、毎月1日にかわる、みんな同じ6つの目当て（夜・暮らし・灯原の遊びから2つずつ）。その月のうちに増えた分で数えます。1つごとに 15 実績の点と灯銭、6つそろえると +60 と、その月だけの称号「〇〇の灯」（霜月の灯 など）。<span class="kbd">/akashi tsuki</span></p>
      <p class="mu wk-p">自慢の実績は「飾り棚」に飾れます。はじめは3つ、位「灯師」で4つ、「夜渡り」で5つ。しゃがんで素手で人を右クリックすると、その人の画面が開き、「証を見る」で飾り棚・位・章の進みが見られます（<span class="kbd">/akashi miru 名前</span> でも）。どの実績にも「持っている人 ○%」と珍しさ（幻 1%未満・稀 5%未満・少 20%未満）が出ます。報酬は得たときに自動で届きます。</p>

      <h2 class="disp h2 wk-h" id="hall">証の殿堂</h2>
      <p class="mu wk-p">サーバーから自動で届きます（運営の手はいりません）。名前を出したくない人は、実績の「設定」で「サイトに名前を出さない」に。</p>
      <div class="akh" id="ak-hall">
        <div class="akh-box"><h3 class="disp h3" id="ak-month-h">今月の実績</h3><ul class="akh-month" id="ak-month"><li class="mu">サーバーから届くと、ここに出ます。</li></ul><p class="mu akh-n" id="ak-month-n"></p></div>
        <div class="akh-box"><h3 class="disp h3">番付</h3><ol class="akh-top" id="ak-top"><li class="mu">サーバーから届くと、ここに出ます。</li></ol></div>
        <div class="akh-box"><h3 class="disp h3">一番乗り</h3><p class="mu akh-sub">極・伝の実績を、灯原でだれより先に得た人。</p><ul class="akh-first" id="ak-first"><li class="mu">まだいません。</li></ul></div>
        <div class="akh-box"><h3 class="disp h3">珍しい実績</h3><p class="mu akh-sub">持っている人の少ない順。</p><ul class="akh-rare" id="ak-rare"><li class="mu">まだありません。</li></ul></div>
      </div>
      {_LIVE_JS}

      <h2 class="disp h2 wk-h" id="ranks">10の位</h2>
      <p class="mu wk-p">実績の点がたまると位が上がります。要る実績の点は決まっていて、実績が増えても遠くなりません。灯原の伝説の先は、{AK.get("depthStep", 400)} 実績の点ごとに「伝説の先の段」が深くなります。バーは、いちばん上の位までの道のり。</p>
      <ol class="rks">{ladder}</ol>

      <h2 class="disp h2 wk-h" id="rewards">見た目の報酬</h2>
      <div class="rwg">
        <div><h3 class="disp h3">灯りの色 <small class="dot">{len(tints)}</small></h3><ul class="tintl">{tintl}</ul>
             <h3 class="disp h3" style="margin-top:28px">足跡 <small class="dot">{len(AK["trails"])}</small></h3><ul class="nml">{trails}</ul></div>
        <div><h3 class="disp h3">称号 <small class="dot">{len(AK["titles"])}</small></h3><ul class="nml ttl">{titles}</ul></div>
      </div>
      <p class="mu wk-small">報酬はすべて、見た目か少しの手助けだけ。強さの差は開きません。秘められた実績の報酬は伏せてあります。</p>
      <nav class="pager wk-pager" aria-label="ほかの Wiki">{f'<a href="akashi-light.html" class="pg next" style="--c:{_AK_COL[0]}"><small class="dot">はじめの章 →</small><b>灯の章</b><span class="mu">{_E(AK["cats"][0]["desc"][0])}</span></a>'}<a href="wiki.html" class="pg prev" style="--c:#5AAAFF"><small class="dot">← もうひとつの Wiki</small><b>技 Wiki</b><span class="mu">10の道・130の技と、灯魚図鑑。</span></a></nav>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


AK_PAGES = [("akashi.html", "実績 Wiki｜灯原", f"実績{len(AK['defs'])}個のすべて。8つの章、難度と報酬（実績の点・経験値・かけら・称号・灯りの色・足跡）、段の道、10の位。秘められた実績は手がかりだけ。", akashi_index())]
AK_PAGES += [(f"akashi-{_AK_SLUG[i]}.html", f"{c['name']}｜実績 Wiki｜灯原", f"{c['name']}の{len(_ak_defs(i))}の実績。{c['desc'][0]}段の道、目標、報酬、秘められた実績の手がかり。", akashi_cat(i)) for i, c in enumerate(AK["cats"])]


# ───────────────────────── 紋 ─────────────────────────
# data/himon.json（プラグインの定義から書き出したもの）から作る。
HM = _wj.loads((pathlib.Path(__file__).parent / "data" / "himon.json").read_text(encoding="utf-8"))
HM_ICON = CH_ICONS["himon"]
_HM_G = [("w", "武器", {"SWORD", "AXE", "MACE"}), ("b", "弓・クロスボウ", {"BOW", "XBOW"}), ("t", "三叉槍", {"TRIDENT"}), ("s", "盾", {"SHIELD"}),
         ("a", "防具", {"HEAD", "CHEST", "LEGS", "FEET"}), ("e", "エリトラ", {"ELYTRA"}), ("g", "掘る・切る", {"PICK", "SHOVEL", "AXE"}), ("r", "釣り竿", {"ROD"})]
_re_n = _re.compile(r"(\d+(?:\.\d+)?)")


def _hm_desc(ds):
    """Lv ごとの説明を1行に。数字だけがちがうなら「10／20／30」とまとめる。"""
    if len(ds) == 1:
        return _E(ds[0])
    parts = [_re_n.split(d) for d in ds]
    if any(len(p) != len(parts[0]) for p in parts) or any(p[i] != parts[0][i] for p in parts for i in range(0, len(p), 2)):
        return "<br>".join(f"Lv{i + 1}：{_E(d)}" for i, d in enumerate(ds))
    out = ""
    for i, seg in enumerate(parts[0]):
        if i % 2 == 0:
            out += _E(seg)
        else:
            vals = [p[i] for p in parts]
            out += vals[0] if len(set(vals)) == 1 else '<b class="hm-v">' + "／".join(vals) + "</b>"
    return out


def _hm_tiers():
    R = HM["rarity"]
    M = HM["mumei"]
    up = int(round(HM["upgrade"] * 100))
    out = ""
    shelf = [r for r in R if r["shelf"]]
    for i, r in enumerate(shelf):
        nxt = f'{up}%で「{shelf[i + 1]["jp"]}」が出る' if i + 1 < len(shelf) else "秘へは上がらない"
        out += f'''<div class="hm-tier" style="--c:{r["hex"]}"><span class="hm-r disp">{r["jp"]}</span><b class="dot">{r["book"]}<small>Lv</small></b><span>＋ 引ける回数 {r["fuda"]} 枚</span><ul><li><b class="dot">{r["n"]}</b> 種</li><li>刻むとき <b class="dot">{r["engrave"]}</b> Lv</li><li>{nxt}</li></ul></div>'''
    tot = sum(M["weight"])
    hi = R[-1]
    odds = "・".join(f'{x["jp"]} {round(w / tot * 100)}%' for x, w in zip(R, M["weight"]))
    out += f'''<div class="hm-tier mumei" style="--c:{hi["hex"]}"><span class="hm-r disp">おまかせ</span><b class="dot">{M["lv"]}<small>Lv</small></b><span>＋ 引ける回数 {M["fuda"]} 枚</span><ul><li>すべての段から出る</li><li><b class="dot">秘 {M["weight"][-1]}%</b>（{hi["n"]}種）</li><li>{M["pity"]}冊で必ず秘</li></ul></div>'''
    return f'<div class="hm-tiers">{out}</div><p class="mu hm-odds">おまかせの紋書の出かた：{odds}。秘が出ないまま {M["pity"] - 1} 冊引くと、次の {M["pity"]} 冊目は必ず秘になります（秘が出ると、数えなおし）。</p>'


def _hm_fuda():
    M = HM["mumei"]
    return f'''{cards([("clock", "#E9C46A", "引ける回数は、遊んだ時間で", f"{HM['fudaMin']}分で1枚・{HM['fudaMax']}枚まで・はじめに{HM['fudaStart']}枚"), ("x", "#E0453A", "放置ではたまらない", "視点が動き、歩くか掘る・置くかした1分だけ"), ("star", "#FF55FF", "秘はおまかせの紋書からだけ", f"5%か、{M['pity']}冊目の天井")])}'''


_KARI = [("鉤縄", "旅", "釣り竿", "釣り針が刺さった場所へ飛ぶ（本物より弱く・5秒に1回）", "#4FD8C8"),
         ("二段跳び", "移動", "革のブーツ", "空中でもう一度跳べる（8秒に1回）", "#8FC3E8"),
         ("受け流し", "戦い", "石の剣", "しゃがんで剣を持つと、近くの攻撃を 15% で受け流す", "#E0453A"),
         ("不屈", "守り", "革の胸当て", "倒れるはずの一撃を、体力1で耐える（現実の2時間に1回）", "#F2B544")]


def _hm_kari():
    """旅立ちの紋（仮紋）：はじめての人が1つ選ぶ、弱い紋の写し。"""
    cs = "".join(f'<div class="kari" style="--c:{c}"><b class="disp">{n}</b><small>{who}の人に ・ {item}つき</small><p>{t}</p></div>' for n, who, item, t, c in _KARI)
    return f'''<div class="karis">{cs}</div>
      <p class="mu wk-small">はじめて入ると、4つから1つ選べます（<span class="kbd">/himon kari</span>・紋の画面の左下からも）。選ぶとその紋を刻んだ道具がもらえ、よい道具に替えたら「移す」で写せます。写しは持ち主にしか働きません。選び直しは1回だけ。
      <b>最初の夜を越す・鉄の道具か防具を作る・里に入る（または遊んだ時間10時間）</b>の3つで育ち、そろうと本物の紋 Lv1 になります。</p>'''


def _hm_rules():
    return f'''<ol class="hm-steps">
        <li><b>「刻む」を開く</b><span>画面の「刻む」か <span class="kbd">/himon engrave</span>。</span></li>
        <li><b>道具と紋書を置く</b><span>持ち物をクリックすると、道具と紋書がそれぞれの場所に入ります。刻めるかどうかは、その場で表示。</span></li>
        <li><b>刻む</b><span>段に応じた経験値（{HM["rarity"][0]["engrave"]}〜{HM["rarity"][-1]["engrave"]} Lv）を払います。重ねて Lv2 にするときは1.5倍、Lv3 は2倍。紋書はなくなります。</span></li>
      </ol>
      {cards([("star", "#E9C46A", "重ねて強く", "同じ紋・同じ Lv で1つ上がる"), ("lock", "#E9C46A", f"1つの道具に{HM['slots']}つまで", "秘は1つ・ふつうの付呪と併用できる"), ("hammer", "#E9C46A", "外せる", "経験値 2〜9 Lv（紋書は戻らない）")])}'''


# 遊び方の章で見せる、場面ごとのおすすめ
_HM_PICKS = [("暮らし", "#8BD18F", ["yorite", "suiyose", "miteate", "sunanuki", "itabiki"]),
             ("戦い", "#E0453A", ["kaishaku", "kamaitachi", "fuiuchi", "ikkitousen", "yaame"]),
             ("移動", "#8FC3E8", ["nidantobi", "kamikaze", "kaginawa", "hanegasa", "koorizuri"]),
             ("守り", "#F2B544", ["hokora", "kizuna", "makimodoshi", "tetsuheki", "inugami"])]


def _himon_sec():
    by = {d["id"]: d for d in HM["defs"]}
    R = HM["rarity"]
    picks = ""
    for t, col, ids in _HM_PICKS:
        lis = "".join(f'<li><a href="himon.html#m-{i}"><span class="hm-r disp" style="--c:{R[by[i]["r"]]["hex"]}">{R[by[i]["r"]]["jp"]}</span><span><b>{_E(by[i]["name"])}</b><small>{_E(by[i]["desc"][-1])}</small></span></a></li>' for i in ids)
        picks += f'<div class="hm-pick" style="--c:{col}"><h3 class="h3 disp">{t}</h3><ul>{lis}</ul></div>'
    n = len(HM["defs"])
    return f'''<section class="stratum s-deep" id="himon">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">経験値で引いて、道具に刻む。</h2>
    <p class="lead"><span class="kbd">/himon</span> で開きます。経験値と「引ける回数」を払って紋書を引き、道具や防具に刻むと、ふつうの付呪にはない力が宿ります。全部で{n}種。ふつうの付呪とも、技とも重なりません。</p>
    {_hm_tiers()}
    {_hm_fuda()}
    <p class="mu" style="font-size:14px;margin-top:20px">どの紋が出るかは、段の中でくじ引きです。最大 Lv2 の紋は 85% で Lv1、最大 Lv3 の紋は 75%・20%・5%。見つけた紋は <span class="kbd">/himon book</span> の紋の図鑑に残ります。紋書は渡したり交換したりできます。</p>
  </div>
</section>

<section class="stratum s-soil" id="kari">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">最初に「旅立ちの紋」を1つ選ぶ</h2>
    {_hm_kari()}
  </div>
</section>

<section class="stratum s-dusk" id="engrave">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">刻む・重ねる・外す。</h2>
    {_hm_rules()}
  </div>
</section>

<section class="stratum s-soil" id="pen">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">だぶりは紋のかけらに。ほしい紋は写す。</h2>
    <p class="lead">引くたびに、まだ紋の図鑑にない紋が出やすくなっています（見つけた紋の3倍）。同じ段で8冊つづけて新しい紋が出なければ、次の1冊はかならず新しい紋です。</p>
    {cards([("x", "#C9A0FF", "ほどく", "だぶった紋書を紋のかけらに。並1・良2・珍4・稀10・秘25（Lv が1上がるごとに2倍）"), ("book", "#C9A0FF", "写す", "紋の図鑑で見つけた紋を、紋のかけらと経験値で Lv1 の紋書に。並4・良8・珍16・稀40・秘120"), ("hammer", "#C9A0FF", "移す", "刻む画面で、古い道具の紋を同じ種類の新しい道具へまとめて。外すぶんの経験値だけ")])}
    <h3 class="disp" style="margin-top:28px">組み合わせの力</h3>
    <p class="mu">同じ流れの紋を3つそろえると（装備ぜんぶ・どの枠でも）、その場に合ったときだけ小さな上乗せ。9つの響きは、紋のどの画面でも下の段の紫の札で見られます。</p>
    {cards([("moon", "#C9A0FF", "夜歩き", "夜のあいだ暗視"), ("pick", "#C9A0FF", "坑夫", "つるはしで採掘速度Ⅰ"), ("seed", "#C9A0FF", "野良仕事", "クワで速さⅠ"), ("fish", "#C9A0FF", "釣り人", "釣り竿で幸運"), ("shield", "#C9A0FF", "守り手", "盾で耐性Ⅰ"), ("lantern", "#C9A0FF", "灯りの中で過ごす日", "灯りの中で再生Ⅰ")])}
    <p class="note"><b>守りの重ねがけは、7割まで。</b>敵から受けるダメージを減らす紋・鍛えた防具・ボスの品・技は重なりますが、合わせて7割までです。1つの防具に刻む分には、いつもどおり効きます。防具そのものの守りは、このあとに別で効きます。</p>
    <p class="mu" style="font-size:14px">ほかに 風読み・水辺・身のこなし。旅立ちの紋の写しは数えません。夜祭の会場では止まります。紋の図鑑は「目的から探す」（移動・掘る・作る・戦う・守る・水辺・釣り）でもしぼりこめます。</p>
  </div>
</section>

<section class="stratum s-stone" id="picks">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">まず、どれを狙うか。</h2>
    <p class="lead">場面ごとに、効き目のわかりやすい紋を選びました。安い段の紋も、毎日の手間をはっきり減らします。</p>
    <div class="hm-picks">{picks}</div>
    <a href="himon.html" class="wiki-band" style="margin-top:28px"><span class="wb-k dot">LIST</span><span class="wb-b"><b class="disp">{n}の紋を、ひとつずつ</b><span>段・効き目・刻めるもの。名前や効き目で探せて、段と道具でしぼりこめます。</span></span><span class="wb-go">紋の一覧へ<i></i></span></a>
  </div>
</section>
'''


def himon_page():
    R = HM["rarity"]
    rows = ""
    for d in HM["defs"]:
        r = R[d["r"]]
        gs = " ".join(k for k, _, s in _HM_G if s & set(d["cats"]))
        mx = f'<span class="hm-mx dot">最大 Lv{d["max"]}</span>' if d["max"] > 1 else ""
        pair = ""
        if d["group"]:
            o = [x["name"] for x in HM["defs"] if x["group"] == d["group"] and x["id"] != d["id"]]
            pair = f'<span class="hm-x">「{"・".join(o)}」と同じ道具には刻めない</span>'
        rows += f'''<li class="hm" id="m-{d["id"]}" style="--c:{r["hex"]}" data-r="{d["r"]}" data-g="{gs}" data-q="{_E(d["name"] + " " + " ".join(d["desc"]) + " " + d["on"] + " " + r["jp"] + " " + d["id"])}">
        <span class="hm-r disp">{r["jp"]}</span>
        <div class="hm-b"><b class="hm-n">{_E(d["name"])}</b>{mx}<p>{_hm_desc(d["desc"])}</p><span class="hm-on">{_E(d["on"])}</span>{pair}</div>
      </li>'''
    rchips = "".join(f'<button type="button" class="chip-f" data-f="r" data-v="{i}" style="--c:{r["hex"]}">{r["jp"]}</button>' for i, r in enumerate(R))
    gchips = "".join(f'<button type="button" class="chip-f" data-f="g" data-v="{k}" style="--c:#E9EEF6">{t}</button>' for k, t, _ in _HM_G)
    side = "".join(f'<a href="#{a}" style="--c:{c}"><span class="ws-k">{k}</span>{t}</a>' for a, k, t, c in [
        ("draw", "引", "紋書を引く", "#F2B544"), ("engrave", "刻", "道具に刻む", "#8FC3E8"), ("all", "紋", f"{len(HM['defs'])}の紋", "#B79CF2"), ("cmd", "令", "コマンド", "#C9D0DC")])
    side += _wiki_others("himon")
    hero = f'''<div class="hero ch-hero wk-hero" style="--c:#F2B544">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div>
  <div class="wrap phead" id="content">
    {_wiki_switch("himon")}
    {_wiki_crumb("himon", f'<span aria-hidden="true">›</span><span>{len(HM["defs"])}の紋</span>')}
    <div class="ch-head">{pix(HM_ICON, "ch-ic big")}<div><h1 class="disp h1-sub">紋</h1></div></div>
    <p class="lead">経験値で紋書を引き、道具に刻む、{len(HM["defs"])}の特別な付呪。ふつうの付呪とも技とも重ならない、灯原だけの力です。</p>
  </div>
</div>'''
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    <nav class="wside" aria-label="紋の目次"><p class="dot wside-h">紋 Wiki</p>{side}</nav>
    <div class="wk-main">
      <div class="wk-stats big">
        <div><b class="dot">{len(HM["defs"])}</b><span>紋</span></div><div><b class="dot">{len(R)}</b><span>段</span></div><div><b class="dot">{HM["slots"]}</b><span>1つの道具に刻める数</span></div><div><b class="dot">{HM["fudaMin"]}<small>分</small></b><span>引ける回数1回に要る、遊んだ時間</span></div>
      </div>

      <h2 class="disp h2 wk-h" id="kari">旅立ちの紋</h2>
      {_hm_kari()}

      <h2 class="disp h2 wk-h" id="draw">紋書を引く</h2>
      <p class="mu wk-p"><span class="kbd">/himon</span> で画面を開き、紋書を選んで経験値と引ける回数を払うと、1冊出ます。どの紋が出るかは、段の中でくじ引きです。</p>
      {_hm_tiers()}
      {_hm_fuda()}
      <p class="mu wk-small">紋の Lv：最大 Lv2 の紋は 85% で Lv1・15% で Lv2。最大 Lv3 の紋は 75%・20%・5%。見つけた紋は <span class="kbd">/himon book</span>（紋の図鑑）に残ります。</p>

      <h2 class="disp h2 wk-h" id="engrave">道具に刻む</h2>
      {_hm_rules()}

      <h2 class="disp h2 wk-h" id="all">{len(HM["defs"])}の紋</h2>
      <div class="finder">
        <label class="find"><span class="sr">紋を探す</span><input type="search" id="hq" placeholder="名前・効き目で探す（例：夜、矢、滑空）" autocomplete="off"><kbd class="dot">/</kbd></label>
        <div class="filters"><div class="fg"><span class="fl-l">段</span>{rchips}</div><div class="fg"><span class="fl-l">道具</span>{gchips}</div></div>
        <p class="find-n mu" aria-live="polite"><b class="dot" id="hn">{len(HM["defs"])}</b> の紋 <button type="button" class="clear" id="hclear" hidden>しぼりこみを消す</button></p>
        <ul class="hms" id="hl">{rows}</ul>
        <p class="wk-empty" id="hempty" hidden>見つかりませんでした。ことばを短くしてみてください。</p>
      </div>
      <p class="mu wk-small">「灯りの外」は灯籠の灯りが届かない場所。「帰る場所」は名前つき灯籠で決めた場所です。宝玉は、胸当てに刻むと、身につけたほかの紋をすべて1段強くします。</p>

      <h2 class="disp h2 wk-h" id="cmd">コマンド</h2>
      <div class="tbl-wrap"><table><thead><tr><th>コマンド</th><th>すること</th></tr></thead><tbody>
        <tr><th class="n">/himon</th><td>紋書を引く画面を開く（<span class="kbd">/mon</span> でも同じ）</td></tr>
        <tr><th class="n">/himon engrave</th><td>道具に刻む画面を開く</td></tr>
        <tr><th class="n">/himon book</th><td>紋の図鑑（見つけた紋と回数）</td></tr>
        <tr><th class="n">/himon kari</th><td>旅立ちの紋（はじめに1つ選ぶ・よい道具へ移す）</td></tr>
      </tbody></table></div>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


HM_PAGES = [("himon.html", "紋 Wiki｜灯原", f"紋{len(HM['defs'])}種のすべて。経験値で紋書を引く5つの段（並・良・珍・稀・秘）、道具への刻み方、重ね方、効き目と刻めるもの。", himon_page())]


# ───────────────────────── 里（里・職・仲間） ─────────────────────────
HS = _wj.loads((pathlib.Path(__file__).parent / "data" / "hisato.json").read_text(encoding="utf-8"))
HSN = HS["num"]
_HS_JC = {"daiku": "#EE9A4A", "himori": "#F2CB4E", "eji": "#E8574A", "shonin": "#72D69C", "tabibito": "#6AA8FF"}
_HS_JK = {"daiku": "大", "himori": "灯", "eji": "衛", "shonin": "商", "tabibito": "旅"}
_HS_JG = {"daiku": "土地にブロックを置く。数えるのは新しい場所だけで、土や丸石を積むだけ、壊して置き直すだけは数えない。",
          "himori": "喰われた里の灯籠を灯し直す。新しい灯籠をつないで土地を広げる。夜に里の灯籠を見回る。",
          "eji": "夜、土地の中で、自然に湧いた敵を倒す。灯喰いを退ける。スポナーや敵トラップの敵は数えない。",
          "shonin": "屋台で取引が成り立つ。同じ相手ほど少なく、ほかの里の人との取引は多めに数える。",
          "tabibito": "里の外で集めた建材を蔵へ。まだ誰も歩いていない土地を自分の足で歩く（滑空・船・乗り物は数えない）。遺跡を見聞録に記す。"}
_HS_GC = ["#C9B48A", "#8FCB6A", "#6AB8E8", "#E9824A"]
# 格のドット絵（16×16）：集落・村・町・都
_HS_GI = [
    ["................", "................", "................", "................", "................", "................", ".......##.......", "......#oo#......", ".....#oooo#.....", "....#oooooo#....", "...##########...", "....#o####o#....", "....#o#oo#o#....", "....#o#oo#o#....", "...##########...", "................"],
    ["................", "................", "................", "...##...........", "..#oo#..........", ".#oooo#....##...", "########..#oo#..", ".#o##o#..#oooo#.", ".#o##o#.########", ".#o##o#..#o##o#.", ".######..#o##o#.", "#########o##o##.", "................", "................", "................", "................"],
    ["................", ".......##.......", "......#oo#......", ".....######.....", "......#oo#......", ".##...#oo#...##.", "#oo#..#oo#..#oo#", "####.######.####", "#o##.#o##o#.#o##", "#o##.#o##o#.#o##", "#o##.#o##o#.#o##", "################", "................", "................", "................", "................"],
    [".......##.......", "......#oo#......", "....########....", ".....#oooo#.....", "...##########...", "....#oo##oo#....", "..############..", "...#oo#oo#oo#...", ".##############.", "..#oo#oooo#oo#..", "..#oo#o##o#oo#..", "..#oo#o##o#oo#..", "################", "................", "................", "................"],
]


def _hs_merge(vals):
    """段ごとの文を1行に。数字だけがちがうなら「+1／+2／+3」とまとめる。"""
    return _hm_desc(vals)


def _hs_mat(d):
    return "".join(f'<span class="hs-mat"><b class="dot">{v:,}</b>{_E(k)}</span>' for k, v in d.items())


def _hs_land_demo():
    return '''<div class="demo hs-demo" id="land-demo" data-sato>
      <div class="pn demo-main hs-demo-main">
        <div class="btns" style="margin-bottom:14px"><button type="button" class="pbtn sm" data-eat>灯喰いの夜</button><button type="button" class="gbtn sm" data-far>遠灯し（灯守の棟梁）</button><button type="button" class="gbtn sm" data-reset>最初の形に戻す</button></div>
        <div class="grid-scroll"><div class="grid hs-grid"></div></div>
        <div class="legend">
          <span><i style="background:#8A6A3A"></i>里の土地</span>
          <span><i style="background:#3D5E2C"></i>灯りの中（里の土地ではない）</span>
          <span><i style="background:#16241A;border:1px solid #6F7D6A"></i>灯りの外</span>
          <span><i style="background:#F2B544"></i>民の灯籠</span>
          <span><i style="background:#5AAAFF"></i>喰われた灯籠</span>
          <span><i style="background:#E9824A;box-shadow:0 0 0 2px #FFE3A3"></i>里灯</span>
          <span><i style="background:transparent;outline:2px dashed #FFE3A3;outline-offset:-2px"></i>屋敷</span>
        </div>
      </div>
      <div class="demo-side">
        <div class="stat"><span>土地に数える灯籠</span><b><i data-s="lan" style="font-style:normal">0</i><small> / 40</small></b></div>
        <div class="stat"><span>里の土地</span><b><i data-s="land" style="font-style:normal">0</i><small> マス</small></b></div>
        <div class="stat"><span>欠けた土地</span><b data-s="lost">0</b></div>
        <p class="demo-msg" data-msg role="status">マスを押すと灯籠を置けます。灯籠を押すと喰わせられます。里灯から光の道でつながっている灯籠の守りだけが、里の土地です。</p>
      </div>
    </div>'''


def _hs_found_steps():
    f = HS["foundation"]
    steps = [
        ("組をつくる", f'仲間の画面の「組」から、いま来ている人を誘います（{HSN["partyMax"]}人まで）。ひとりで始めるなら、ここは飛ばして庵へ。'),
        ("拠点（庵）を持つ", f'組の頭が、自分の灯籠のそばで「<b>拠点を持つ</b>」。遊んだ時間 <b class="dot">{HSN["ioriMinutes"]}</b> 分から・礎なし。里に入っていない仲間に「庵の民になりますか」が届きます。民は <b class="dot">{HSN["ioriPeople"]}</b> 人まで。'),
        ("民を3人に", f'庵の主は遊んだ時間 <b class="dot">{HSN["founderHours"]}</b> 時間・実績の位 <b class="dot">{HSN["founderRank"]}</b>、ほかの民は <b class="dot">{HSN["cofounderHours"]}</b> 時間。そろったら、主が「里を治める」から<b>里開きへ進む</b>。'),
        ("里開き（仮の里の7日）", f'{HSN["provisionalDays"]}日のうちに、礎の祭壇へ礎を納め（発起人それぞれが割合以上。3人なら2割、人が多いほど少なく）、日課を3つずつ、蔵へ木材256・食料128。<span class="hs-mats">{_hs_mat(f)}</span>'),
    ]
    lis = "".join(f'<li><span class="hs-st-n dot">{i + 1}</span><b class="disp">{t}</b><p>{d}</p></li>' for i, (t, d) in enumerate(steps))
    return f'''<ol class="hs-steps">{lis}<li class="end"><span class="hs-st-n dot">✦</span><b class="disp">集落になる</b><p>里の名がサーバー全体に知らされ、ここから村・町・都へ育ちます。</p></li></ol>'''


def _hs_grades():
    G = HS["grades"]
    mx = G[-1]["lanterns"]
    cols = ""
    for i, g in enumerate(G):
        up = "・".join(f"{k} {v}" for k, v in g["upkeep"].items())
        cols += f'''<div class="hs-g" style="--c:{_HS_GC[i]};--i:{len(G) - 1 - i}">
        <div class="hs-g-top">{pix(_HS_GI[i], "ch-ic hs-g-ic")}<span class="hs-g-no dot">格 {i + 1}</span><h3 class="disp">{g["jp"]}</h3><p class="hs-g-pw"><b class="dot">{g["power"]:,}</b><small>里の力</small></p></div>
        <dl>
          <div><dt>民</dt><dd class="dot">{g["people"]}<small>人</small></dd></div>
          <div><dt>土地の灯籠</dt><dd class="dot">{g["lanterns"]}<small>基</small></dd></div>
          <div><dt>補佐</dt><dd class="dot">{g["aides"]}<small>人</small></dd></div>
          <div><dt>施設</dt><dd class="dot">{g["facilities"]}</dd></div>
          <div><dt>名所</dt><dd class="dot">{g["landmarks"]}</dd></div>
          <div><dt>里の力の上限</dt><dd class="dot">{g["weekCap"]:,}<small>／週</small></dd></div>
        </dl>
        <p class="hs-g-open"><span>開くもの</span>{_E(g["opens"])}</p>
        <p class="hs-g-up"><span>毎週の維持費</span>{_E(up)}</p>
        <div class="hs-g-bar" aria-hidden="true"><i style="width:{g["lanterns"] / mx * 100:.0f}%"></i></div>
      </div>'''
    return f'<div class="hs-grades">{cols}</div>'


def _sato_sec():
    return f'''<section class="stratum s-deep" id="sato">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">灯りが、そのまま里の土地になる。</h2>
    <p class="lead"><span class="kbd">/sato</span> で開く、仲間との小さな国。<b>里灯から光の道でつながる灯りの範囲が、そのまま土地</b>です。</p>
    {_hs_land_demo()}
    {cards([("shield", "#6FD39A", "里灯は喰われない", "壊せるのは里長だけ・移築は3日"), ("fire", "#5AAAFF", "喰われると土地が欠ける", "灯し直せば戻る・屋敷の守りは残る"), ("lock", "#E9824A", "外の人は通れるが建てられない", "建てる・壊す・箱は民だけ")])}
  </div>
</section>

<section class="stratum s-dusk" id="found">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">仲間3人で里を開く</h2>
    <p class="lead">組をつくって、組の画面の「<b>拠点を持つ</b>」を押すと、みんなの<b>庵（いおり）</b>が開きます。帰る場所・里のチャット・蔵・依頼と職・夜襲が、そのまま組の遊びになります。ひとりでも庵は開けます。</p>
    {cards([("people", "#6FD39A", "組", "仲間を誘う・方角と体力のバー・組のチャット・組の蔵"), ("lantern", "#E9C46A", "庵", "拠点を持つ・礎なし・民6人・土地20基"), ("house", "#E9824A", "里開き → 集落", "民3人で進む・7日で礎を納める")])}
    <p class="note"><b>次に何をすればいい？</b>里の入口の見出しか「里の道のり」を押すと、いまの段と足りないもの、次の一歩がわかります。</p>
    <p>組から庵へ、里開きを経て集落、村、町、都へと育ちます。新しく入った人には「職を選ぶ → 日課 → 蔵に納める → 分担か頼み → 週課」の順で案内が出ます。</p>
    {_hs_found_steps()}
    <p class="note"><b>いまの里は</b> <a href="satos.html">里の一覧</a> で見られます（サーバーから自動で届きます）。</p>
    <p class="note warn"><b>7日のうちに果たせなかったときは、解散します（庵から進んだ里は、庵に戻ります）。</b>納めた礎は、納めた人それぞれに半分ずつ手紙で戻ります。正式な里を解散したときは、礎は戻りません。開いて消してをくり返しても、得をしないようにしてあります。</p>
  </div>
</section>

<section class="stratum s-stone" id="grade">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">集落から、都へ。</h2>
    <p class="lead">依頼を果たすと「里の力」が貯まり、格が上がります。里の力は使っても減りません。格を上げるには、里の力に加えて、大事業「格上げの里の建設」を果たします。点数だけでは上がりません。</p>
    {_hs_grades()}
    <p class="mu hs-small">よく遊ぶ10人ほどの里で、村まで約2週、町まで約6週、都まで約3か月が目安です。里の力には、格ごとに1週間の上限があります。</p>
  </div>
</section>

<section class="stratum s-soil" id="hihakobi">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">野の火を、歩いて里へ。灯運び。</h2>
    <p class="lead">里の外に灯った「名のある火」を、1人が担ぎ、みんなで守りながら里灯まで運びます。1人でも、庵でも、里に入っていない人の手伝いでも。</p>
    {steps([("flag", "#F2B544", "火をえらぶ", "近い・中くらい・遠いの3つから"), ("fire", "#E9824A", "担いで歩く", "走ると弱まり、灯籠の灯りでもどる"), ("house", "#C9B48A", "店でひと休み", "開いている店が、火の宿になる"), ("star", "#6FD39A", "里に恵みが残る", "24の火を集めて、灯の社に灯す")])}
    <a href="wiki-hihakobi.html" class="wiki-band" style="margin-top:16px"><span class="wb-k dot">2.0</span><span class="wb-b"><b class="disp">灯運び</b><span>24の火・火勢・お礼・灯の社の恵み。</span></span><span class="wb-go">見る<i></i></span></a>
  </div>
</section>

<section class="stratum s-dusk" id="yoru">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">朱月の夜襲と、里どうしのつながり。</h2>
    <p class="lead">朱月の夜、民が土地にいる里には、灯喰いと夜の敵の群れが土地の縁から来ます（3波・庵は1波）。建物は壊れませんが、灯籠は喰われます。最後の波まで来て、群れの6割以上を倒すと「守りきった」。里の力と、土地で戦った人に灯銭。</p>
    {cards([("warn", "#E0453A", "夜襲", "朱月の夜・ひと晩1回・民がいるときだけ"), ("people", "#6FD39A", "助太刀", "/sato sukedachi 里の名前・街道の里とフレンドはすぐ渡れる"), ("star", "#F29BB8", "里祭", "町より上・月に1回・夜祭を呼んで花火"), ("trophy", "#F2B544", "里の番付", "週ごと・月いちばんの里の民に称号「灯の里」"), ("path", "#5AAAFF", "里の荷", "ほかの里の旅の依頼に納めると、自分の里にも力"), ("lantern", "#E9C46A", "光の柱", "格が上がるほど高く。夜に遠くから里が分かる")], cols=3)}
    <p class="note"><b>いまの番付と里の年代記は</b> <a href="satos.html">里の一覧</a> で見られます。</p>
  </div>
</section>

<section class="stratum s-rock" id="yashiki">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">屋敷は持ち主のもの。共有地は、掟で決める。</h2>
    <div class="hs-roles">
      <div class="hs-role" style="--c:#F2B544"><span class="hs-role-k disp">長</span><h3 class="disp">里長 <small class="dot">1人</small></h3><p>建物の鑑定、蔵、施設の里の建設、民の出入り、補佐の任命、里の設定。</p></div>
      <div class="hs-role" style="--c:#C9D0DC"><span class="hs-role-k disp">補</span><h3 class="disp">補佐 <small class="dot">0〜3人</small></h3><p>鑑定（自分の依頼はのぞく）、民を迎える、蔵。人数は格で決まります。</p></div>
      <div class="hs-role" style="--c:#8FCB6A"><span class="hs-role-k disp">民</span><h3 class="disp">民 <small class="dot">格の上限まで</small></h3><p>職につく、依頼を受ける、土地で建てる。里は1人1つまで。</p></div>
    </div>
    <div class="three">
      <div><h3 class="h3 disp">屋敷（家の区画）</h3><p class="mu">里長が民ごとに区画を割り当てます。屋敷の中で建てる・壊す・箱を開けるのは、持ち主と、持ち主が許した人だけ。<b>里長も入れません。</b></p></div>
      <div><h3 class="h3 disp">掟（共有地のきまり）</h3><p class="mu">屋敷の外の土地で、誰が何をできるかを、立場と職ごとにオン・オフします。はじめは、大工と里長・補佐だけが共有地で建てられ、民は共有の箱を開けられます。</p></div>
      <div><h3 class="h3 disp">入る・抜ける</h3><p class="mu">招待か、申し込みの承認で入ります。入って{HSN["newcomerDays"]}日は「新入り」で報酬が半分。抜けるのはいつでもでき、抜けたあと{HSN["leaveLock"]}日はほかの里に入れません。申し込む前に{HSN["guestDays"]}日だけ「客人」として入ってみることもできます。</p></div>
    </div>
    {cards([("chest", "#E9824A", "蔵", "5つの棚・出し入れは記録に残る"), ("coin", "#F2B544", "維持費", "毎週月曜に維持費。払えないと止まる"), ("moon", "#9C8CFF", "30日だれも来ない", "眠る里（90日で里灯が消える）"), ("people", "#6FD39A", "21日里長が来ない", "補佐へ自動で引き継ぎ")], cols=4)}
    {more("くわしく：蔵・維持費・眠る里・引き継ぎ", "<p><b>蔵</b>：建材・食料・鉱物・珍品・雑貨の5つの棚に分かれ、棚ごとに出せる人を決めます。補佐が1日に持ち出せる量には上限があります。</p><p><b>維持費</b>：格ごとに決まった維持費を蔵から自動で払います。2週続けて払えないと里全体のバフが止まり、4週続くと格が1つ下がります。</p><p><b>眠る里</b>：依頼とバフが止まります。90日で里灯が消え、蔵の中身は里長に手紙で届きます。</p><p><b>引き継ぎ</b>：いちばんよく来ている補佐に、いなければ職の位がいちばん高い民に。</p>")}
  </div>
</section>
'''


def _hs_job_card(j):
    c = _HS_JC[j["key"]]
    rows = ""
    for i in range(len(j["buffs"][0])):
        vals = [b[i] for b in j["buffs"]]
        rows += f"<li>{_hs_merge(vals)}</li>"
    return f'''<article class="hs-job" style="--c:{c}" id="j-{j["key"]}">
        <header><span class="hs-job-k disp">{_HS_JK[j["key"]]}</span><div><h3 class="disp">{j["jp"]}</h3><p>{_E(j["role"])}</p></div></header>
        <p class="hs-job-g"><span>育つこと</span>{_E(_HS_JG[j["key"]])}</p>
        <ul class="hs-job-b">{rows}</ul>
        <p class="hs-job-s"><span class="dot">棟梁の務め</span><b>{_E(j["service"])}</b>{_E(j["serviceText"])}</p>
      </article>'''


def _hs_ranks():
    R = HS["ranks"]
    mx = math.sqrt(R[-1]["xp"])
    hrs = ["―", "約5時間", "約20時間", "約50時間", "約100時間"]
    nodes = ""
    for i, r in enumerate(R):
        x = math.sqrt(r["xp"]) / mx * 100
        nodes += f'''<li style="--x:{x:.1f}%"><i></i><b class="disp">{r["jp"]}</b><span class="dot">{r["xp"]:,}</span><small>{hrs[i]}</small><em>{_E(r["opens"])}</em></li>'''
    return f'<ol class="hs-ranks">{nodes}</ol>'


def _hs_hud():
    return '''<div class="hs-hud" role="img" aria-label="建築の依頼のとき、画面の上に出るバーの例">
      <p class="hs-hud-t">民の家 <span>|</span> <b>✔ブロック 300/300</b> ・ <b>✔種類 10/5</b> ・ <b>✔高さ 7/6</b> ・ 時間 48分/1時間</p>
      <div class="hs-hud-bar"><i style="width:88%"></i></div>
    </div>'''


def _shoku_sec():
    jobs = "".join(_hs_job_card(j) for j in HS["jobs"])
    trials = "".join(f'<li style="--c:{_HS_JC[j["key"]]}"><b>{j["jp"]}</b>{_E(j["trial"])}</li>' for j in HS["jobs"])
    return f'''<section class="stratum s-deep" id="jobs">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">5つの職で、里が回る。</h2>
    <p class="lead">建てる・守る・広げる・つなぐ・運ぶ。技は自分の腕、職は<b>里での役目</b>を育てます。</p>
    <div class="hs-jobs">{jobs}</div>
    <h3 class="disp vh3">夜襲・里祭での出番</h3>
    {cards([("shield", "#E0453A", "衛士", "夜襲の要。土地にいると敵が弱まり、倒した分の経験が2倍"), ("lantern", "#F2B544", "灯守", "夜襲を守りきると、喰われた灯籠をその場で灯し直す"), ("house", "#E9824A", "大工", "熟練で光の柱が太く、名人で高く"), ("star", "#6FD39A", "商人", "里祭のあいだ「祭の市」（手数料なし）"), ("path", "#5AAAFF", "運び手", "ほかの里の荷で経験・どの夜襲にも助太刀で渡れる")], cols=3)}
    <p class="mu hs-small">はじめの支度で選んだ「好きなこと」に合う職には、選ぶ画面で ★おすすめ がつきます。</p>
    <p class="mu hs-small">数字は段ごとの値です（見習い・一人前 ／ 熟練 ／ 名人・棟梁）。職は里に入ったときに選び、新入りの{HSN["newcomerDays"]}日のあいだに限り、1回だけ無料で選び直せます。</p>
  </div>
</section>

<section class="stratum s-dusk" id="rank">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">見習いから、棟梁へ。</h2>
    <p class="lead">経験は依頼から7割・行動から3割。毎日2時間ほどで、棟梁まで約2か月。</p>
    {_hs_ranks()}
    <div class="hs-two">
      <div><h3 class="h3 disp">棟梁の試し</h3><p class="mu">経験に加えて、職ごとの試しを1つ。</p><ul class="hs-trials">{trials}</ul></div>
      <div><h3 class="h3 disp">弟子</h3><p class="mu">名人と棟梁は2人まで。弟子の報酬 +20%、師匠にも1割。</p>
        <h3 class="h3 disp" style="margin-top:28px">五職そろい</h3><p class="mu">5つの職がそろうと、民全員の気力がたまりやすい。少ない職は「人手不足」で +25%。</p></div>
    </div>
  </div>
</section>

<section class="stratum s-stone" id="quest">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">依頼は、里に足りないものから届く。</h2>
    <p class="lead">里の様子を見て、自動で出る仕事。数はプラグインが数え、里長は見た目だけを見ます。</p>
    <div class="hs-kinds">
      <div style="--c:#F2B544"><span class="dot">毎日0時</span><h3 class="disp">日課</h3><p>民ごとに職の依頼が{3}つ。30分ほど。</p><b class="dot">経験 {HSN["dailyXp"]}・里の力 10</b></div>
      <div style="--c:#8FCB6A"><span class="dot">毎週月曜</span><h3 class="disp">週課</h3><p>民ごとに2つ。一人前から。2〜4時間。</p><b class="dot">経験 {HSN["weeklyXp"]}・里の力 80・かけら 2</b></div>
      <div style="--c:#6AB8E8"><span class="dot">里長・補佐が出す</span><h3 class="disp">里の頼み</h3><p>形を選んで数を決めるだけ。報酬は蔵から先に預けます。</p><b class="dot">蔵の品＋職の経験</b></div>
      <div style="--c:#E9824A"><span class="dot">格上げ・施設のたびに</span><h3 class="disp">大事業</h3><p>ひとつの目標を職ごとの分担に分けて、みんなで果たします。</p><b class="dot">里の力・格・施設</b></div>
    </div>
    <h3 class="h3 disp hs-sub">建築の依頼</h3>
    <p class="mu hs-p">「ここを角にする」で区画を決めると、光の線で枠が見え、画面の上のバーに条件の進み具合が出続けます。</p>
    {_hs_hud()}
    <div class="hs-judge">
      <div class="hs-checks"><p class="dot">プラグインが数えること</p><ul>
        <li>置いたブロックの数（土・砂・丸石など埋め立て用は数えない。その里で30日以内に置いたことのない場所だけ）</li>
        <li>使ったブロックの種類（5種以上）</li>
        <li>建てた時間（動いて遊んだ時間で数える）</li>
        <li>形：高さ、屋根、扉、ベッド、灯り、床の広さ</li>
      </ul></div>
      <div class="hs-verdicts"><p class="dot">里長が見ること（見た目だけ）</p>
        <div class="hs-v" style="--c:#F2B544"><b class="disp">見事</b><span>報酬 1.5倍</span></div>
        <div class="hs-v" style="--c:#8FCB6A"><b class="disp">良し</b><span>報酬 1倍</span></div>
        <div class="hs-v" style="--c:#E8574A"><b class="disp">やり直し</b><span>理由をひとこと</span></div>
        <p class="mu">{HSN["autoHours"]}時間たっても鑑定されないときは、条件を満たしていれば自動で「良し」。認めた建物は{HSN["watchDays"]}日見守り、3割以上壊されると報酬が取り消されます。</p>
      </div>
    </div>
  </div>
</section>

<section class="stratum s-rock" id="change">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">職は、試しを越えて変える。</h2>
    <p class="lead">職は簡単には変えられません。職をなくすこともできません。里を移っても、職と位はそのまま持っていきます。</p>
    <ol class="hm-steps hs-five">
      <li><b>申し出る</b><span>職の画面の「転職の試し」で、なりたい職を選ぶ。里長に知らせが届く。</span></li>
      <li><b>引き継ぐ</b><span>いまの職の依頼を終えるか手放す。弟子がいれば解く。</span></li>
      <li><b>奉公する</b><span>{HSN["hokoDays"]}日のうちに、新しい職の「奉公の依頼」を{HSN["hokoNeed"]}つ果たす（週に3つ届く）。</span></li>
      <li><b>師の許し</b><span>新しい職の熟練以上か里長が許す。{72}時間返事がなければ自動で許される。</span></li>
      <li><b>転職する</b><span>新しい職の見習いから。前の職の経験と位は残り、{HSN["lockDays"]}日は変えられない。</span></li>
    </ol>
    <p class="mu hs-small">前の職に戻るときは、奉公が7日と3つで済みます。人手不足の職へ移るときは、奉公の依頼が4つで済みます。</p>
    <a href="hisato.html" class="wiki-band hs-band"><span class="wb-k dot">LIST</span><span class="wb-b"><b class="disp">里 Wiki</b><span>職ごとの日課と週課、バフの段、位、格、施設の素材、礎、ずるの防ぎ方。ゲームと同じ数字で。</span></span><span class="wb-go">里の一覧へ<i></i></span></a>
  </div>
</section>
'''


_HS_MUSUBI = [
    ("フレンド", "#F29BB8", f"{HSN['friendsMax']}人まで", "来ている・いないが一覧で見え、同じ里の民は別の段に並びます。/friend"),
    ("灯し星", "#FFE178", "1日1回", "会った人に贈る小さな星。同じ人には1日1回、8ブロック以内で。何とも交換できない、会えたしるし。しゃがんで素手で人を右クリック（統合版は /friend の「近くの人」）。"),
    ("ことほぎ", "#F29BB8", "10こごと", "同じ人に灯し星を10こ贈るごとに、100をこえる「いいことが起きそうな言葉」から1つ選んで贈れます。もらった言葉はいつでも読み返せます。"),
    ("組", "#F2B544", f"{HSN['partyMax']}人まで", "パーティ。仲間の方角と体力が見え、組だけのチャットと組の箱が使えます。里の中でも外でも組めます。"),
    ("仲間の方角", "#6AB8E8", "お互いに見せる", "フレンドの画面で「方角を見せる」をお互いに押すと、画面の上に相手の方角と距離が出ます（近い順に3人）。はじめは見せない設定で、いつでもやめられます。"),
    ("合流・呼ぶ", "#8FCB6A", "3秒", "相手が承認すると、相手の近くの灯りへ移ります。民は里灯へ帰る「帰里」も使えます（待ち時間あり）。"),
    ("手紙と小包", "#6AB8E8", f"{HSN['mailDays']}日で戻る", "いない人にも届く置き手紙。品を添えた小包は、受け取られないと送り主に戻ります。里の知らせ・便りもここへ。"),
    ("合図", "#E9824A", "8つまで", "空中に言葉の札を立てます。見せる相手は自分・組・里・みんな。里長は「里の建設の予定地」を立てられます。"),
    ("配信中", "#B46CFF", "3つの強さ", "配信や録画のときに。座標・名前・チャットを伏せる範囲を、ゆるく／しっかり／完全から選びます。"),
    ("離れる", "#C9D0DC", "お互いに", "合わない相手と、お互いに見えず、言葉も届かなくなります。同じ里の民にも使え、その人の依頼の鑑定は回ってきません。"),
    ("おかえり", "#FFE3A3", "留守のあいだ", "入ったとき、留守のあいだの手紙・鑑定の結果・喰われた里の灯籠・大事業の進み具合をまとめて見せます。"),
]
_HS_LIFE = [
    ("名所めぐり", "#F2B544", "「見事」になった建物を、里長が名所に登録します。誰でも名所の前へ灯渡りで見学でき、訪れるとはんこが押されます。10か所・30か所で実績。月に一度、みんなの投票で「今月の名所」を選びます。"),
    ("旅の依頼", "#6AB8E8", "里長が掲示板に「鉄インゴット128を求む」のように出す依頼。報酬は蔵から先に預け、里のない人やほかの里の人が受けられます。ひとりで遊ぶ人にも出番ができます。"),
    ("屋台と市の日", "#72D69C", "商人はエメラルドと品を交換する屋台を出せます。持ち主がいなくても売り買いでき、売り上げは手紙で届きます。週に一度の市の日は、ほかの里の人も灯渡りで来られます。"),
    ("里の便り", "#F29BB8", "毎週月曜、里ごとに1冊の本が届きます。果たした依頼の数、職ごとにいちばん働いた人、新しい建物、灯し直してくれた人、格の進み。"),
    ("感謝の灯", "#FFE3A3", f"鑑定・灯し直し・取引など、人の役に立つことが起きると「ありがとうを送る」が出ます。1日{HSN['thanks']}回まで、同じ相手には1日1回。週にいちばん感謝された人は、称号「里の灯」。"),
    ("朝の灯と里の顔", "#E9824A", "その日はじめて土地に入ると、里灯が強く灯り、光の道を渡って里中に光が走ります。里の旗、名前の色、入口のあいさつ、広場に住み着く里人。強さではなく、名前と見た目を配ります。"),
]


def _hs_gui():
    # 6段のチェスト画面の見本（ホーム）
    S = {0: ("職", "#EE9A4A", "大工 一人前"), 2: ("板", "#F2B544", "掲示板 日課 2/3"), 3: ("蔵", "#C9B48A", "蔵"), 4: ("里", "#E9824A", "灯の里（村）"), 5: ("図", "#8FCB6A", "里の地図"), 6: ("結", "#F29BB8", "仲間"), 8: ("✉", "#6AB8E8", "受信箱 3通"),
         20: ("普", "#E9824A", "里の建設"), 21: ("鑑", "#F2B544", "鑑定の箱"), 22: ("民", "#8FCB6A", "民"), 23: ("掟", "#C9D0DC", "掟"), 24: ("名", "#F2B544", "名所めぐり"), 30: ("市", "#72D69C", "市と屋台"), 31: ("旅", "#6AB8E8", "旅の依頼"), 32: ("暦", "#B46CFF", "季節の大事業"),
         45: ("←", "#BFC9DB", "戻る"), 46: ("◀", "#BFC9DB", "前のページ"), 49: ("⌂", "#F2B544", "ホーム"), 52: ("▶", "#BFC9DB", "次のページ"), 53: ("✕", "#E8574A", "閉じる")}
    cells = ""
    for i in range(54):
        if i in S:
            k, c, t = S[i]
            cells += f'<span class="hs-slot on" style="--c:{c}" title="{t}"><i class="disp">{k}</i></span>'
        else:
            cells += '<span class="hs-slot"></span>'
    return f'''<div class="hs-gui">
      <div class="hs-chest" role="img" aria-label="里のホームの画面の見本。上の段が見出し、下の段が固定の操作。"><p class="hs-chest-t">里のホーム ― 灯の里</p><div class="hs-slots">{cells}</div></div>
      <dl class="hs-gui-rules">
        <div><dt class="dot">上の段</dt><dd>見出し。いまの画面、自分の職と位、未読の手紙。</dd></div>
        <div><dt class="dot">下の段</dt><dd>どの画面でも同じ位置に、戻る・前・ホーム・次・閉じる。</dd></div>
        <div><dt class="dot">押し方</dt><dd>左クリックが主な操作、シフト＋クリックが2つ目。右クリックだけの隠れた操作はありません。</dd></div>
        <div><dt class="dot">取り消せないこと</dt><dd>解散・追放・転職などは、1回目で札が赤くなり、もう一度押すと実行します。</dd></div>
        <div><dt class="dot">生きている画面</dt><dd>進み具合・残り時間・人数は、開いたまま1秒ごとに変わります。</dd></div>
        <div><dt class="dot">統合版</dt><dd>同じ中身を、押しやすいフォームで。文字は金床（Java）かフォームで入れます。</dd></div>
      </dl>
    </div>'''


def _musubi_sec():
    _mi = ["link", "people", "pin", "chest", "flag", "camera", "x", "house"]
    _li = ["map", "book", "coin", "bell", "heart", "sun"]
    tiles = "".join(f'<div class="hs-tile" style="--c:{c}">{ic(_mi[i % 8], c, 36)}<span class="dot">{n}</span><h3 class="disp">{t}</h3><p>{d}</p></div>' for i, (t, c, n, d) in enumerate(_HS_MUSUBI))
    life = "".join(f'<div class="hs-life" style="--c:{c}">{ic(_li[i % 6], c, 36)}<h3 class="disp">{t}</h3><p>{d}</p></div>' for i, (t, c, d) in enumerate(_HS_LIFE))
    return f'''<section class="stratum s-deep" id="musubi">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">フレンドと組を作って合流する</h2>
    <p class="lead">仲間は暮らしの道具。<span class="kbd">/nakama</span> か、メニューの「仲間」から。<b>里がなくても使えます</b>（里とは別のしくみです）。</p>
    <div class="hs-tiles">{tiles}</div>
  </div>
</section>

<section class="stratum s-dusk" id="life">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">来るたびに、小さな楽しみを。</h2>
    <p class="lead">強さは配らず、名前と見た目と話題を配ります。</p>
    <div class="hs-lifes">{life}</div>
    <p class="note"><b>季節の大事業</b>シーズンに1回、全員でひとつのものを作る。完成で全員に記念の品。</p>
  </div>
</section>

<section class="stratum s-stone" id="gui">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">コマンドを覚えなくていい。</h2>
    <p class="lead">「里の記録」か里灯を右クリック。すべて画面で終わります。</p>
    {_hs_gui()}
  </div>
</section>
'''


# ── 里の一覧（数字のすべて） ──
def _hs_quest_rows(j):
    out = ""
    for q in j["quests"]:
        out += f'<tr><th class="n">{q["kind"]}</th><td>{_E(q["text"])}</td><td class="dot">{q["xp"]}</td></tr>'
    return out


def hisato_page():
    G, J, R, F = HS["grades"], HS["jobs"], HS["ranks"], HS["facilities"]
    side = "".join(f'<a href="#{a}" style="--c:{c}"><span class="ws-k">{k}</span>{t}</a>' for a, k, t, c in [
        ("open", "開", "里を開く", "#E9824A"), ("grades", "格", "4つの格", "#8FCB6A"), ("jobs", "職", "5つの職", "#EE9A4A"), ("ranks", "位", "位", "#F2B544"),
        ("quests", "依", "依頼", "#6AB8E8"), ("facilities", "施", "施設", "#C9B48A"), ("fair", "守", "ずるの防ぎ方", "#E8574A"), ("musubi", "結", "仲間", "#F29BB8"), ("cmd", "令", "コマンド", "#C9D0DC")])
    side += '<a href="wiki-hihakobi.html" style="--c:#E9824A"><span class="ws-k">火</span>灯運び</a>'
    side += _wiki_others("hisato")
    hero = f'''<div class="hero ch-hero wk-hero" style="--c:#E9824A">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div>
  <div class="wrap phead" id="content">
    {_wiki_switch("hisato")}
    {_wiki_crumb("hisato", '<span aria-hidden="true">›</span><span>すべての数字</span>')}
    <div class="ch-head">{pix(CH_ICONS["sato"], "ch-ic big")}<div><h1 class="disp h1-sub">里</h1></div></div>
    <p class="lead">里・職・依頼・仲間。里のすべての数字を、ゲームと同じ値で。</p>
  </div>
</div>'''
    grow = "".join(f'<tr><th class="n">{g["jp"]}</th><td class="dot">{g["power"]:,}</td><td class="dot">{g["people"]}</td><td class="dot">{g["lanterns"]}</td><td class="dot">{g["aides"]}</td><td class="dot">{g["facilities"]}</td><td class="dot">{g["weekCap"]:,}</td><td class="dot">{g["kura"]:,}</td></tr>' for g in G)
    upk = "".join(f'<tr><th class="n">{g["jp"]}</th><td>{_E("・".join(f"{k} {v}" for k, v in g["upkeep"].items()))}</td><td>{_E(g["opens"])}</td></tr>' for g in G)
    jobs = ""
    for j in J:
        c = _HS_JC[j["key"]]
        buffs = "".join(f"<li>{_hs_merge([b[i] for b in j['buffs']])}</li>" for i in range(len(j["buffs"][0])))
        jobs += f'''<div class="hs-wj" style="--c:{c}" id="w-{j["key"]}">
        <h3 class="disp"><span class="hs-job-k disp">{_HS_JK[j["key"]]}</span>{j["jp"]}<small>{_E(j["role"])}</small></h3>
        <div class="hs-wj-in">
          <div><p class="dot hs-wj-h">バフ（見習い・一人前 ／ 熟練 ／ 名人・棟梁）</p><ul class="hs-job-b">{buffs}</ul>
          <p class="dot hs-wj-h">棟梁の務め</p><p><b>{_E(j["service"])}</b>：{_E(j["serviceText"])}</p>
          <p class="dot hs-wj-h">棟梁の試し</p><p>{_E(j["trial"])}</p></div>
          <div class="tbl-wrap"><table><thead><tr><th>種類</th><th>依頼</th><th>経験</th></tr></thead><tbody>{_hs_quest_rows(j)}</tbody></table></div>
        </div>
      </div>'''
    ranks = "".join(f'<tr><th class="n">{r["jp"]}</th><td class="dot">{r["xp"]:,}</td><td>{_E(r["opens"])}</td></tr>' for r in R)
    fac = ""
    for f in F:
        cost = "・".join(f"{k} {v:,}" for k, v in f["cost"].items()) or "（格上げの里の建設で建てる）"
        fac += f'<tr><th class="n">{f["jp"]}</th><td>{f["grade"]}</td><td>{_E(f["text"])}</td><td>{_E("・".join(f["need"]))}</td><td>{_E(cost)}</td></tr>'
    fair = [("身内どうしで、手抜きの建物を「見事」にする", "量・種類・時間・形はプラグインが数えるので、鑑定で変わるのは倍率（最大1.5倍）だけ。建てたブロックは本人の持ち物から減る。里の力には1週間の上限がある"),
            ("建てて、壊して、また建てる", "数えるのは、その里で30日以内に置いたことのない場所だけ。認めた建物は7日見守り、3割以上壊れたら報酬を取り消す"),
            ("サブのアカウントで人数を水増しする", f"人数・五職そろい・人手不足に数えるのは、最近7日に2時間以上動いて遊んだ民だけ。入って{HSN['newcomerDays']}日は報酬が半分"),
            ("ひとりの資本とサブのアカウントで里を開く", f"発起人それぞれに {HSN['founderHours']}時間・{HSN['cofounderHours']}時間の遊んだ時間が要り、礎の2割以上を自分で納める"),
            ("転職をくり返して、おいしい日課だけを受ける", f"転職には{HSN['hokoDays']}日の奉公が要り、変えたあとは{HSN['lockDays']}日変えられない"),
            ("里を渡り歩いて、日課を何度も受ける", f"日課と週課は人ごとに出るので、里を変えても同じ日に2回は出ない。抜けたら{HSN['leaveLock']}日はほかの里に入れない"),
            ("敵トラップ・品の往復・乗り物で職を育てる", f"衛士は自然に湧いた敵だけ、商人は同じ相手ほど少なく、運び手は自分の足で新しく歩いた場所だけ。行動から入る経験は1日 {HSN['actionCap']} まで"),
            ("蔵の持ち逃げ", "出し入れはすべて記録に残る。補佐が1日に持ち出せる量には上限があり、多く持ち出すと里長に知らせる"),
            ("里長の意地悪な鑑定", f"やり直しには理由が要る。同じ人を3回続けてやり直しにすると、次の鑑定は補佐に回る。{HSN['autoHours']}時間たつと自動で「良し」"),
            ("里を開いて消して、資本を回す", "仮の里の解散では礎が半分戻るだけ。正式な里の解散では礎は戻らない")]
    fair_rows = "".join(f"<tr><th>{_E(a)}</th><td>{_E(b)}</td></tr>" for a, b in fair)
    mus = "".join(f'<tr><th class="n">{t}</th><td>{_E(n)}</td><td>{_E(d)}</td></tr>' for t, c, n, d in _HS_MUSUBI)
    cmd = next(g for g in _CMDS if g[3] == "Hisato")
    cmd_rows = "".join(f'<tr><th class="n">{_E((r[0] + " " + r[1]).strip())}</th><td>{r[2]}</td></tr>' for r in cmd[5])
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    <nav class="wside" aria-label="里の目次"><p class="dot wside-h">里 Wiki</p>{side}</nav>
    <div class="wk-main">
      <div class="wk-stats big">
        <div><b class="dot">4</b><span>格</span></div><div><b class="dot">5</b><span>職</span></div><div><b class="dot">5</b><span>位（見習い〜棟梁）</span></div><div><b class="dot">{len(F)}</b><span>施設</span></div><div><b class="dot">{sum(len(j["quests"]) for j in J)}</b><span>依頼の型</span></div>
      </div>

      <h2 class="disp h2 wk-h" id="open">里を開く</h2>
      {_hs_found_steps()}

      <h2 class="disp h2 wk-h" id="grades">4つの格</h2>
      <div class="tbl-wrap"><table><thead><tr><th>格</th><th>要る里の力</th><th>民の上限</th><th>土地の灯籠</th><th>補佐</th><th>施設</th><th>里の力の上限／週</th><th>蔵の容量</th></tr></thead><tbody>{grow}</tbody></table></div>
      <div class="tbl-wrap" style="margin-top:16px"><table><thead><tr><th>格</th><th>毎週の維持費</th><th>開くもの</th></tr></thead><tbody>{upk}</tbody></table></div>
      <p class="mu wk-small">格を上げるには、要る里の力に加えて大事業「格上げの里の建設」を果たします。村へは集会所、町へは蔵屋敷、都へは大門を建てます。7夜の守りで灯籠が上限まで喰われたら、次の夜から新しい7夜を始められます。</p>

      <h2 class="disp h2 wk-h" id="jobs">5つの職</h2>
      {jobs}

      <h2 class="disp h2 wk-h" id="ranks">位</h2>
      <div class="tbl-wrap"><table><thead><tr><th>位</th><th>要る職の経験</th><th>開くもの</th></tr></thead><tbody>{ranks}</tbody></table></div>
      <p class="mu wk-small">日課1つで経験 {HSN["dailyXp"]}、週課1つで {HSN["weeklyXp"]}。行動から入る経験は1日 {HSN["actionCap"]} まで。人手不足の職は報酬 +25%、民の半分を超える職は −30%、弟子は +20%、学び舎のある里の見習い・一人前は +20%。</p>

      <h2 class="disp h2 wk-h" id="quests">依頼のきまり</h2>
      <div class="tbl-wrap"><table><thead><tr><th>種類</th><th>出かた</th><th>報酬</th></tr></thead><tbody>
        <tr><th class="n">日課</th><td>毎日0時、民ごとに3つ。里に足りないものから選ばれる</td><td>経験 {HSN["dailyXp"]}・里の力 10</td></tr>
        <tr><th class="n">週課</th><td>毎週月曜、民ごとに2つ（一人前から）</td><td>経験 {HSN["weeklyXp"]}・里の力 80・加護のかけら 2</td></tr>
        <tr><th class="n">里の頼み</th><td>里長・補佐が掲示板に出す</td><td>蔵から預けた品＋経験</td></tr>
        <tr><th class="n">旅の依頼</th><td>里長が出し、里の外の人も受けられる</td><td>蔵から預けた品</td></tr>
        <tr><th class="n">大事業</th><td>格上げ・施設の里の建設のたび。職ごとの分担。いない職の分は「手伝い」で埋められる（報酬は半分）</td><td>里の力・格・施設</td></tr>
        <tr><th class="n">建築の依頼</th><td>区画を決めて建て、鑑定に出す。見事 1.5倍・良し 1倍・やり直し</td><td>{HSN["autoHours"]}時間で自動の「良し」、{HSN["watchDays"]}日の見守り</td></tr>
      </tbody></table></div>

      <h2 class="disp h2 wk-h" id="facilities">施設</h2>
      <div class="tbl-wrap"><table><thead><tr><th>施設</th><th>要る格</th><th>効き目</th><th>中に置くもの</th><th>里の建設の素材</th></tr></thead><tbody>{fac}</tbody></table></div>
      <p class="mu wk-small">施設も建物なので、大工が建てて里長が鑑定します。中に置くもの（鐘・書見台など）は自動で数えます。大工がいる里は、里の建設の素材が 10〜20% 減ります。</p>

      <h2 class="disp h2 wk-h" id="fair">ずるの防ぎ方</h2>
      <p class="mu wk-p">身内の八百長は「止める」のではなく「しても得をしない」形にしてあります。量は機械が数え、素材は本当に減り、報酬の多くは本人の職の経験と里の力です。怪しい動きは週に一度、自動で運営に知らされます。</p>
      <div class="tbl-wrap"><table><thead><tr><th>起きそうなこと</th><th>防ぎ方</th></tr></thead><tbody>{fair_rows}</tbody></table></div>

      <h2 class="disp h2 wk-h" id="musubi">仲間</h2>
      <div class="tbl-wrap"><table><thead><tr><th>道具</th><th>数</th><th>できること</th></tr></thead><tbody>{mus}</tbody></table></div>

      <h2 class="disp h2 wk-h" id="cmd">コマンド</h2>
      <div class="tbl-wrap"><table><thead><tr><th>コマンド</th><th>すること</th></tr></thead><tbody>{cmd_rows}</tbody></table></div>
    </div>
  </div>
</section>'''


HS_PAGES = [("hisato.html", "里 Wiki｜灯原", "里のすべての数字。里を開く条件と礎、4つの格、5つの職のバフと依頼、位と棟梁の試し、施設、ずるの防ぎ方、仲間、コマンド。", hisato_page())]


# ───────────────────────── 技の組み立て ─────────────────────────
_AX_V = _hl.sha1((pathlib.Path(__file__).parent / "assets" / "ax" / "build-island.js").read_bytes()).hexdigest()[:8]


def wiki_build():
    data = {"capNeeds": HW["capNeeds"], "kind": _KIND, "paths": [
        {"id": p["id"], "k": p["k"], "name": p["name"], "c": _PCOL[i], "branches": p["branches"], "trial": p["trial"],
         "nodes": [{"id": n["id"], "name": n["name"], "b": n["branch"], "t": n["tier"], "kind": n["kind"], "req": n["req"], "cost": n["cost"], "eff": n["effect"], "parent": n["parent"]} for n in p["nodes"]]}
        for i, p in enumerate(HW["paths"])]}
    js = _wj.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    tabs = "".join(f'<button type="button" class="bd-tab" data-p="{i}" style="--c:{_PCOL[i]}"><span class="ws-k">{p["k"]}</span><span class="bd-tn">{p["name"]}</span><small class="dot" data-sum="{i}">Lv25</small></button>' for i, p in enumerate(HW["paths"]))
    hero = _wiki_hero("技の組み立て", "道の Lv を決めて技を選ぶと、使う技の種と覚える条件をその場で計算します。組み立てはリンクにして、そのまま Discord に貼れます。", "#F2B544", '<span aria-hidden="true">›</span><span>技の組み立て</span>', CH_ICONS["hiwaza"], "SKILL BUILDER")
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    {_wiki_side("build")}
    <div class="wk-main bd">
      <link rel="stylesheet" href="assets/ax/astryx.css?v={_AX_V}">
      <div class="bd-ax" data-builder-ax>
        <div class="bd-wait" data-ax-fallback><noscript><p class="note">この道具は JavaScript を使います。</p></noscript><p class="mu">技の木を用意しています…</p></div>
      </div>
      <h2 class="disp h2 wk-h">選んだ技</h2>
      <div class="bd-sum" data-summary></div>
      <p class="mu wk-small">数字はゲームと同じです。奥義は、三の段の技を {HW["capNeeds"]} つ覚え、奥義の試練を果たすと覚えられます（試練の進み具合は、ここでは数えません）。</p>
    </div>
  </div>
</section>
<script type="application/json" id="bd-data">{js}</script>
<script type="module" src="assets/ax/build-island.js?v={_AX_V}"></script>'''


WIKI_PAGES += [("wiki-build.html", "技の組み立て｜技 Wiki｜灯原", "技の組み立てシミュレーター。道の Lv と技を選ぶと、技の種と覚える条件を計算。組み立てはリンクで共有できます。", wiki_build())]


# ───────────────────────── 合わせ技・熟練・秘伝（技 5.0／5.1） ─────────────────────────
# data/hiwaza5.json は Hiwaza の Combos.java・Hiden.java から書き出したもの。数字は手で書かない。
H5 = _wj.loads((pathlib.Path(__file__).parent / "data" / "hiwaza5.json").read_text(encoding="utf-8"))
_NODE = {n["id"]: (i, n) for i, p in enumerate(HW["paths"]) for n in p["nodes"]}
_PLAIN = lambda s: s.split("（")[0]


def _skill_chip(sid):
    i, n = _NODE[sid]
    return f'<a href="wiki-{HW["paths"][i]["id"]}.html#{sid}" class="h5-sk" style="--c:{_PCOL[i]}"><small>{HW["paths"][i]["k"]}</small>{_E(_PLAIN(n["name"]))}</a>'


def _h5_side(cur):
    items = f'<a href="wiki.html"><span class="ws-k" style="--c:var(--amber)">≡</span>Wiki のはじめ</a>'
    items += f'<a href="wiki-combo.html" style="--c:var(--amber)"{" aria-current=\"page\"" if cur == "combo" else ""}><span class="ws-k">合</span>合わせ技と熟練</a>'
    items += f'<a href="wiki-hiden.html" style="--c:var(--amber)"{" aria-current=\"page\"" if cur == "hiden" else ""}><span class="ws-k">秘</span>秘伝</a>'
    items += f'<a href="wiki-ude.html" style="--c:var(--amber)"{" aria-current=\"page\"" if cur == "ude" else ""}><span class="ws-k">腕</span>腕試し</a>'
    items += f'<a href="wiki-oowaza.html" style="--c:var(--amber)"{" aria-current=\"page\"" if cur == "oowaza" else ""}><span class="ws-k">大</span>大技</a>'
    items += _wiki_others("waza")
    return f'<nav class="wside" aria-label="Wiki の目次"><p class="dot wside-h">技 Wiki</p>{items}</nav>'


def _combo_card(c, n):
    ia, na = _NODE[c["a"]]
    rows = "".join(f'<tr><th class="n">{_ROMAN[r + 1]}</th><td>{_E(c["effect"][r])}</td><td class="n">{"目覚めたとき" if r == 0 else "★" + str(H5["combo_cost"][r])}</td></tr>' for r in range(3))
    return f'''<article class="nc t3" id="{c["id"]}" style="--c:{_PCOL[ia]}" data-name="{_E(c["name"])}">
      <header><span class="nc-tag" style="color:var(--amber)">〔合わせ技〕</span><h3 class="disp">{_E(c["name"])}</h3><span class="nc-place dot">{n:02d} ／ {len(H5["combos"])}</span></header>
      <p class="h5-pair">{_skill_chip(c["a"])}<span class="h5-plus" aria-hidden="true">＋</span>{_skill_chip(c["b"])}</p>
      <div class="tbl-wrap"><table class="nc-t"><thead><tr><th>段</th><th>効き目</th><th>段を上げるのに要る</th></tr></thead><tbody>{rows}</tbody></table></div>
      <p class="nc-need"><span>はじめの手がかり</span>{_E(c["hint"])}</p>
      <p class="nc-foot mu"><span class="dot">id: {c["id"]}</span></p>
    </article>'''


def wiki_combo():
    CB = H5["combos"]
    hero = _wiki_hero("合わせ技と熟練", "ちがう道の2つの技がひとつに響き合う「合わせ技」20種と、使うほど技の見た目が育つ「熟練」。技 5.0 で足されたものです。強さの数字は、元の技のままです。", "#F2B544",
                      '<span aria-hidden="true">›</span><span>合わせ技と熟練</span>', CH_ICONS["hiwaza"], "COMBO ・ MASTERY")
    tbl = "".join(f'<tr><th><a href="#{c["id"]}" style="color:{_PCOL[_NODE[c["a"]][0]]}">{_E(c["name"])}</a></th><td>{_skill_chip(c["a"])}</td><td>{_skill_chip(c["b"])}</td></tr>' for c in CB)
    cards = "".join(_combo_card(c, k + 1) for k, c in enumerate(CB))
    flow = steps([("book", "#5AAAFF", "2つの技を覚える", "ちがう道の決まった2つを、どちらも一の段以上"),
                  ("star", "#F2B544", "目覚める", "画面とチャットで知らせます"),
                  ("bolt", "#6FD39A", "★で段を上げる", "2段目 ★3・3段目 ★5")])
    st = H5["stage"]
    look = ["粒がふえる", "音が変わる", "名前が道の色になる", "足もとに輪がうかぶ", "名前に ◆ がつき、称号「〇の使い手」がもらえる"]
    srows = "".join(f'<tr><th class="n">{s + 1}</th><td><b>{H5["stageName"][s + 1]}</b></td><td class="n">{_num(st[s])} 回</td><td>{look[s]}</td></tr>' for s in range(5))
    acts = sum(1 for i, n in _NODE.values() if n["kind"] == 2)
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    {_h5_side("combo")}
    <div class="wk-main">
      <div class="wk-stats big"><div><b class="dot">{len(CB)}</b><span>合わせ技</span></div><div><b class="dot">3</b><span>段まで育つ</span></div><div><b class="dot">★{H5["combo_cost"][2]}</b><span>3段目に要る★</span></div><div><b class="dot">5</b><span>熟練の段</span></div></div>
      <nav class="wk-jump" aria-label="ページの中"><a href="#awake">目覚めと育て方 →</a><a href="#list">20の合わせ技 →</a><a href="#mastery">熟練 →</a><a href="wiki-hiden.html">秘伝 →</a></nav>

      <h2 class="disp h2 wk-h" id="awake">目覚めと育て方</h2>
      {flow}
      <div class="two wk-two">
        <div><h3 class="disp h3">目覚めさせる</h3><p class="mu">ちがう道の決まった2つの技を、<b>どちらも一の段以上</b>覚えていると、ひとりでに目覚めます（自動の技は、道の Lv で身についていれば数えます）。目覚めると、画面とチャットに知らせが出て、音と光の粒が舞います。統合版では、操作が止まらないように、題とチャットで知らせます。</p>
          <p class="mu wk-small">はじめは「？？？」と、片方の技だけの手がかりが出ます。全部で何個目覚めたか（例：7／20）も出ます。いまの人も、条件を満たしていれば、すぐ目覚めます。</p></div>
        <div><h3 class="disp h3">★で育てる</h3><p class="mu">目覚めたてが1段。<b>★{H5["combo_cost"][1]}</b>で2段、<b>★{H5["combo_cost"][2]}</b>で3段になり、効き目が伸びます。★は、2つの道のうち<b>使える★の多い方から自動で</b>はらいます。極意を育てきって余った★の使い道にもなります。</p>
          <p class="mu wk-small">払った★は、画面の「★を戻す」で、<b>お金も手間もなく全部</b>戻せます（段は1に戻り、目覚めは残ります）。技を灯し直したときも、段は1に戻って★が返ります。</p></div>
      </div>
      <div class="two wk-two">
        <div><h3 class="disp h3">オンとオフ</h3><p class="mu">合わせ技は、ひとつずつオン／オフできます（画面の右クリック）。いらないものは止めておけます。一覧は <span class="kbd">/waza combo</span> か、技の画面の「合わせ技」。</p></div>
        <div><h3 class="disp h3">元の技が要る</h3><p class="mu">元の2つの技のどちらかを忘れる（灯し直す）と、その合わせ技は働きません。段は残るので、覚え直せばまた効きます。元の技が働かない所（深層・ボスの世界など）では、合わせ技も働きません。</p></div>
      </div>

      <h2 class="disp h2 wk-h" id="list">20の合わせ技</h2>
      <p class="mu wk-p">名前をおすと、下のくわしい説明へ飛びます。技の名前をおすと、その技の説明へ飛びます。</p>
      <div class="tbl-wrap"><table><thead><tr><th>合わせ技</th><th>ひとつめの技</th><th>ふたつめの技</th></tr></thead><tbody>{tbl}</tbody></table></div>
      <div class="ncs" style="margin-top:24px">{cards}</div>

      <h2 class="disp h2 wk-h" id="mastery">熟練</h2>
      <p class="mu wk-p">使う技（発動の{acts}の技）は、うまく使うたびに回数が数えられ、5つの段で<b>見た目</b>が育ちます。<b>強さ・待ち時間・気力は変わりません。</b>まわりの人にも見えるので、ちょっとした自慢になります。</p>
      <div class="tbl-wrap"><table><thead><tr><th>段</th><th>呼び名</th><th>要る回数</th><th>見た目</th></tr></thead><tbody>{srows}</tbody></table></div>
      <p class="mu wk-small">技の画面の使う技の一覧に、いまの段と、次の段までの回数が出ます。5段（極め）になると、まわりの人にも知らされます。</p>
      <nav class="pager wk-pager" aria-label="前後のページ"><a href="wiki-build.html" class="pg prev" style="--c:var(--amber)"><small class="dot">← 前</small><b>技の組み立て</b><span class="mu">技を選んで、組み立てを人に見せる。</span></a><a href="wiki-hiden.html" class="pg next" style="--c:var(--amber)"><small class="dot">次 →</small><b>秘伝</b><span class="mu">技を別の形に化けさせる書、20種。</span></a></nav>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


def _hiden_card(x, n):
    i, nd = _NODE[x["base"]]
    top = "最後の段" if len(nd["req"]) == 1 else _ROMAN[len(nd["req"])]
    return f'''<article class="nc t3" id="{x["id"]}" style="--c:{_PCOL[i]}" data-name="{_E(x["name"])}">
      <header><span class="nc-tag" style="color:{_PCOL[i]}">〔{HW["paths"][i]["name"]}〕</span><h3 class="disp">{_E(x["name"])}</h3><span class="nc-place dot">{n:02d} ／ {len(H5["hiden"])}</span></header>
      <p class="h5-pair">{_skill_chip(x["base"])}<span class="h5-plus" aria-hidden="true">→</span><span class="h5-sk h5-to" style="--c:{_PCOL[i]}">{_E(x["name"])}</span></p>
      <p class="nc-desc">{_E(x["effect"])}</p>
      <p class="nc-need"><span>読む条件</span>元の技「{_E(_PLAIN(nd["name"]))}」を最上段（{top}）まで覚える</p>
      <p class="nc-foot mu"><span>待ち時間・気力は元の技と同じ（ちがうものは上に書いたとおり）</span><span class="dot">id: {x["id"]}</span></p>
    </article>'''


def wiki_hiden():
    HD = H5["hiden"]
    hero = _wiki_hero("秘伝", f"技を別の形に化けさせる書、{len(HD)}種。深層・ボス・釣り・夜祭・腕試しで手に入ります。元の形にも、いつでも戻せます。", "#F2B544",
                      '<span aria-hidden="true">›</span><span>秘伝</span>', CH_ICONS["hiwaza"], "HIDEN")
    cards = "".join(f'<h2 class="disp h3 br-h" style="--c:{_PCOL[k]}"><span class="dot">{p["k"]}</span>{p["name"]}</h2>' + "".join(_hiden_card(x, HD.index(x) + 1) for x in HD if _NODE[x["base"]][0] == k)
                    for k, p in enumerate(HW["paths"]) if any(_NODE[x["base"]][0] == k for x in HD))
    flow = steps([("gift", "#F2B544", "手に入れる", "遊んだごほうびと、人どうしの市場から"),
                  ("lock", "#5AAAFF", "元の技を最上段へ", "最上段まで覚えていないと読めません"),
                  ("book", "#6FD39A", "読む", "手に持って右クリック。書は消えます"),
                  ("bolt", "#FF7AE6", "切りかえる", "元の形 ⇄ 化けた形")])
    drops = [("釣りの主（ぬし）を釣る", "25%", "釣の道の秘伝が出やすい（×4）"), ("大物との掛け合いに勝つ", "2%", "釣の道の秘伝が出やすい（×4）"),
             ("深層の主：10層", "15%", "使う技（発動）の秘伝が出やすい（×2）"), ("深層の主：20層から", "30%", "同上"), ("深層の主：40層から", "50%", "同上"),
             ("ボス：章の主・最後のボス（はじめて）", "100%", "どれも同じ見込み"), ("ボス：章の主・最後のボス（2回目から）", "10%", "同上"), ("ボス：ほか", "3%", "同上"),
             ("夜祭：1位", "30%", "どれも同じ見込み。順位のない種目は、勝者が1位あつかい"), ("夜祭：2〜3位", "10%", "同上"), ("腕試しで名人にはじめて届く", "100%", "その道の秘伝書")]
    drow = "".join(f'<tr><th>{a}</th><td class="n">{b}</td><td>{c}</td></tr>' for a, b, c in drops)
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    {_h5_side("hiden")}
    <div class="wk-main">
      <div class="wk-stats big"><div><b class="dot">{len(HD)}</b><span>秘伝</span></div><div><b class="dot">2</b><span>1つの道につき</span></div><div><b class="dot">{H5["shardsPerBook"]}</b><span>かけら（覚えている書を読むと）</span></div><div><b class="dot">{H5["shardsForBook"]}</b><span>かけらで書1冊</span></div></div>
      <nav class="wk-jump" aria-label="ページの中"><a href="#how">読み方 →</a><a href="#drop">手に入る所 →</a><a href="#shard">かけら →</a><a href="#list">20の秘伝 →</a></nav>

      <h2 class="disp h2 wk-h" id="how">読み方と切りかえ</h2>
      {flow}
      <div class="two wk-two">
        <div><h3 class="disp h3">書を読む</h3><p class="mu">秘伝の書は、持ち物の本です（知恵の本の形）。<b>手に持って右クリック</b>するか、技の画面の「秘伝」から読みます。<b>元の技を最上段まで覚えていないと読めません</b>（そのときは理由が出て、書は消えません）。読むと秘伝を覚え、書は消えます。</p></div>
        <div><h3 class="disp h3">元の形 ⇄ 化けた形</h3><p class="mu">覚えた秘伝は、いつでも切りかえられます（どちらかだけが効きます）。技の画面の「秘伝」、<span class="kbd">/waza hiden</span>、統合版のフォームから。損はしません。灯し直しても、秘伝は覚えたままです。</p></div>
      </div>
      <p class="mu wk-small">化けた形の数字は、元の技の最上段のものです。書は人に渡せて、市場で売り買いもできます。作業台や金床の材料にはできません。<b>お金で強くはなりません</b>：サーバーの店・カジノ・寄付では出ず、遊んだごほうびと、人どうしの市場だけです。</p>

      <h2 class="disp h2 wk-h" id="drop">手に入る所</h2>
      <div class="tbl-wrap"><table><thead><tr><th>どこで</th><th>見込み</th><th>出る秘伝</th></tr></thead><tbody>{drow}</tbody></table></div>
      <p class="mu wk-small">まだ覚えていない秘伝は、×1.5 出やすくなります（かけらばかりにならないように）。遊んでいないあいだに手に入った書は、次に入ったときに渡されます。腕試しの名人のごほうびは、その道の秘伝書です（<a href="wiki-ude.html">腕試し</a>）。</p>

      <h2 class="disp h2 wk-h" id="shard">秘伝のかけら</h2>
      <div class="two wk-two">
        <div><h3 class="disp h3">同じ書を読んだら</h3><p class="mu">もう覚えている秘伝の書を読むと、<b>秘伝のかけら {H5["shardsPerBook"]} つ</b>になります。無駄にはなりません。</p></div>
        <div><h3 class="disp h3">かけらを替える</h3><p class="mu">かけらが <b>{H5["shardsForBook"]} 個</b>たまったら、技の画面の「秘伝」で、まだ覚えていない秘伝の書 1冊（無作為）に替えられます。</p></div>
      </div>

      <h2 class="disp h2 wk-h" id="list">20の秘伝</h2>
      <div class="ncs">{cards}</div>
      <nav class="pager wk-pager" aria-label="前後のページ"><a href="wiki-combo.html" class="pg prev" style="--c:var(--amber)"><small class="dot">← 前</small><b>合わせ技と熟練</b><span class="mu">ちがう道の2つの技が響き合う。</span></a><a href="wiki-ude.html" class="pg next" style="--c:var(--amber)"><small class="dot">次 →</small><b>腕試し</b><span class="mu">道ごとの10の挑戦で、腕を点で測る。</span></a></nav>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


WIKI_PAGES += [("wiki-combo.html", "合わせ技と熟練｜技 Wiki｜灯原", f"技 5.0 の合わせ技{len(H5['combos'])}種：どの2つの技で目覚めるか、3段の効き目、★での育て方と戻し方。使うほど見た目が育つ熟練の5段。", wiki_combo()),
               ("wiki-hiden.html", "秘伝｜技 Wiki｜灯原", f"技 5.1 の秘伝{len(H5['hiden'])}種：元の技から化けた形、読み方と切りかえ、秘伝のかけら、手に入る所と見込み。", wiki_hiden())]


def _ude_len(s):
    return "一晩" if s == 0 else _sec(s)


def wiki_ude():
    UD = H5["ude"]
    hero = _wiki_hero("腕試し", "道ごとに1つ、10種の挑戦。腕を点で測り、段（並・上・達人・名人）と自分の最高を残します。はじめて届いた段で、ごほうびがあります。", "#F2B544",
                      '<span aria-hidden="true">›</span><span>腕試し</span>', CH_ICONS["hiwaza"], "TRIAL")

    def _line(i, k):
        v = UD[i]["line"][k]
        if i == 0:
            return f'{300 - v}秒以内'
        return f'{_num(v)} {UD[i]["unit"]}'
    tbl = "".join(f'<tr><th><a href="#u-{HW["paths"][i]["id"]}" style="color:{_PCOL[i]}">{HW["paths"][i]["k"]}　{_E(u["name"])}</a></th><td class="n">{_ude_len(u["seconds"])}</td><td class="n">{u["perDay"]}回</td>'
                  + "".join(f'<td class="n">{_line(i, k)}</td>' for k in range(3)) + '</tr>' for i, u in enumerate(UD))
    cards = ""
    for i, u in enumerate(UD):
        p = HW["paths"][i]
        cards += f'''<article class="nc t3" id="u-{p["id"]}" style="--c:{_PCOL[i]}" data-name="{_E(u["name"])}">
      <header><span class="nc-tag" style="color:{_PCOL[i]}">〔{p["name"]}〕</span><h3 class="disp">{_E(u["name"])}</h3><span class="nc-place dot">{i + 1:02d} ／ {len(UD)}</span></header>
      <p class="nc-desc">{_E(u["rule"])}</p>
      <p class="nc-act"><span>長さ</span><b class="dot">{_ude_len(u["seconds"])}</b><span>1日</span><b class="dot">{u["perDay"]}回</b><span>数える単位</span><b class="dot">{_E(u["unit"])}</b></p>
      <div class="tbl-wrap"><table class="nc-t"><thead><tr><th>段</th><th>要る点</th><th>はじめて届いたとき</th></tr></thead><tbody>
        <tr><th>上</th><td class="n">{_line(i, 0)}</td><td>灯銭 {H5["udeReward"]["up"]}</td></tr>
        <tr><th>達人</th><td class="n">{_line(i, 1)}</td><td>灯銭 {H5["udeReward"]["master"]} ＋ 称号「{p["k"]}の達人」</td></tr>
        <tr><th>名人</th><td class="n">{_line(i, 2)}</td><td>称号「{p["k"]}の名人」＋ {p["name"]}の秘伝書</td></tr></tbody></table></div>
      <p class="nc-foot mu"><span class="dot">{p["id"]}</span></p>
    </article>'''
    flow = steps([("book", "#5AAAFF", "道を選ぶ", "技の入口の「腕試し」の札から"),
                  ("flag", "#F2B544", "始める", "決まった長さのあいだ、点をかせぐ"),
                  ("trophy", "#6FD39A", "段が決まる", "並・上・達人・名人。最高は残る"),
                  ("gift", "#FF7AE6", "ごほうび", "はじめて届いた段ごとに1回だけ")])
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    {_h5_side("ude")}
    <div class="wk-main">
      <div class="wk-stats big"><div><b class="dot">{len(UD)}</b><span>腕試し（道ごとに1つ）</span></div><div><b class="dot">4</b><span>段（並・上・達人・名人）</span></div><div><b class="dot">100%</b><span>名人で秘伝書</span></div></div>
      <nav class="wk-jump" aria-label="ページの中"><a href="#how">始め方 →</a><a href="#reward">段とごほうび →</a><a href="#list">10の腕試し →</a><a href="#week">今週のこと →</a></nav>

      <h2 class="disp h2 wk-h" id="how">始め方</h2>
      {flow}
      <div class="two wk-two">
        <div><h3 class="disp h3">どこから始める</h3><p class="mu">技の入口の「腕試し」の札から、道を選んで「始める」。コマンドなら <span class="kbd">/waza trial</span> のあとに道の名前、やめるときは <span class="kbd">/waza trial stop</span>。統合版は、技のフォームの「腕試し」から。夜祭のあいだは始められません。</p></div>
        <div><h3 class="disp h3">1日の回数</h3><p class="mu">道ごとに<b>1日3回</b>（夜の道だけ一晩の挑戦なので<b>1日1回</b>）。毎日0時（日本時間）に戻ります。今週のことの腕比べも、同じ回数を使います。</p></div>
      </div>
      <p class="mu wk-small">サバイバルで始めます。灯の腕試しは、灯籠のしくみが動いているときだけできます。夜の腕試しは、夜になってから始めます。</p>

      <h2 class="disp h2 wk-h" id="reward">段とごほうび</h2>
      <p class="mu wk-p">点が多いほど、上の段です。ごほうびは<b>その段にはじめて届いたときの1回だけ</b>（同じ段でまた届いても、もらえません）。段を飛びこえたときは、その分もまとめてもらえます。</p>
      <div class="tbl-wrap"><table><thead><tr><th>段</th><th>ごほうび</th></tr></thead><tbody>
        <tr><th>並</th><td>なし（点がつけば並）</td></tr>
        <tr><th>上</th><td>灯銭 {H5["udeReward"]["up"]}</td></tr>
        <tr><th>達人</th><td>灯銭 {H5["udeReward"]["master"]} ＋ 称号「〇の達人」</td></tr>
        <tr><th>名人</th><td>称号「〇の名人」＋ その道の<a href="wiki-hiden.html">秘伝書</a>（100%）</td></tr></tbody></table></div>
      <p class="mu wk-small">自分の最高の点と段は記録に残ります。道ごとの番付は、腕試しの画面で道の札を<b>シフト＋クリック</b>（統合版は道を選んで「番付」）で見られます。点のしきい値は目安で、様子を見て変わることがあります。</p>

      <h2 class="disp h2 wk-h" id="week">今週のことの腕比べ</h2>
      <p class="mu wk-p">今週のことの腕比べが「道の試し」の週は、「5分でどれだけ育てたか」のかわりに、<b>この腕試しの点</b>で競います（画面の「始める」は腕試しを始めます）。数え方は<b>週のはじめに決まり、その週のあいだは変わりません</b>。</p>

      <h2 class="disp h2 wk-h" id="list">10の腕試し</h2>
      <p class="mu wk-p">段の点は目安で、遊んでみて変わることがあります。</p>
      <div class="tbl-wrap"><table><thead><tr><th>腕試し</th><th>長さ</th><th>1日</th><th>上</th><th>達人</th><th>名人</th></tr></thead><tbody>{tbl}</tbody></table></div>
      <p class="mu wk-small">灯の腕試しは、点が「300から、倒すまでにかかった秒を引いた数」。表では、かかった秒で書いてあります。</p>
      <div class="ncs" style="margin-top:24px">{cards}</div>
      <nav class="pager wk-pager" aria-label="前後のページ"><a href="wiki-hiden.html" class="pg prev" style="--c:var(--amber)"><small class="dot">← 前</small><b>秘伝</b><span class="mu">技を別の形に化けさせる書、20種。</span></a><a href="wiki.html" class="pg next" style="--c:var(--amber)"><small class="dot">次 →</small><b>Wiki のはじめ</b><span class="mu">すべての技の一覧と、育て方。</span></a></nav>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


WIKI_PAGES += [("wiki-ude.html", "腕試し｜技 Wiki｜灯原", f"技 5.2 の腕試し{len(H5['ude'])}種：道ごとの挑戦、長さ・1日の回数、並・上・達人・名人の点、ごほうび、始め方、今週のことの腕比べ。", wiki_ude())]


# ───────────────────────── 大技（技 6.0）・灯運び（里 2.0） ─────────────────────────
# data/oowaza.json・data/hihakobi.json は Oowaza.java・Tabi.java から書き出したもの。数字は手で書かない。
OW = _wj.loads((pathlib.Path(__file__).parent / "data" / "oowaza.json").read_text(encoding="utf-8"))
HB = _wj.loads((pathlib.Path(__file__).parent / "data" / "hihakobi.json").read_text(encoding="utf-8"))
_OW_KIND = ["放つ", "広げる"]


def _oowaza_card(w):
    pt, c = HW["paths"][w["path"]], _PCOL[w["path"]]
    lv = [f'Lv{OW["open"][w["kind"]]} から', f'Lv{OW["step2"]} から', f'Lv{OW["step3"]} から', "重ねたとき"]
    rows = "".join(f'<tr><th class="n">{["一の段", "二の段", "三の段", "重ねの段"][k]}</th><td>{_E(w["effect"][k])}</td><td class="n">{lv[k]}</td></tr>' for k in range(4))
    return f'''<article class="nc t3" id="{w["id"]}" style="--c:{c}" data-name="{_E(w["name"])}">
      <header><span class="nc-tag" style="color:{c}">〔{pt["name"]}・{_OW_KIND[w["kind"]]}〕</span><h3 class="disp">{_E(w["name"])}</h3><span class="nc-place dot">{_E(w["hand"])}</span></header>
      <p class="nc-desc">{_E(w["line"])}</p>
      <div class="tbl-wrap"><table class="nc-t"><thead><tr><th>段</th><th>効き目</th><th>道の Lv</th></tr></thead><tbody>{rows}</tbody></table></div>
    </article>'''


def wiki_oowaza():
    L = OW["list"]
    hero = _wiki_hero("大技", "いつもの作業でためた昂りを、ひと跳びで放つ。10の道に2つずつ、ぜんぶで20。だれかと続けて出すと、重なって強くなります。", "#F2B544",
                      '<span aria-hidden="true">›</span><span>大技</span>', CH_ICONS["hiwaza"], "")
    flow = steps([("pick", "#5AAAFF", "いつも通りに遊ぶ", "掘る・切る・釣る・戦うと、その道の昂りがたまる"),
                  ("bell", "#F2B544", "満ちると知らせが出る", "早くて5分ほど。使うまで消えない"),
                  ("bolt", "#FF7AE6", "しゃがんだまま跳ぶ", "手に持っている物の道の大技が出る"),
                  ("people", "#6FD39A", "だれかと重ねる", f'{OW["stackSec"]}秒以内に続けると、あとの人ほど強い')])
    tbl = "".join(f'<tr><th style="color:{_PCOL[i]}">{HW["paths"][i]["name"]}</th><td>{_E(L[i * 2]["hand"])}</td><td><a href="#{L[i * 2]["id"]}">{_E(L[i * 2]["name"])}</a></td><td><a href="#{L[i * 2 + 1]["id"]}">{_E(L[i * 2 + 1]["name"])}</a></td></tr>' for i in range(10))
    cs = "".join(_oowaza_card(w) for w in L)
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    {_h5_side("oowaza")}
    <div class="wk-main">
      <nav class="wk-jump" aria-label="ページの中"><a href="#how">出し方 →</a><a href="#stack">重ね →</a><a href="#list">20の大技 →</a></nav>

      <h2 class="disp h2 wk-h" id="how">出し方</h2>
      {flow}
      <div class="two wk-two">
        <div><h3 class="disp h3">覚えるのに、何もいりません</h3><p class="mu">「放つ」は道の Lv{OW["open"][0]}、「広げる」は Lv{OW["open"][1]} から使えます。技の種も★も使いません。いままでの<b>最高の Lv</b>で見るので、灯し直しをしても消えません。いまの技や Lv は、そのままです。</p></div>
        <div><h3 class="disp h3">放つ・広げる</h3><p class="mu"><b>放つ</b>は、その場で一度に効く一撃。<b>広げる</b>は、しばらく続く場で、中にいる人みんなに効きます。道ごとにどちらか1つを選び、いつでも無料で替えられます。</p></div>
      </div>
      <div class="two wk-two">
        <div><h3 class="disp h3">画面とコマンド</h3><p class="mu"><span class="kbd">/waza</span> の「大技」で、昂りのたまり具合と形の選びかえ。<span class="kbd">/waza oowaza 道</span> でも出せます。統合版も、同じようにしゃがんで跳びます。</p></div>
        <div><h3 class="disp h3">使えない所</h3><p class="mu">ボス・夜祭・カジノ・深層などの専用の世界では出ません。ほかの里の土地や鍵のかかった物は、大技でもこわせません。出したくない人は、「大技」の画面で切れます。</p></div>
      </div>

      <h2 class="disp h2 wk-h" id="stack">重ね</h2>
      <p class="mu wk-p">だれかの大技から<b>{OW["stackSec"]}秒以内・{OW["stackR"]}マス以内</b>で、ちがう人が大技を出すと「重ね」になります。二重・三重…五重まで。</p>
      {cards([("bolt", "#FF7AE6", "一段強くなる", "重ねた人の大技が、1つ上の段で出る"), ("fire", "#F2B544", "昂りがもどる", f'重ねた全員に +{OW["back"]}（1つの重ねで {OW["backMax"]} まで）'), ("people", "#6FD39A", "近くの人にも", f'見ていた人の、育てている道に +{OW["near"]}')], cols=3)}

      <h2 class="disp h2 wk-h" id="list">20の大技</h2>
      <div class="tbl-wrap"><table><thead><tr><th>道</th><th>手に持つ物</th><th>放つ</th><th>広げる</th></tr></thead><tbody>{tbl}</tbody></table></div>
      <p class="mu wk-small">素手のときは、さっきまで育てていた道の大技が出ます。剣や弓は、夜・術・灯のうち満ちている道です。</p>
      <div class="ncs" style="margin-top:24px">{cs}</div>
      <nav class="pager wk-pager" aria-label="前後のページ"><a href="wiki-ude.html" class="pg prev" style="--c:var(--amber)"><small class="dot">← 前</small><b>腕試し</b><span class="mu">道ごとの10の挑戦で、腕を点で測る。</span></a><a href="wiki.html" class="pg next" style="--c:var(--amber)"><small class="dot">次 →</small><b>Wiki のはじめ</b><span class="mu">すべての技をさがす。</span></a></nav>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


def _hb_reach(b):
    a, z = HB["reach"][b]
    return f"{_num(a)}〜{_num(z)} マス"


def wiki_hihakobi():
    c = "#E9824A"
    perk = {x["id"]: x for x in HB["perks"]}
    side = '<a href="hisato.html"><span class="ws-k" style="--c:#E9824A">里</span>里のすべての数字</a><a href="wiki-hihakobi.html" style="--c:#E9824A" aria-current="page"><span class="ws-k">火</span>灯運び</a>' + _wiki_others("hisato")
    hero = _wiki_hero("灯運び", "野に灯った「名のある火」を、仲間と守りながら、歩いて里灯まで運ぶ。運んだ火は里に残り、小さな恵みをくれます。", c,
                      '<span aria-hidden="true">›</span><span>灯運び</span>', CH_ICONS["sato"], "", "hisato")
    flow = steps([("flag", "#F2B544", "火をえらぶ", "/sato の「灯運び」。その日の3つから1つ"),
                  ("map", "#5AAAFF", "火のそばへ", "/hihakobi iku で飛べる（1つの旅で1回）"),
                  ("fire", "#E9824A", "担いで歩く", "そばでしゃがむと担ぐ。2人でしゃがむと手わたし"),
                  ("house", "#6FD39A", "里灯に入れる", "里灯のそばまで運ぶと、灯入れ")])
    gift = "".join(f'<tr><th>{HB["band"][b]}</th><td class="n">{_hb_reach(b)}</td><td class="n">+{HB["power"][b]}</td><td class="n">+{HB["spirit"][b]}</td><td class="n">{HB["book"][b]}%</td></tr>' for b in range(3))
    prow = "".join(f'<tr><th>{_E(x["jp"])}</th><td>{_E(x["about"])}</td>' + "".join(f'<td class="n">{_E(v)}</td>' for v in x["line"]) + "</tr>" for x in HB["perks"])
    frow = "".join(f'<tr id="{f["id"]}"><th><span style="color:{f["color"]}">◆</span> {_E(f["jp"])}<br><small class="mu">{_E(f["yomi"])}</small></th><td class="n">{HB["band"][f["band"]]}</td><td>{_E(perk[f["perk"]]["line"][f["band"]])}</td><td class="mu">{_E(f["about"])}</td></tr>' for f in HB["fires"])
    slot = "・".join(f"{k}種で{n}つ" for k, n in HB["slots"])
    mile = "・".join(f"{k}種で +{_num(n)}" for k, n in HB["mile"])
    return hero + f'''
<section class="stratum s-deep wk">
  <div class="edge"></div>
  <div class="wrap wk-in">
    <nav class="wside" aria-label="Wiki の目次"><p class="dot wside-h">里 Wiki</p>{side}</nav>
    <div class="wk-main">
      <nav class="wk-jump" aria-label="ページの中"><a href="#how">遊び方 →</a><a href="#might">火勢 →</a><a href="#gift">お礼 →</a><a href="#yashiro">灯の社 →</a><a href="#fires">{len(HB["fires"])}の火 →</a></nav>

      <h2 class="disp h2 wk-h" id="how">遊び方</h2>
      {flow}
      <div class="two wk-two">
        <div><h3 class="disp h3">庵でも、1人でも</h3><p class="mu">里か庵に入っていれば、だれでも出立できます。敵の数は、火の近くにいる人の数で決まります。やりとげられるのは里ごとに1日1回。しくじってもなくす物はなく、{HB["retry"]}分おけば、その日のうちにまた出立できます。</p></div>
        <div><h3 class="disp h3">よその里の火も手伝える</h3><p class="mu">どこかの里が火を運びはじめると、知らせが出ます。<span class="kbd">/hihakobi iku 里の名前</span> で火のそばへ。里に入っていない人も、お礼は同じです。里長と補佐は「民だけで運ぶ」にもできます。</p></div>
      </div>
      <div class="two wk-two">
        <div><h3 class="disp h3">火は、歩いて運ぶ</h3><p class="mu">飛ぶ・転移する・速い乗り物に乗る・倒れる・抜けると、火はその場に残ります。だれでも拾えます。地面に置いたまま{HB["down"]}分たつと、火は野へ帰ります。</p></div>
        <div><h3 class="disp h3">道中のできごと</h3><p class="mu">待ち伏せ・霧・古い灯籠・灯喰いの影・追い風・落とし物。遠い火ほど多く起きます。だれかの里の中では、荒ごとは起きません。</p></div>
      </div>

      <h2 class="disp h2 wk-h" id="might">火勢</h2>
      <p class="mu wk-p">火の元気は 0〜100。0 になると、火は野へ帰ります。仲間が近くにいるほど、減りにくくなります。</p>
      <div class="two wk-two">
        <div><h3 class="disp h3" style="color:#6FD39A">もどる</h3><div class="tbl-wrap"><table class="nc-t"><tbody><tr><th>灯籠の灯りの中</th><td class="n">少しずつ</td></tr><tr><th>開いている店のそば（灯の宿）</th><td class="n">+{HB["inn"]}</td></tr><tr><th>古い灯籠から分けてもらう</th><td class="n">+{HB["old"]}</td></tr><tr><th>頭・影を倒す</th><td class="n">+{HB["chief"]}</td></tr><tr><th>落とし物を拾う</th><td class="n">+{HB["find"]}</td></tr><tr><th>敵を倒す</th><td class="n">+{HB["kill"]}</td></tr></tbody></table></div></div>
        <div><h3 class="disp h3" style="color:#FF8A7A">へる</h3><div class="tbl-wrap"><table class="nc-t"><tbody><tr><th>走る・乗る</th><td>大きくへる</td></tr><tr><th>水の中</th><td>とても大きくへる</td></tr><tr><th>暗がり・雨</th><td>少しずつへる</td></tr><tr><th>担いだ人が殴られる</th><td>そのたびにへる</td></tr><tr><th>里から遠ざかる</th><td>大きくへる</td></tr></tbody></table></div></div>
      </div>

      <h2 class="disp h2 wk-h" id="gift">お礼</h2>
      <div class="tbl-wrap"><table><thead><tr><th>火</th><th>里灯から</th><th>里の力</th><th>大技の昂り</th><th>秘伝書</th></tr></thead><tbody>{gift}</tbody></table></div>
      <p class="mu wk-small">運んだ人には、灯銭と経験値も届きます（灯銭は、1日にかせげる上限の中）。秘伝書は、運んだ人のだれか1人に。里の力は、庵では少し小さくなります。火のそばに、運んだ時間の3割よりいた人が「運んだ人」です。</p>
      <div class="two wk-two">
        <div><h3 class="disp h3">灯の宿</h3><p class="mu">開いている店のそばを火が通ると、その店が「灯の宿」になります。火がひと休みし、よその里の旅なら、店の主にもお礼の灯銭が届きます。道ばたの店ほど、寄ってもらいやすくなります。</p></div>
        <div><h3 class="disp h3">実績</h3><p class="mu">灯運びの実績が15あります。<a href="akashi-life.html">暮の章</a>で見られます。</p></div>
      </div>

      <h2 class="disp h2 wk-h" id="yashiro">灯の社</h2>
      <p class="mu wk-p">運び入れた火は、里の「灯の社」に残ります。灯した火は、<b>里の土地の中にいる民</b>に小さな恵みをくれます。灯せる数は、集めた種類で {slot}。同じ火をまた運ぶと「輝き」が上がり、恵みが1割ずつ大きくなります（★{HB["shine"]}まで）。</p>
      <p class="mu wk-small">種類がそろうと、里の力も増えます：{mile}。どの火を灯すかは、里長と補佐が <span class="kbd">/hihakobi yashiro</span> で、いつでも無料で替えられます。同じ恵みの火を2つ灯しても、大きいほうだけが効きます。</p>
      <div class="tbl-wrap"><table><thead><tr><th>恵み</th><th></th><th>近い火</th><th>中くらいの火</th><th>遠い火</th></tr></thead><tbody>{prow}</tbody></table></div>

      <h2 class="disp h2 wk-h" id="fires">{len(HB["fires"])}の「名のある火」</h2>
      <p class="mu wk-p">その日に見つかる3つは、里ごと・日ごとに変わります。まだ持っていない火が出やすくなっています。</p>
      <div class="tbl-wrap"><table><thead><tr><th>火</th><th>距離</th><th>恵み</th><th></th></tr></thead><tbody>{frow}</tbody></table></div>
      <nav class="pager wk-pager" aria-label="前後のページ"><a href="hisato.html" class="pg prev" style="--c:#E9824A"><small class="dot">← 前</small><b>里 Wiki</b><span class="mu">里のすべての数字。</span></a><a href="guide-sato.html" class="pg next" style="--c:#E9824A"><small class="dot">次 →</small><b>里の章</b><span class="mu">里の開き方と暮らし。</span></a></nav>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


WIKI_PAGES += [("wiki-oowaza.html", "大技｜技 Wiki｜灯原", f"技 6.0 の大技{len(OW['list'])}種：昂りのため方、しゃがんで跳ぶ出し方、放つ・広げる、段ごとの効き目、だれかと重ねる五重まで。", wiki_oowaza()),
               ("wiki-hihakobi.html", "灯運び｜里 Wiki｜灯原", f"里 2.0 の灯運び：名のある火{len(HB['fires'])}種、火勢、道中のできごと、お礼、灯の社の恵み、よその里の手伝い方。", wiki_hihakobi())]


# ───────────────────────── 支える（寄付） ─────────────────────────
import json as _json, html as _html

# PayPay の受け取り。どちらか（両方でも）を入れると、ボタン・QR・コピーが出る。空のあいだは「準備中」。
PAYPAY_LINK = ""   # PayPay アプリの「受け取りリンク」（https://… で始まるもの）
PAYPAY_ID = ""     # PayPay ID（アプリの「送る」→ ID で検索してもらう）
SUPPORT_CH = "#支援"  # 送ったあとに知らせてもらう Discord のチャンネル名

try:
    _live_sup = pathlib.Path(__file__).parent / "data" / "live" / "supporters.json"
    SUPPORTERS = _json.loads((_live_sup if _live_sup.exists() else pathlib.Path(__file__).parent / "data" / "supporters.json").read_text(encoding="utf-8"))
except (OSError, ValueError):
    SUPPORTERS = []


def _qr_svg(text):
    try:
        import segno
    except ImportError:
        return ""
    q = segno.make(text, error="m")
    rows = list(q.matrix_iter(scale=1, border=2))
    n = len(rows)
    r = []
    for y, row in enumerate(rows):
        x = 0
        while x < n:
            if not row[x]:
                x += 1
                continue
            w = 1
            while x + w < n and row[x + w]:
                w += 1
            r.append(f'<rect x="{x}" y="{y}" width="{w}" height="1"/>')
            x += w
    return f'<svg class="qr" viewBox="0 0 {n} {n}" role="img" aria-label="PayPay の受け取りQRコード"><rect width="{n}" height="{n}" fill="#fff"/><g fill="#14161B">{"".join(r)}</g></svg>'


_HEART = ["................", "................", "..####....####..", ".#oooo#..#oooo#.", "#oooooo##oooooo#", "#oooooooooooooo#", "#oooooooooooooo#", ".#oooooooooooo#.",
          "..#oooooooooo#..", "...#oooooooo#...", "....#oooooo#....", ".....#oooo#.....", "......#oo#......", ".......##.......", "................", "................"]

# 顔の画像が出ないとき（統合版の名前など）の代わりの顔（8×8 のドット絵）
_FACE = ("data:image/svg+xml," + "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 8 8' shape-rendering='crispEdges'%3E%3Crect width='8' height='8' fill='%233B4466'/%3E"
         "%3Crect y='0' width='8' height='2' fill='%23262C45'/%3E%3Crect x='1' y='3' width='2' height='1' fill='%23F2B544'/%3E%3Crect x='5' y='3' width='2' height='1' fill='%23F2B544'/%3E"
         "%3Crect x='3' y='5' width='2' height='1' fill='%23262C45'/%3E%3C/svg%3E")


def _face(mcid, size=64):
    m = _html.escape(mcid, quote=True)
    src = f"https://mc-heads.net/avatar/{m}/{size}" if not mcid.startswith(".") else _FACE
    return f'<img class="face" src="{src}" alt="" width="{size}" height="{size}" loading="lazy" decoding="async" onerror="this.onerror=null;this.src=&quot;{_FACE}&quot;">'


def _wall():
    if not SUPPORTERS:
        ghosts = "".join('<li class="sup ghost" aria-hidden="true"><span class="face"></span><b class="dot">？？？</b><small>&nbsp;</small></li>' for _ in range(6))
        return f'''<div class="wall-empty">
      <ul class="wall">{ghosts}</ul>
      <p class="wall-msg"><b>あなたの灯が、最初のひとつになります。</b>まだ、この壁にはだれもいません。</p>
    </div>'''
    items = ""
    for s in SUPPORTERS:
        mcid = str(s.get("mcid", "")).strip()
        if not mcid:
            continue
        since = str(s.get("since", ""))[:7].replace("-", ".")
        items += f'<li class="sup">{_face(mcid)}<b class="dot">{_html.escape(mcid)}</b><small>{since} から</small></li>'
    return f'<ul class="wall">{items}</ul>'


def _pay_panel():
    ready = bool(PAYPAY_LINK or PAYPAY_ID)
    if not ready:
        return '''<div class="pay soon">
        <div class="pay-qr"><span class="qr-ph" aria-hidden="true"></span></div>
        <div class="pay-body">
          <p class="pay-k dot">PayPay</p>
          <h3 class="disp">ただいま準備中です</h3>
          <p class="mu">受け取りの用意ができしだい、ここにボタンとQRコードが出ます。Discord でもお知らせします。</p>
          <span class="pbtn paypay is-off" aria-disabled="true">準備中</span>
        </div>
      </div>'''
    qr = _qr_svg(PAYPAY_LINK) if PAYPAY_LINK else ""
    btn = f'<a href="{_html.escape(PAYPAY_LINK, quote=True)}" class="pbtn paypay" target="_blank" rel="noopener">PayPay で送る</a>' if PAYPAY_LINK else ""
    idrow = f'''<div class="addr pay-id"><span class="addr-t"><small>PayPay ID（アプリの「送る」→「ID」で検索）</small><b>{_html.escape(PAYPAY_ID)}</b></span><button type="button" class="gbtn sm" data-copy="{_html.escape(PAYPAY_ID, quote=True)}">IDをコピー</button></div>''' if PAYPAY_ID else ""
    return f'''<div class="pay">
        <div class="pay-qr">{qr or '<span class="qr-ph" aria-hidden="true"></span>'}<small class="mu">{"スマホのカメラか PayPay で読みとる" if qr else ""}</small></div>
        <div class="pay-body">
          <p class="pay-k dot">PayPay</p>
          <h3 class="disp">PayPay で、ひとことと一緒に。</h3>
          <p class="mu">金額は自由です（500円から）。<b>メッセージ欄に、あなたの MCID（マインクラフトの名前）</b>を書いてください。統合版の人は、名前の前の「.」もそのまま。</p>
          <div class="btns">{btn}</div>
          {idrow}
        </div>
      </div>'''


support = f'''<div class="hero sp-hero">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div><div class="moon" aria-hidden="true"></div>
  <div class="wrap phead" id="content">
    <div class="sp-head">{pix(_HEART, "ch-ic big heart")}<div><p class="ch-big dot">SUPPORT</p><h1 class="disp h1-sub">灯原を、支える。</h1></div></div>
    <p class="lead">灯原は、運営がひとりで、自分のお金で動かしています。もし「この夜が続いてほしい」と思ってもらえたら、少しだけ手を貸してください。寄付はまったくの自由です。しなくても、遊び方は何ひとつ変わりません。</p>
    <div class="btns" style="margin-top:26px"><a href="#how" class="pbtn">PayPay で支える</a><a href="#wall" class="gbtn">支え手の壁を見る</a></div>
  </div>
</div>

<section class="stratum s-deep" id="thanks">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">お礼は、見た目だけ。</h2>
    <p class="lead">支えてくれた人には、ふたつの「ありがとう」を。どちらも強さには関わりません。アイテムも経験値も加護も、ほかの人と同じです。</p>
    <div class="perks">
      <div class="perk">
        <div class="tagscene" aria-hidden="true">
          <div class="nametag">Tomi <i>{sup_mark(2, 22)}</i></div>
          <div class="pc"><span class="pc-h"></span><span class="pc-b"></span><span class="pc-l"></span><span class="pc-lan"></span></div>
          <div class="ground"></div>
        </div>
        <div class="perk-body">
          
          <h3 class="disp h3">名前に、灯の印がつく</h3>
          <p class="mu">頭の上の名前、タブの一覧、チャットで、名前のうしろに段ごとの灯の印がつきます。称号は名前の前のまま、ずれません。</p>
          <div class="mock">
            <p class="mock-row tab"><span class="mk-l">タブ</span><span><s>[灯の大家]</s> Tomi {sup_mark(2, 16)}</span></p>
            <p class="mock-row chat"><span class="mk-l">チャット</span><span><s>[灯の大家]</s> &lt;Tomi {sup_mark(2, 16)}&gt; こんばんは、今夜も灯しにきた</span></p>
          </div>
        </div>
      </div>
      <div class="perk">
        <div class="wallscene" aria-hidden="true">
          <span class="ws"></span><span class="ws on"></span><span class="ws"></span><span class="ws on"></span><span class="ws"></span><span class="ws"></span><span class="ws on"></span><span class="ws"></span>
        </div>
        <div class="perk-body">
          
          <h3 class="disp h3">支え手の壁に、顔と名前が載る</h3>
          <p class="mu">このページのいちばん下の「支え手の壁」に、スキンの顔と MCID が並びます。載りたくなければ、ゲームの中で <span class="kbd">/akashi supporter hide</span> と打つだけ。名前の印はそのまま残ります。</p>
        </div>
      </div>
    </div>
    <p class="note cold"><b>買えるものは、ありません。</b>灯原では、お金で強くなることはできません。マインクラフトの利用規約（EULA）とガイドラインに沿って、お礼は見た目だけにしています。</p>
  </div>
</section>

<section class="stratum s-stone" id="how">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">支え方は、Discord で。</h2>
    <p class="lead">Discord の「はじめての方へ」→「支える」→「寄付する」から。<b>連携（<span class="kbd">/link</span>）した人だけ</b>使えます。</p>
    <ul class="vtiers">
      {"".join(f'<li style="--c:{c}">{sup_mark(i, 64, "vi supm")}<b class="disp">{n}</b><span class="dot">{y:,}円から</span><small>名前に{n}の印</small></li>' for i, (n, y, c, _) in enumerate(SUP_TIERS))}
    </ul>
    <p class="mu" style="margin-top:12px;font-size:15px">どの段も：支え手ロール・支え手の壁。<b>シーズンの終わりまで</b>（壁の名前はずっと残る）。</p>
    {steps([("phone", "#F29BB8", "PayPay で送金リンクを作る", "「送る」→ 金額 → リンクをコピー"), ("chat", "#8EA2FF", "Discord の「寄付する」に貼る", "MCID・金額・リンク"), ("heart", "#F2B544", "運営が受け取って、印がつく", "たいてい1日以内・DM でお知らせ")])}
    <div class="btns" style="margin-top:20px"><a href="{DISCORD}" class="pbtn dbtn" target="_blank" rel="noopener">{DISCORD_USE}Discord で支える</a></div>
  </div>
</section>

<section class="stratum s-dusk" id="wall">
  <div class="edge"></div>
  <div class="wrap">
    <div class="wall-h"><h2 class="disp h2">支え手の壁</h2><p class="wall-n"><b class="dot" id="live-wall-n">{len([s for s in SUPPORTERS if str(s.get("mcid", "")).strip()])}</b><span>人の灯が、この夜を照らしています</span></p></div>
    <p class="lead">灯原を支えてくれた人たちです。ここに並ぶ灯のひとつひとつが、サーバーの明日をつくっています。</p>
    <div id="live-wall" data-face="{_FACE}">{_wall()}</div>
    {_LIVE_JS}
  </div>
</section>

<section class="stratum s-rock" id="faq">
  <div class="edge"></div>
  <div class="wrap narrow">
    <h2 class="disp h2">よくある質問</h2>
    <div class="faq">
      <details><summary>いくらから送れますか？</summary><p>500円からです。上限はありません。金額で印が変わります（500円から灯の芽・1000円から灯明・3000円から大灯籠・5000円から常夜灯）。前に100円で支えてくれた人の印は、そのままです。</p></details>
      <details><summary>送金リンクは、だれかに見られませんか？</summary><p>リンクが届くのは、運営だけが見えるチャンネルです。運営が受け取ったら、リンクはそこからも消えます。</p></details>
      <details><summary>印はいつまでつきますか？</summary><p>寄付したシーズンの終わりまでです。印が外れても、支え手の壁の名前は残ります。</p></details>
      <details><summary>名前を変えたら、印は消えますか？</summary><p>消えません。一度入ったあとは、マインクラフトのアカウントでつながっているので、名前を変えてもそのままです。支え手の壁の名前も、次の更新で新しい名前になります。</p></details>
      <details><summary>統合版（スマホ・Switch など）でもつきますか？</summary><p>つきます。MCID は、名前の前の「.」も含めて書いてください。統合版の人は、支え手の壁ではスキンの代わりに灯原の顔が出ることがあります。</p></details>
      <details><summary>名前を出さずに支えたいです。</summary><p>できます。ゲームの中で <span class="kbd">/akashi supporter hide</span> と打つと、支え手の壁に載りません。Discord で知らせるときに「壁には載せないで」と書いてもらっても大丈夫です。</p></details>
      <details><summary>返金はできますか？</summary><p>寄付なので、お返しはできません。送る前に、金額をよく確かめてください。まちがえて送ったときは、Discord で運営に相談してください。</p></details>
      <details><summary>子どもでも送れますか？</summary><p>18歳より下の人は、かならずおうちの人に相談して、いいよと言ってもらってから送ってください。おうちの人の PayPay で送るときも同じです。</p></details>
      <details><summary>送ったお金は、何に使われますか？</summary><p>灯原を続けるための費用（サーバーの借り代・ドメイン・バックアップなど）に使います。</p></details>
    </div>
    <p class="mu legal-n">寄付は見返りを目的としない、任意のものです。お礼の名前の印と支え手の壁は、感謝のしるしとしてお渡しするもので、ゲームの中の有利さはありません。PayPay は PayPay株式会社の商標です。灯原は Mojang Studios・Microsoft とは関係ありません。</p>
  </div>
</section>
'''


notfound = f'''<div class="hero" style="min-height:70svh">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div><div class="moon" aria-hidden="true"></div>
  <div class="wrap phead" id="content">
    <p class="dot" style="color:var(--amber);font-size:20px">404　闇の中</p>
    <h1 class="disp h1-sub" style="margin-top:8px">ここには、灯りがありません。</h1>
    <p class="lead">お探しのページは見つかりませんでした。いちばん近い灯りは、こちらです。</p>
    <div class="btns" style="margin-top:28px"><a href="index.html" class="pbtn">トップへ戻る</a><a href="start.html" class="gbtn">入り方を見る</a></div>
  </div>
</div>'''


# ───────────────────────── ひとびと ─────────────────────────
_SCARF_NAME = ["琥珀", "桃", "空色", "若葉", "藤", "雪"]


def _appears(cid):
    out = []
    names = {"start.html": "はじめる", "guide.html": "遊び方", "events.html": "夜祭", "rules.html": "きまり", "support.html": "支える", "404.html": "迷子のページ", "commands.html": "コマンド", "wiki.html": "技 Wiki", "wiki-hiuo.html": "灯魚図鑑"}
    for f, r in RIDGE.items():
        if f in names and any(w == cid for w, *_ in r["cast"]):
            out.append((f, names[f]))
    for k, c in enumerate(CH):
        if _CH_WHO[c["id"]] == cid:
            out.append((f"guide-{c['id']}.html", f"第{k + 1}章 {c['t']}"))
    return out


def _pf(c):
    paths = "".join(f'<a href="wiki-{p["id"]}.html" style="--c:{_PCOL[i]}"><i>{p["k"]}</i>{p["name"]}</a>' for i, p in enumerate(HW["paths"]) if p["id"] in c["paths"])
    ap = "".join(f'<a href="{f}">{t}</a>' for f, t in _appears(c["id"])[:6])
    return f'''<article class="pf" id="{c["id"]}" style="--sc:{SCARF[c["k"] % 6]}">
      <div class="pf-st">{fig(c["id"], True)}</div>
      <div class="pf-b">
        <div class="pf-h"><h3>{c["n"]}</h3><span>{c["kj"]}　／　えりまき：{_SCARF_NAME[c["k"] % 6]}</span></div>
        <span class="pf-role">{c["role"]}</span>
        <p class="pf-q">{c["line"]}</p>
        <p class="pf-bio">{c["bio"]}</p>
        <dl class="pf-dl"><div><dt>好きなもの</dt><dd>{c["like"]}</dd></div><div><dt>得意な道</dt><dd>{paths}</dd></div><div><dt>出てくるところ</dt><dd>{ap}</dd></div></dl>
      </div>
    </article>'''


characters = sub_hero("characters.html", "灯原の、ひとびと。", "予告編に出てくる6人の旅人と、灯りを喰う影。このサイトのあちこちで、案内をしてくれます。",
                      [("cast", "6人の旅人"), ("foe", "灯喰いと夜の敵"), ("about", "この人たちのこと")]) + f'''
<section class="stratum tex s-soil" id="cast">
  <div class="wrap">
    <p class="depth">6人</p>
    <h2 class="disp h2">えりまきの色で、見分ける。</h2>
    <p class="lead">6人とも、同じフードのマントを着ています。ちがうのは、えりまきと、マントの色。名前はみんな、ふた文字です。</p>
    <div class="lineup" aria-hidden="true">{"".join(fig(c["id"], True) for c in CAST)}</div>
    {"".join(_pf(c) for c in CAST)}
  </div>
</section>

<section class="stratum s-blood" id="foe">
  <div class="edge"></div>
  <div class="wrap">
    <p class="depth">闇の中</p>
    <h2 class="disp h2">灯りを、喰うもの。</h2>
    <p class="lead">6人が守っているのは、灯りです。灯りを狙うものと、闇から見ているもの。</p>
    <article class="pf foe" id="higui">
      <div class="pf-st">{eater()}</div>
      <div class="pf-b">
        <div class="pf-h"><h3>灯喰い</h3><span>ひぐい　／　すみれ色の目</span></div>
        <span class="pf-role">灯籠を狙う、ただひとつの敵</span>
        <p class="pf-q">（なにも言わない）</p>
        <p class="pf-bio">黒い体に、白い面。夜になると、光の道のいちばん少ない「端」の灯籠へまっすぐ向かい、喰いはじめます。人には目もくれません。喰われた灯籠は青い冷たい火になり、守りも光の道も途切れます。倒せばかけらを落とし、夜明けには、つながっている灯籠へ火が戻ります。</p>
        <dl class="pf-dl"><div><dt>くわしく</dt><dd><a href="guide-higui.html">第3章 灯喰い</a></dd></div><div><dt>守りかた</dt><dd><a href="guide-lantern.html">灯籠どうしを、つなぐ</a></dd></div></dl>
      </div>
    </article>
    <article class="pf foe" id="reds" style="--sc:#FF3B30">
      <div class="pf-st" style="background:linear-gradient(180deg,#020205,#0B0710 80%)">{reds("pf-reds")}{reds("pf-reds")}</div>
      <div class="pf-b">
        <div class="pf-h"><h3>闇の目</h3><span>夜の敵　／　赤い目</span></div>
        <span class="pf-role" style="color:#fff">灯りの外にいるもの</span>
        <p class="pf-q">灯りの外へ出たら、見られている。</p>
        <p class="pf-bio">24分の夜に湧く敵たち。体力は2.5倍、攻撃は2倍で、夜を重ねるほど強くなります。灯りの中には入れず、中にいる人を狙えません。7夜に一度の朱月の夜には、さらに強く、群れと精鋭がふえます。</p>
        <dl class="pf-dl"><div><dt>くわしく</dt><dd><a href="guide-night.html">第2章 長い夜</a></dd></div></dl>
      </div>
    </article>
  </div>
</section>

<section class="stratum s-rock" id="about">
  <div class="edge"></div>
  <div class="wrap narrow">
    <p class="depth">このページについて</p>
    <h2 class="disp h2">ゲームの中では、あなたが旅人。</h2>
    <p class="lead">6人は、予告編とこのサイトの案内役です。サーバーの中に、この6人が人物として出てくることはありません。灯原で灯籠を置き、夜を越えるのは、あなたです。</p>
    <div class="btns" style="margin-top:28px"><a href="start.html" class="pbtn">旅人になる（入り方）</a><a href="index.html#film" class="gbtn">予告編を見る</a></div>
  </div>
</section>
'''

# ───────────────────────── コマンド ─────────────────────────
def _cmd_rows(rows):
    out = ""
    for r in rows:
        _CMD_N[0] += 1
        c, a, d = r[0], r[1], r[2]
        need = f'<span class="need" title="この道の技を覚えると使えます">{r[3]}の技</span>' if len(r) > 3 else ""
        q = _E(c + " " + a + " " + _re0.sub("<[^>]+>", "", d))
        out += f'<div class="cr" id="k{_CMD_N[0]}" data-q="{q}"><code>{_E(c)}{" <i>" + _E(a) + "</i>" if a else ""}</code><span>{d}{need}</span></div>'
    return out


commands = sub_hero("commands.html", "コマンド一覧", "ふだんはメニューを押すだけで遊べます。直接打ちたい人のための、すべてのコマンドです。",
                    [(f"c{i}", g[2]) for i, g in enumerate(_CMDS)]) + f'''
<section class="stratum s-deep" id="cmds">
  <div class="wrap">
    {say_box("hino", "迷ったら <span class=\"kbd\">/menu</span>。統合版なら、押しやすいメニューが出るよ。")}
    <div class="finder">
      <label class="find"><span class="sr">コマンドを探す</span><input type="search" id="cq" placeholder="コマンド・できることで探す（例：灯渡り、色、番付）" autocomplete="off"><kbd class="dot">/</kbd></label>
      <p class="find-n mu" aria-live="polite"><b class="dot" id="cn">{sum(len(g[5]) for g in _CMDS)}</b> のコマンド <button type="button" class="clear" id="cclear" hidden>探すのをやめる</button></p>
      <div id="cl">{"".join(f'''<div class="cmdg" id="c{i}"><div class="cmdg-h" style="--c:{g[1]}"><span class="k">{g[0]}</span><h2 class="disp">{g[2]}</h2><p>{g[4]}</p></div>{_cmd_rows(g[5])}</div>''' for i, g in enumerate(_CMDS))}</div>
      <p class="wk-empty" id="cempty" hidden>見つかりませんでした。ことばを短くしてみてください。</p>
    </div>
    <p class="note" style="margin-top:44px"><b>統合版（スマホ・Switch など）の人へ。</b>コマンドを打たなくても、<span class="kbd">/tomoshibi</span>・<span class="kbd">/sato</span>・<span class="kbd">/akashi</span>・<span class="kbd">/waza</span> で押しやすい専用のメニューが開きます。</p>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''
commands = commands.replace('<div class="wrap phead" id="content">', '<div class="wrap phead" id="content">\n    ' + _wiki_switch("cmd"), 1)


# ───────────────────────── ことばの辞典 ─────────────────────────
# (印, 色, 見出し, ひとこと, [(ことば, 読み, 説明, くわしいページ)])
_WORDS = [
    ("灯", "#F2B544", "灯りと夜", "灯原のいちばん大事なしくみ。", [
        ("灯籠", "とうろう", "置いたまわりだけを夜の敵から守る、灯原の灯り。ふつうのランタンは飾りで、守りません。", "guide-lantern.html"),
        ("光の道", "ひかりのみち", "16ブロック以内の灯籠どうしが、自動でつながったもの。だれの灯籠ともつながります。", "guide-lantern.html"),
        ("格（二ノ灯〜四ノ灯）", "かく", "光の道の灯籠の数で上がる段。5・15・40基で上がり、守りが広くなります。", "guide-lantern.html"),
        ("細る灯", "ほそるひ", "7日だれも灯りの中に入らない光の道は、消えていきます。使わない灯籠で埋めつくさないためのきまり。", "guide-lantern.html"),
        ("長い夜", "ながいよる", "昼は4分、夜は24分。夜を重ねるほど敵が強くなります。ベッドで夜は飛ばせません。", "guide-night.html"),
        ("朱月", "あかつき", "7夜に一度の、とくに敵が強い夜。", "guide-night.html"),
        ("種火", "たねび", "夜、灯りの外にだけ現れる火。人から人へ手渡して、名残の地まで運びます。/tanebi", "wiki-guide-night.html#tanebi"),
        ("灯喰い", "ひぐい", "灯籠だけを狙ってくる敵。守りの中まで入ってきます。火は夜明けに戻ります。", "guide-higui.html"),
        ("灯渡り", "ひわたり", "名前をつけた灯籠どうしを、3秒で行き来すること。", "guide-more.html"),
        ("十夜・三十夜・百夜の灯籠", "とおや・さんじゅうや・ひゃくやのとうろう", "灯ったまま夜を越して育った灯籠。喰われにくく、長く灯ります。/tomoshibi mine", "wiki-guide-lantern.html#lantern-part-5"),
        ("大釜", "おおがま", "火の上の水入り大釜。薬は27本、効果のついた矢は64本まで、まとめて作れます。/ookama", "wiki-guide-more.html#ookama"),
        ("資源ワールド", "しげんわーるど", "ブロックを集めるための、敵のいない土地。毎週月曜の朝5時に新しい土地に変わります。/shigen", "wiki-guide-more.html#shigen"),
        ("季節の催し・合言葉", "きせつのもよおし・あいことば", "正月などの節目の演出と贈り物。お知らせの合言葉は /aikotoba で。", "wiki-guide-more.html#kisetsu"),
    ]),
    ("育", "#6FD39A", "育てるもの", "遊ぶほど、少しずつ強くなる。", [
        ("加護", "かご", "灯りの中でだけ働く力。8つあり、加護のかけらで解放します。", "guide-buff.html"),
        ("加護のかけら", "かごのかけら", "夜の敵が落とす、加護を解放する材料。", "guide-buff.html"),
        ("道", "みち", "技の系統。採掘・釣り・旅など10の道があり、遊んだぶんだけその道の Lv が上がります。", "guide-hiwaza.html"),
        ("技", "わざ", "道ごとに覚える力。全部で130。", "wiki.html"),
        ("技の種", "わざのたね", "道の Lv が1上がるごとに1つ。技を覚えるのに使います。", "guide-hiwaza.html"),
        ("極み・極意・真髄", "きわみ・ごくい・しんずい", "道を Lv の上まで育てたあとに続く、さらに先の育ち方。", "guide-hiwaza.html"),
        ("紋", "もん", "紋書を引いて道具に刻む、ふつうの付呪にはない力。180種。", "himon.html"),
        ("紋のかけら", "もんのかけら", "紋書をほどくと手に入る。紋の図鑑にある紋を写すのに使います。", "himon.html"),
        ("実績・位・称号", "じっせき・くらい・しょうごう", "この世界で過ごしたことが実績になり、点がたまると位が上がり、名前に称号をつけられます。", "akashi.html"),
        ("月の実績", "つきのじっせき", "毎月1日にかわる、みんな同じ6つの目当て。その月に増えた分で数え、6つそろえるとその月の称号。/akashi tsuki", "akashi.html#week"),
        ("飾り棚", "かざりだな", "自慢の実績を飾る棚。はじめ3つ、位でふえて5つまで。しゃがんで人を右クリックすると見られる。", "akashi.html#week"),
        ("証の殿堂", "あかしのでんどう", "実績の番付・一番乗り・珍しい実績。サーバーからサイトへ自動で届く。", "akashi.html#hall"),
    ]),
    ("銭", "#F0C35A", "お金と材料", "お金は灯銭だけ。ほかは「材料」です。", [
        ("灯銭", "ともしぜに", "灯原のお金。今日の務め・日課・週課などでもらえ、人との売り買いや見た目の品に使います。サーバーは品を売り買いしません。", "guide-ichiba.html"),
        ("鱗", "うろこ", "魚からとれる、釣り道具と餌の材料。お金ではありません。", "guide-fish.html"),
        ("鱗とり場", "うろことりば", "釣った魚を鱗か灯銭にする場所。同じ魚を続けて売ると、値が少しずつ下がります。", "guide-fish.html"),
        ("コイン", "こいん", "カジノの中だけで使う遊び用のコイン。灯銭には換えられません。", "guide-casino.html"),
        ("札", "ふだ", "市場に出す「売ります・ほしい・頼み」のはり紙。", "guide-ichiba.html"),
        ("催し", "もよおし", "プレイヤーが開く集まり。日時と賞品を決めて開き、人を呼ぶ。賞品と参加費は市場があずかる。/moyo", "guide-moyooshi.html"),
        ("店", "みせ", "建てた部屋で開く、自分の店。9種類。売り買いはその部屋の中だけ。一覧から道案内も。/mise", "guide-mise.html"),
        ("深い傷", "ふかいきず", "灯りの外で大きな傷を受けるとつく。体力が6割までしか戻らない。薬屋・温泉・灯りの中で休むと治る。", "guide-mise.html"),
        ("弱り", "よわり", "深い傷のまま倒れるとつく。宿に泊まるか温泉につかると消える。", "guide-mise.html"),
        ("受け取り箱", "うけとりばこ", "ごほうびや売れた品が届く箱。メニューのいちばん左。", "guide-ichiba.html"),
    ]),
    ("里", "#E9824A", "仲間と暮らし", "ひとりでも遊べて、仲間がいるともっと楽しい。", [
        ("里", "さと", "3人で開く、仲間の土地。灯りで土地を広げ、集落から都へ育てます。", "guide-sato.html"),
        ("灯運び", "ひはこび", "野に灯った「名のある火」を、歩いて里灯まで運ぶ遊び。だれでも手伝えます。", "wiki-hihakobi.html"),
        ("灯の社", "ひのやしろ", "灯運びで集めた火をまつる所。灯した火が、里の土地の中の民に小さな恵みをくれます。", "wiki-hihakobi.html#yashiro"),
        ("火勢", "かせい", "灯運びの火の元気（0〜100）。灯籠の灯りや店のそばでもどり、走ると減ります。", "wiki-hihakobi.html#might"),
        ("夜襲", "よしゅう", "朱月の夜、灯喰いと夜の敵の群れが里を襲う（3波）。民が土地にいるときだけ来る。群れの6割以上を倒すと守りきり、里の力と灯銭。", "satos.html"),
        ("助太刀", "すけだち", "ほかの里の夜襲を手伝うこと。/sato sukedachi 里の名前。街道でつないだ里の民と、民のフレンドはすぐ渡れる。", "satos.html"),
        ("里祭", "さとまつり", "町より上の里が、月に1回、夜祭を呼んで開く祭り。里灯の上に花火が上がる。", "satos.html"),
        ("里の番付", "さとのばんづけ", "週ごとの里どうしの番付。月にいちばんの里の民は称号「灯の里」。", "satos.html"),
        ("庵", "いおり", "ひとりでも、組の仲間とでも開ける、小さな里の芽。組の画面の「拠点を持つ」から。礎はいらない。民が3人になったら「里開き」へ進めます。", "satos.html"),
        ("里の灯銭箱", "さとのともしぜにばこ", "民が灯銭を入れておく箱。蔵の品が足りない週は、ここから里の維持費を払います。", "guide-sato.html"),
        ("光の柱", "ひかりのはしら", "里灯の上に立つ光。格が上がるほど高くなり、夜に遠くから里が分かります。", "guide-sato.html"),
        ("職", "しょく", "里で選ぶ5つの仕事。働くほど見習いから棟梁へ上がります。", "guide-shoku.html"),
        ("依頼", "いらい", "里に足りないものが届く、職の仕事。", "guide-shoku.html"),
        ("フレンド・組", "ふれんど・くみ", "仲よくなった人とのつながり（フレンド・/friend）と、いっしょに動く仲間（組・12人まで・/nakama）。里とは別のしくみ。", "guide-musubi.html"),
        ("灯し星", "ともしぼし", "会った人に1日1回贈れる小さな星。何とも交換できない。たくさん持っている人は、たくさんの人と会った人。", "guide-musubi.html"),
        ("ことほぎ", "ことほぎ", "同じ人に灯し星を10こ贈るごとに1つ贈れる、いいことが起きそうな言葉。", "guide-musubi.html"),
        ("里のチャット", "さとのチャット", "/sato c で、これからのチャットがずっと里の民だけに届く。もう一度でもどる。「!」で始めるとみんなへ。", "commands.html"),
        ("配信中モード", "はいしんちゅう", "配信や録画のとき、座標を伏せ、知らない人の誘いを止める。メニューの「表示と音」か /nakama haishin。", "commands.html"),
        ("棟梁", "とうりょう", "職のいちばん上の位。「棟梁の試し」に合格するとなれ、「棟梁の務め」が使える。", "guide-shoku.html"),
        ("運び手", "はこびて", "職のひとつ。里の外から建材と珍しい品を運び、街道を結ぶ。ほかの里の荷・どの夜襲の助太刀にも渡れる。", "guide-shoku.html"),
        ("鍵", "かぎ", "チェストやドアは置くと自動で鍵がかかり、持ち主と許した人だけが使えます。", "commands.html"),
        ("落とし物", "おとしもの", "灯りの外で倒れたときの持ち物を預かるしくみ。倒れた場所でなら無料で受け取れます。", "commands.html"),
        ("ブロック倉庫", "ぶろっくそうこ", "同じブロックは1山だけ持ち歩き、のこりは自分だけの倉庫へ。置けば手に補充されます。", "commands.html"),
    ]),
    ("祭", "#D98CFF", "遊びの場", "どれも、専用の会場へ飛んで遊びます。", [
        ("夜祭", "よまつり", "毎週の決まった時刻に、人数がそろうと始まるみんなの遊び。祭の町で3つ続けて遊び、合計の点で順位を決める。", "events.html"),
        ("ボス", "ぼす", "章ごとのボスを順に倒していく、強い敵との戦い。技はかならず予告されます。", "guide-boss.html"),
        ("カジノ", "かじの", "スロット・大輪・灯魚レース・遊技卓の7つの遊び。台を右クリックするだけで遊べます。", "guide-casino.html"),
        ("遊技卓", "ゆうぎたく", "カジノの緑の台。宝箱・けずり札・灯喰い探し・灯籠あげ・塔のぼり・玉おとし・大小を、ひとりずつの画面で（何人でも同時に）。/casino asobi", "guide-casino.html"),
        ("はじめの道", "はじめのみち", "来たばかりの人のための5つの段。終えると、ふだんの遊びが週の点になります。", "commands.html"),
        ("週の点・腕比べ", "しゅうのてん・うでくらべ", "ふだんの遊びでたまる週ごとの点と、週に1つの腕比べ。", "commands.html"),
        ("相談所", "そうだんじょ", "困ったときに運営と直接話せる場所。ゲームでは /ticket。", "rules.html"),
        ("灯し直し", "ともしなおし", "やり込んだ人の転生。育てた技・図鑑・ボス・加護を熾にかえる。実績・灯籠・里・灯銭は残ります。", "guide-naoshi.html"),
        ("熾", "おき", "灯し直しでもらえる、灯宝を手に入れるためのもの。灯銭には換えられません。", "guide-naoshi.html"),
        ("灯宝", "ひだから", "熾で手に入れる、本人だけの強い道具。6つ（夜断ち・灯衣・千手・携え灯・渡り羅針・夜翔け）。", "guide-naoshi.html"),
        ("◈（名前の印）", "ひしがた", "灯し直した人の印。2回目からは回数がつきます（◈2）。", "guide-naoshi.html"),
        ("はじめの支度", "はじめのしたく", "はじめて来たときに、遊び方・好きなこと・やりたいことを3つ選ぶ。今日の務めやおすすめが、あなたに合わせて変わります。メニューの「表示と音」から、いつでも選びなおせます。", "start.html#first"),
        ("初（名前の印）", "はつ", "来たばかりの人の名前の前につく印。遊んだ時間が5時間をこえると消えます。見かけたら、声をかけてあげてください。", "start.html#first"),
        ("灯しるべ（メニュー）", "ひしるべ", "全部の画面へつながるメニュー。/menu か、メニューの品を右クリック。", "commands.html"),
        ("みんなの知らせ", "みんなのしらせ", "ほかの人の出来事のチャット。メニューの「表示と音」か /hud news less で「少なめ」にすると、だれでも加われることと、灯原ではじめての出来事だけになります。", "commands.html"),
    ]),
]


def _word_rows(rows, gi):
    out = ""
    for k, (w, yomi, d, u) in enumerate(rows):
        q = _E(w + " " + yomi + " " + d)
        out += f'<div class="cr" id="w{gi}-{k}" data-q="{q}"><code>{_E(w)} <i>{_E(yomi)}</i></code><span>{d} <a href="{u}">くわしく</a></span></div>'
    return out


_PN_TAG = {"新": ("新しく", "pt-new"), "改": ("変えた", "pt-chg"), "直": ("直した", "pt-fix")}


def _pm_items(items):
    return "".join(f'<li class="{_PN_TAG[t][1]}"><span class="pt-k">{_PN_TAG[t][0]}</span><span>{_E(i)}</span></li>' for t, i in items)


def _patch_mega(x):
    """超大型の更新（"mega": true）：大きな見出し・数・目次・機能ごとの区切り（灯原の絵つき）。"""
    ic = lambda n, c="": f'<img class="pm-ic{c}" src="assets/patch/{n}.png" alt="" width="32" height="32" loading="lazy">'
    stats = "".join(f'<li><b class="dot">{_E(n)}</b><span>{_E(t)}</span></li>' for n, t in x.get("stats", []))
    toc = "".join(f'<a href="#pm-{s["id"]}" style="--c:{s["color"]}">{ic(s["icon"])}<span>{_E(s["name"])}</span></a>' for s in x["sections"])
    secs = []
    for s in x["sections"]:
        hl = "".join(f'<div class="pm-hl">{ic(n)}<div><b>{_E(t)}</b><p>{_E(d)}</p></div></div>' for n, t, d in s.get("hl", []))
        lead = f'<p class="pm-lead">{_E(s["lead"])}</p>' if s.get("lead") else ""
        link = f'<a class="pm-go" href="{s["link"][0]}">{_E(s["link"][1])} →</a>' if s.get("link") else ""
        secs.append(f'''<section class="pm-s{"" if hl else " pm-s-small"}" id="pm-{s["id"]}" style="--c:{s["color"]}"><header class="pm-sh"><span class="pm-sic">{ic(s["icon"])}</span><div><span class="pm-name dot">{_E(s["name"])}</span><h3 class="disp">{_E(s["title"])}</h3></div></header>
{lead}{f'<div class="pm-hls">{hl}</div>' if hl else ""}<ul class="pt-l pm-l">{_pm_items(s["items"])}</ul>{link}</section>''')
    return f'''<article class="pt big pm" id="v{_E(x["ver"])}"><div class="pm-hero"><p class="pm-badge dot">超大型アップデート</p><div class="pm-top"><b class="dot pm-v">{_E(x["ver"])}</b><div><h2 class="disp">{_E(x["title"])}</h2><time class="dot">{_E(x["date"])}</time></div></div>
<p class="pm-lead0">{_E(x["lead"])}</p><ul class="pm-stats">{stats}</ul><nav class="pm-toc" aria-label="この更新の中身">{toc}</nav></div>
{"".join(secs)}</article>'''


def _pn_count(x):
    """版の中の 新・改・直 の数（大きな更新は節の中も数える）。"""
    items = list(x.get("items", []))
    for sec in x.get("sections", []):
        items += sec.get("items", [])
    return {t: sum(1 for k, _ in items if k == t) for t in _PN_TAG}


def _pn_tally(x):
    c = _pn_count(x)
    return "".join(f'<span class="{_PN_TAG[t][1]}"><i></i>{n}</span>' for t, n in c.items() if n)


def _pn_body(x):
    """版の中身（目印の行）。大きな更新は節ごとの作り。"""
    if x.get("mega"):
        return _patch_mega(x).replace(f' id="v{_E(x["ver"])}"', "", 1)
    lead = f'<p class="pt-lead">{_E(x["lead"])}</p>' if x.get("lead") else ""
    secs = "".join(f'<h3 class="pn-h">{_E(s["name"])}</h3><ul class="pt-l">{_pm_items(s["items"])}</ul>'
                   + (f'<p class="pn-go"><a href="{s["link"][0]}">{_E(s["link"][1])} →</a></p>' if s.get("link") else "") for s in x.get("sections", []))
    return lead + (f'<ul class="pt-l">{_pm_items(x["items"])}</ul>' if x.get("items") else "") + secs


def _pn_major(v):
    return v.split(".")[0] + ".x"


def _patch_body():
    """パッチノート：左に版の柱、右に版。いちばん新しい版は開いたまま、ほかはたたむ。"""
    rail, rows, jump = [], [], []
    major = None
    for k, x in enumerate(PATCHES):
        v = _E(x["ver"])
        if _pn_major(x["ver"]) != major:
            major = _pn_major(x["ver"])
            rail.append(f'<li class="pn-g dot">{major}</li>')
        rail.append(f'<li><a href="#v{v}"{" class=\"big\"" if x.get("big") else ""}><b class="dot">{v}</b><span class="nw">{_E(x["title"])}</span></a></li>')
        jump.append(f'<option value="v{v}">{v}　{_E(x["title"])}</option>')
        head = f'''<b class="dot pn-v">{v}</b><span class="pn-t"><strong>{_E(x["title"])}</strong><time class="dot">{_E(x["date"])}</time></span><span class="pn-n">{_pn_tally(x)}</span>'''
        cls = "pn-v-big" if x.get("big") else ""
        if k == 0:
            rows.append(f'''<article class="pn-item pn-now {cls}" id="v{v}"><p class="pn-new dot">いちばん新しい版</p>{"" if x.get("mega") else f'<header class="pn-sum">{head}</header>'}<div class="pn-in">{_pn_body(x)}</div></article>''')
        else:
            rows.append(f'''<details class="pn-item {cls}" id="v{v}"><summary class="pn-sum">{head}<i class="pn-chev" aria-hidden="true"></i></summary><div class="pn-in">{_pn_body(x)}</div></details>''')
    chips = "".join(f'<button type="button" class="{c}" data-f="{c}" aria-pressed="false"><i></i>{t}</button>' for t, c in _PN_TAG.values())
    return f'''<link rel="stylesheet" href="assets/patch.css?v={_PN_V}">
<div class="pn-page"><section class="pn-sec"><div class="wrap pn-grid">
  <aside class="pn-rail" aria-label="版の一覧"><p class="pn-rail-h dot">VERSIONS</p><ol>{"".join(rail)}</ol></aside>
  <div class="pn-main" data-f="">
    <div class="pn-bar">
      <div class="pn-chips" role="group" aria-label="しぼりこみ"><button type="button" data-f="" aria-pressed="true">すべて</button>{chips}</div>
      <label class="pn-jump"><span class="sr">版へ飛ぶ</span><select>{"".join(jump)}</select></label>
      <button type="button" class="pn-all" data-open="0">すべて開く</button>
    </div>
    {"".join(rows)}
    <p class="pn-foot">大きな更新は 2.0・1.x、手直しは 1.x.y。サイトの更新は Discord の「更新のお知らせ」にも届きます。</p>
  </div>
</div></section></div>
<script src="assets/patch.js?v={_PN_V}" defer></script>'''


_PN_V = _guide_version("patch.css", "patch.js")


def patch_page():
    return _hb_hero("PATCH NOTES", "パッチノート", "灯原の新しいこと・変えたこと・直したこと。新しい順です。") + _patch_body()


def _hb_patch():
    """広場に置く、パッチノートの小さな節（新しい3つ）。"""
    rows = "".join(f'''<li><a href="patch.html#v{_E(x["ver"])}"><b class="dot">{_E(x["ver"])}</b><span class="hb-pn-t">{_E(x["title"])}</span><span class="hb-pn-n">{_pn_tally(x)}</span><time class="dot">{_E(x["date"])}</time></a></li>''' for x in PATCHES[:3])
    return f'''<section class="hb-sec" id="pn"><div class="wrap">
    <header class="hb-ph"><p class="hb-kicker dot">パッチノート</p><h2 class="disp">最近の更新</h2>
      <p>灯原の新しいこと・変えたこと・直したこと。</p></header>
    <ol class="hb-pn">{rows}</ol>
    <a class="hb-pn-all" href="patch.html">すべてのパッチノート</a>
  </div></section>'''

words = sub_hero("words.html", "ことばの辞典", "灯原だけのことばを、ひとことで。分からないことばがあったら、ここで探してください。",
                 [(f"c{i}", g[2]) for i, g in enumerate(_WORDS)]) + f'''
<section class="stratum s-deep" id="words">
  <div class="wrap">
    <div class="finder">
      <label class="find"><span class="sr">ことばを探す</span><input type="search" id="cq" placeholder="ことば・読みで探す（例：うろこ、かけら、格）" autocomplete="off"><kbd class="dot">/</kbd></label>
      <p class="find-n mu" aria-live="polite"><b class="dot" id="cn">{sum(len(g[4]) for g in _WORDS)}</b> のことば <button type="button" class="clear" id="cclear" hidden>探すのをやめる</button></p>
      <div id="cl">{"".join(f'''<div class="cmdg" id="c{i}"><div class="cmdg-h" style="--c:{g[1]}"><span class="k">{g[0]}</span><h2 class="disp">{g[2]}</h2><p>{g[3]}</p></div>{_word_rows(g[4], i)}</div>''' for i, g in enumerate(_WORDS))}</div>
      <p class="wk-empty" id="cempty" hidden>見つかりませんでした。ことばを短くしてみてください。</p>
    </div>
  </div>
</section>
<script src="assets/wiki.js" defer></script>'''


# ───────────────────────── 里の一覧（サーバーが自動で書きかえる data/live/satos.json） ─────────────────────────
def _satos_static():
    p = pathlib.Path(__file__).parent / "data" / "live" / "satos.json"
    try:
        d = _json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        d = {"satos": []}
    return d


_SATOS = _satos_static()
satos_page = sub_hero("satos.html", "里の一覧", "里の暮らしと歩みを見てみよう。行き方はゲーム内の「里を探す」から。",
                      [("rank", "里の番付"), ("list", "里"), ("chronicle", "灯原の年代記")]) + f'''
<section class="stratum s-stone" id="rank">
  <div class="wrap narrow">
    <h2 class="disp h2">里の番付（先週）</h2>
    <p class="mu">月間1位の里の民には、称号「灯の里」が贈られます。</p>
    <details class="sato-score"><summary>点の計算方法</summary>
      <dl><dt>里の力</dt><dd>伸びた分</dd><dt>夜襲を守りきる</dt><dd>300点</dd>
        <dt>助太刀</dt><dd>150点</dd><dt>ほかの里へ運んだ荷</dt><dd>荷の1/4</dd><dt>建物</dt><dd>50点</dd></dl>
    </details>
    <ol class="sato-rank" id="sato-rank"><li class="mu">週が変わると、ここに出ます。</li></ol>
    <p class="mu" id="sato-monthtop"></p>
  </div>
</section>
<section class="stratum s-deep" id="list">
  <div class="wrap">
    <p class="find-n mu" id="sato-meta">{len(_SATOS.get("satos", []))} の里</p>
    <div class="sato-grid" id="sato-grid"><p class="mu">読みこんでいます…</p></div>
    <p class="note" style="margin-top:32px"><b>里に入りたいときは。</b>ゲームで <span class="kbd">/sato</span> →「里を探す」。ひとりなら「庵（いおり）を開く」、仲間となら組の画面の「拠点を持つ」から始められます。</p>
  </div>
</section>
<section class="stratum s-dusk" id="chronicle">
  <div class="edge"></div>
  <div class="wrap narrow">
    <h2 class="disp h2">灯原の年代記</h2>
    <ul class="chron" id="world-chron"></ul>
  </div>
</section>
{_LIVE_JS}'''


# ───────────────────── 遊び方を選ぶ（みんなで・身内で・ひとりで） ─────────────────────
_K = lambda c: f'<span class="kbd">{c}</span>'

_PS = [
    {"id": "all", "who": "momo", "c": "#F29BB8", "t": "みんなで", "sub": "知らない人とも、広く",
     "lead": "人の光の道につなぐほど楽になる世界です。話しかけなくても、だれかの光の道のそばに置けば、もういっしょに遊んでいます。",
     "steps": [
         ("最初の広場のまわりで始める", "広場のまわりは、灯喰いに狙われません。"),
         ("だれかの光の道の16ブロック以内に置く", "光の道はだれの灯籠とでもつながり、5基で「二ノ灯」、15基で「三ノ灯」に上がります。"),
         ("名前つき灯籠で行き来する", "二ノ灯になれば、名前のついた灯籠へ3秒で移動できます。"),
         ("土曜21時の夜祭に出る", "何もしなければ参加です。ゲームは毎週かわります。待てないときは <span class=\"kbd\">/yomatsuri visit</span> で会場を見学できます。"),
         ("友達を呼ぶ", "招待1人で「白銀」、3人で「藤」、5人で「曙」の色がもらえます。"),
     ],
     "cmds": [("/tomoshibi list", "行ける名前つき灯籠"), ("/tomoshibi go 名前", "名前つき灯籠へ移動"), ("/yomatsuri", "次の夜祭"), ("/tomoshibi invite", "招待コード")],
     "note": "人の建物には手を出さないでください。灯籠は守られていますが、建物は守られていません。"},
    {"id": "crew", "who": "waka", "c": "#8BD18F", "t": "身内で", "sub": "友達や家族と、自分たちの場所を",
     "lead": "友達や家族と、ひとつの拠点を育てる遊び方です。Java版と統合版がまざっていても、同じ世界に入れます。",
     "steps": [
         ("全員が同じアドレスで入る", f"{_K(ADDR)}。統合版はポートを {_K('5156')} に。"),
         ("呼んだ人の招待コードを入れる", f"入ってから7日以内に {_K('/tomoshibi code コード')}。"),
         ("おたがいを「仲間」にする", f"{_K('/tomoshibi trust 名前')}。仲間は、あなたの灯籠に名前をつけたり、取り除いたりできます。"),
         ("拠点をひとつの灯籠のつながりにする", "16ブロック以内に置けばつながります。みんなで置けば、すぐ二ノ灯です。"),
         ("集合場所の名前つき灯籠をつくる", f"{_K('/tomoshibi name 集合')} で名前をつければ、全員 {_K('/tomoshibi go 集合')} で集まれます。"),
     ],
     "cmds": [("/tomoshibi trust 名前", "仲間にする・外す"), ("/tomoshibi name 名前", "名前つき灯籠にする"), ("/tomoshibi home", "帰る場所へ"), ("/tomoshibi color 色", "灯りの色")],
     "note": "「仲間」は灯籠を取り除ける権利です。本当に信頼できる人だけにしてください。ほかの人とつなげたくなければ、人の光の道から16ブロック以上離れて建てます。"},
    {"id": "solo", "who": "sora", "c": "#8FC3E8", "t": "ひとりで", "sub": "自分のペースで、黙々と",
     "lead": "ひとりでも、最後まで遊べます。小さな拠点は守られていて、技と図鑑と実績は自分のペースで埋められます。",
     "steps": [
         ("最初の24時間で拠点をつくる", "来てから24時間は、まわりに灯喰いが来ません。"),
         ("小さな拠点は狙われない", "灯籠が3基より少ない灯籠のつながりと、地下や高い塔の灯籠は狙われません。"),
         ("自分の灯籠を5基つなぐ", "ひとりでも二ノ灯になり、名前つき灯籠どうしを行き来できます。"),
         ("技を育てる", f"{_K('/waza')}。遊んだ道の Lv が上がり、毎日3つの「今日の務め」もあります。"),
         ("図鑑と実績を埋める", f"灯魚は{len(HW['fish'])}種、実績は{AK_COUNT}個あります。"),
     ],
     "cmds": [("/waza", "技"), ("/isaribi", "釣り"), ("/akashi", "実績"), ("/yomatsuri out", "夜祭を見送る")],
     "note": "迷ったら画面の下を見てください。灯りの外では、いちばん近い灯りの方角が出ます。"},
]


def playstyle():
    tabs = "".join(f'''<button type="button" class="tab ps-tab" role="tab" id="t-{m["id"]}" aria-controls="{m["id"]}" aria-selected="{"true" if i == 0 else "false"}"{"" if i == 0 else ' tabindex="-1"'} style="--c:{m["c"]}"><span class="ps-fig">{fig(m["who"], True, "", "")}</span><span class="ps-tt"><b>{m["t"]}</b><small>{m["sub"]}</small></span></button>''' for i, m in enumerate(_PS))
    panels = ""
    for i, m in enumerate(_PS):
        _ics = {"all": ["house", "path", "map", "star", "people"], "crew": ["pin", "gift", "people", "path", "flag"], "solo": ["clock", "shield", "lantern", "sword", "book"]}[m["id"]]
        cmds = "".join(f'<div><dt>{_K(a)}</dt><dd>{b}</dd></div>' for a, b in m["cmds"])
        panels += f'''<div class="ps-panel" role="tabpanel" id="{m["id"]}" aria-labelledby="t-{m["id"]}" style="--c:{m["c"]}"{"" if i == 0 else " hidden"}>
      <h2 class="disp h2">{m["t"]}遊ぶ。</h2>
      <p class="lead">{m["lead"]}</p>
      {timeline([(str(j + 1), _ics[j], m["c"], a, b) for j, (a, b) in enumerate(m["steps"])])}
      <dl class="ps-cmds">{cmds}</dl>
      <p class="ps-note">{m["note"]}</p>
    </div>'''
    hero = sub_hero("playstyle.html", "だれと、遊ぶ？", "遊び方に合わせて、最初にやることを5つにまとめました。", [])
    return hero + f'''
<section class="stratum s-deep ps">
  <div class="edge"></div>
  <div class="wrap">
    <div class="ps-tabs" role="tablist" aria-label="遊び方">{tabs}</div>
    {panels}
    <p class="ps-more">コマンドを打たなくても、{_K("/tomoshibi")} のメニューから同じことができます。<a class="ps-all" href="commands.html">すべてのコマンド</a></p>
  </div>
</section>'''


def iken_page():
    """意見の広場：いまの機能（★と声）・案を出す・みんなの案。中身は受け取り役（Cloudflare Workers・Tomoshibara-Project の src/iken）から。"""
    cfg = _json.loads((pathlib.Path(__file__).parent / "data" / "iken.json").read_text(encoding="utf-8"))
    seg = lambda v, t: f'<button type="button" id="tab-{v}" data-view="{v}" aria-controls="p-{v}" aria-current="false">{t}</button>'
    return f'''<div class="hero ik-hero">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div><div class="moon" aria-hidden="true"></div>
  <canvas class="ik-embers" aria-hidden="true"></canvas>
  <div class="wrap phead" id="content">
    <p class="ch-big dot">VOICE</p>
    <h1 class="disp h1-sub">意見の広場</h1>
    <p class="lead">遊んだ感想も、新しい案も。名前を伏せて投稿できます。</p>
    <div class="ik-stats" aria-live="polite">
      <div class="ik-stat"><b data-k="people">–</b><span>参加した人</span></div>
      <div class="ik-stat"><b data-k="voices">–</b><span>いまの機能への声</span></div>
      <div class="ik-stat"><b data-k="ideas">–</b><span>みんなの案</span></div>
    </div>
  </div>
</div>

<link rel="stylesheet" href="assets/iken.css?v={_IKEN_V}">
<div id="iken" data-api="{_E(cfg.get("api", ""))}">
  <div class="wrap"><div class="ik-camp" aria-live="polite" hidden></div></div>
  <div class="pl-error" role="alert" hidden><span>意見を読み込めませんでした。</span><button type="button">再読み込み</button></div>
  <div class="ik-bar"><div class="ik-bar-in">
    <nav class="ik-seg" aria-label="意見メニュー">{seg("feat", "遊びを評価")}{seg("new", "案を書く")}{seg("ideas", "みんなの案")}<i class="ik-pill" aria-hidden="true"></i></nav>
  </div></div>

  <div class="ik-who pl-account"></div>
  <section class="ik-panel" id="p-feat" aria-labelledby="tab-feat" data-view="feat" hidden><div class="wrap">
    <header class="ik-ph"><h2 class="disp">どの遊びを評価する？</h2>
      <p>星を押して評価。感想や要望は「声を書く」から。</p></header>
    <div class="ik-tools">
      <label class="pl-search"><span class="sr">遊びを検索</span><input type="search" id="ik-find" placeholder="遊びを探す　例：灯籠" autocomplete="off"></label>
      <select id="ik-sort" aria-label="評価の並べ方">
        <option value="avg">評価が高い順</option><option value="voices">声が多い順</option><option value="done">改善が多い順</option><option value="count">評価人数順</option><option value="default">通常の順</option>
      </select>
    </div>
    <p class="pl-none" role="status" hidden>該当する遊びがありません。<button type="button">検索を解除</button></p>
    <p class="ik-wait">読みこみ中…</p>
    <div class="ik-fgrid"></div>
  </div></section>

  <section class="ik-panel" id="p-new" aria-labelledby="tab-new" data-view="new" hidden><div class="wrap">
    <form class="ik-compose" autocomplete="off">
      <header class="pl-heading"><img src="assets/quill.svg?v={_PLAZA_V}" width="84" height="76" alt=""><div><h2 class="disp">新しい案を書く</h2>
        <p>1日3件まで。投稿すると「みんなの案」に公開されます。</p></div></header>
      <div class="ik-field"><label for="ik-t">案のタイトル<span>必須・20字以内</span></label>
        <input id="ik-t" required class="ik-in big" name="title" maxlength="40" placeholder="例：雪の日だけの釣り場"><i class="ik-cnt" data-for="title">0 / 20</i></div>
      <div class="ik-field"><label for="ik-b">どんな案ですか？<span>任意・200字以内</span></label>
        <textarea id="ik-b" class="ik-in" name="body" maxlength="400" placeholder="どんなときに、何ができたらうれしいか"></textarea><i class="ik-cnt" data-for="body">0 / 200</i></div>
      <div class="ik-send"><span class="ik-anon-slot"></span><button class="ik-go big" type="submit" disabled><span>案を投稿する</span></button></div>
      <p class="pl-feedback" role="status"></p>
    </form>
  </div></section>

  <section class="ik-panel" id="p-ideas" aria-labelledby="tab-ideas" data-view="ideas" hidden><div class="wrap">
    <header class="ik-ph"><h2 class="disp">みんなの案</h2><p>応援したい案に「灯す」を押そう。運営は灯りの多い案から確認します。</p></header>
    <div class="ik-tools"><div class="ik-chips" data-group="isort" role="group" aria-label="並べ方">
      <button type="button" data-v="lights" aria-pressed="true">灯りの多い順</button><button type="button" data-v="new" aria-pressed="false">新しい順</button><button type="button" data-v="official" aria-pressed="false">公式だけ</button>
    </div></div>
    <div class="ik-ideas"></div>
  </div></section>

  <dialog class="ik-sheet" aria-labelledby="ik-sheet-t"></dialog>
</div>
<script src="assets/iken.js?v={_IKEN_V}" defer></script>'''


# ───────────────────────── 広場（意見の広場・掲示板・自分の帳面・里の一覧） ─────────────────────────
def _hb_hero(kicker, h1, lead, extra=""):
    return f'''<div class="hero hb-hero">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div><div class="moon" aria-hidden="true"></div>
  <div class="wrap phead" id="content">
    <p class="ch-big dot">{kicker}</p>
    <h1 class="disp h1-sub">{h1}</h1>
    <p class="lead">{lead}</p>{extra}
  </div>
</div>
<link rel="stylesheet" href="assets/hiroba.css?v={_HB_V}">'''


def _hb_root(page, inner):
    cfg = _json.loads((pathlib.Path(__file__).parent / "data" / "iken.json").read_text(encoding="utf-8"))
    return f'''<div id="hiroba" data-page="{page}" data-api="{_E(cfg.get("api", ""))}">
{inner}
</div>
<script src="assets/hiroba.js?v={_HB_V}" defer></script>'''


_HB_TIERS = [("一", "灯原の声", "はじめて声か案を出す（問いに答えるのも）", "称号"),
             ("二", "人に灯す", "自分の声への「わかる」と、案への「灯す」が 10", "称号"),
             ("三", "みんなの灯", "同じく 30", "金色の称号"),
             ("公", "灯原をつくった人", "自分の案が、灯原の公式になる", "称号・灯銭 500・この下の壁に名前")]


# ── 灯原の歴史（rekishi.html）。出来事は data/history.json に1行足す（d 日付・ic assets/patch の絵・t 題・s ひとこと・big 大きな節目・v パッチノートの版） ──
HISTORY = _json.loads((pathlib.Path(__file__).parent / "data" / "history.json").read_text(encoding="utf-8"))
_RK_V = _guide_version("rekishi.css", "rekishi.js")
_RK_N = sum(len(m["items"]) for m in HISTORY)


def _rk_day(d):
    from datetime import date
    return (date(*map(int, d.split("/"))) - date(2026, 11, 7)).days + 1


def _rk_gate():
    """広場に置く、歴史への入口。"""
    ics = "".join(f'<img width="32" height="32" alt="" src="assets/patch/{i}.png">' for i in ("lantern", "village", "fest", "boss", "news"))
    return f'''<a class="pl-rk" href="rekishi.html"><div><strong class="disp">灯原の歴史</strong><span>開幕の夜から、いままでの{_RK_N}の出来事</span></div><div class="pl-rk-r" aria-hidden="true">{ics}</div></a>'''


def rekishi_page():
    vers = {x["ver"] for x in PATCHES}
    out = ""
    for m in HISTORY:
        y, mo = m["month"].split("-")
        rows = ""
        for x in m["items"]:
            assert not x.get("v") or x["v"] in vers, x
            _, a, c = x["d"].split("/")
            note = f'<p>{_E(x["s"])}</p>' if x.get("s") else ""
            go = f'<a href="patch.html#v{x["v"]}" aria-label="「{_E(x["t"])}」のパッチノート">くわしく</a>' if x.get("v") else ""
            rows += f'''<li class="rk-i{" big" if x.get("big") else ""}"><div class="rk-ic"><img width="32" height="32" alt="" src="assets/patch/{x["ic"]}.png"></div>
      <div class="rk-c"><div class="rk-d"><time datetime="{y}-{int(a):02d}-{int(c):02d}">{int(a)}月{int(c)}日</time><span>{_rk_day(x["d"])}日目</span></div><h3>{_E(x["t"])}</h3>{note}{go}</div></li>'''
        out += f'''<section class="rk-m"><header class="rk-mh"><small>{y}年</small><h2 class="disp">{int(mo)}月</h2><b>{_E(m["name"])}</b><p>{_E(m["lead"])}</p></header><ol class="rk-l">{rows}</ol></section>'''
    return _hb_hero("HISTORY", "灯原の歴史", "開幕の夜から、いままで。灯りがつないできた道です。") + f'''<link rel="stylesheet" href="assets/rekishi.css?v={_RK_V}">
<div class="rk"><div class="wrap">
  <dl class="rk-sum"><div><dt>の出来事</dt><dd>{_RK_N}</dd></div><div><dt>回の更新</dt><dd>{len(PATCHES)}</dd></div></dl>
  {out}
  <section class="rk-end"><h2 class="disp">次の灯りは、あなたの声から。</h2><p>歴史の中には、意見の広場の案から生まれたものもあります。</p>
    <a class="f" href="iken.html#new">案を書く</a><a href="patch.html">すべてのパッチノート</a></section>
</div></div>
<script src="assets/rekishi.js?v={_RK_V}" defer></script>'''


def hiroba_page():
    def gateway(url, art, title, summary, links):
        shortcuts = "".join(f'<a href="{url}.html#{anchor}">{text}</a>' for anchor, text in links)
        return f"""<div class="pl-gate {url}">
          <a class="pl-main" href="{url}.html">
            <img width="152" height="136" alt="" src="assets/{art}.svg?v={_PLAZA_V}">
            <strong class="disp">{title}</strong><span>{summary}</span>
          </a><div class="pl-short">{shortcuts}</div></div>"""
    tiers = "".join(f'<li class="hb-tier{" gold" if n in ("三", "公") else ""}"><span class="hb-tier-n disp">{n}</span><div><b>{t}</b><small>{c}</small></div><em>{g}</em></li>' for n, t, c, g in _HB_TIERS)
    inner = f'''<section class="hb-sec"><div class="wrap">
    <nav class="pl-gates" aria-label="広場の入口">
      {gateway("iken", "quill", "意見の広場", "遊びを評価して、感想を送る", [("new","案を書く"), ("ideas","みんなの案")])}
      {gateway("fuguai", "lens", "不具合の報告", "おかしな動きを運営に知らせる", [("list","報告一覧"), ("mine","自分の報告")])}
    </nav>
    <nav class="pl-links" aria-label="広場でできること">
      <a href="techo.html"><i data-ic="book"></i>自分の帳面</a><a href="satos.html"><i data-ic="house"></i>里の一覧</a>
      <a href="#toi"><i data-ic="quill"></i>運営の問い</a><a href="#ayumi"><i data-ic="path"></i>案の歩み</a>
    </nav>
    {_rk_gate()}
    <div class="hb-me" data-me></div>
  </div></section>
  <section class="hb-sec" id="ima"><div class="wrap">
    <header class="hb-ph"><p class="hb-kicker dot">灯原のいま</p><h2 class="disp">いまの灯原</h2>
      <p>ゲームから数分ごとに届きます。</p></header>
    <div class="hb-world" data-world><p class="hb-wait">読みこみ中…</p></div>
  </div></section>
  <section class="hb-sec" id="toi"><div class="wrap">
    <header class="hb-ph"><p class="hb-kicker dot">問い</p><h2 class="disp">運営からの問い</h2>
      <p>回答すると結果が見られます。締め切りまでは何度でも選び直せます。</p></header>
    <div class="hb-polls" data-polls><p class="hb-wait">読みこみ中…</p></div>
  </div></section>
  <section class="hb-sec" id="ayumi"><div class="wrap">
    <header class="hb-ph"><p class="hb-kicker dot">案の歩み</p><h2 class="disp">案の歩み</h2>
      <p>採用された案の進み具合を確認できます。</p></header>
    <div class="hb-road" data-road><p class="hb-wait">読みこみ中…</p></div>
  </div></section>
  '''+_hb_patch()+f'''
  <section class="hb-sec" id="orei"><div class="wrap">
    <header class="hb-ph"><p class="hb-kicker dot">お礼</p><h2 class="disp">書いた声が、灯りになる。</h2>
      <p>意見の広場で声や案を出し、ほかの人から「わかる」「灯す」が集まると、ゲームで称号が届きます。強さには関わりません。自分で押したものは数えません。</p></header>
    <ol class="hb-tiers">{tiers}</ol>
    <p class="hb-note">ゲームで受け取るには、ゲームの中で <span class="kbd">/link</span>（Discord とつなぐ）をしておいてください。つなぐまでは、お礼は帳面で待っています。</p>
  </div></section>
  <section class="hb-sec" id="wall"><div class="wrap">
    <header class="hb-ph"><p class="hb-kicker dot">壁</p><h2 class="disp">灯原をつくった人</h2>
      <p>案が灯原の公式になった人。名前を伏せて出した案は「名なしの灯り」と書きます。</p></header>
    <div class="hb-wall" data-wall><p class="hb-wait">読みこみ中…</p></div>
  </div></section>'''
    return _hb_hero("PLAZA", "広場", "みんなの声で、灯原の次の夜をつくろう。") + _hb_root("hub", inner)


def techo_page():
    inner = '''<section class="hb-sec"><div class="wrap">
    <div class="hb-me" data-me></div>
    <div data-techo><p class="hb-wait">読みこみ中…</p></div>
  </div></section>'''
    return _hb_hero("NOTEBOOK", "自分の帳面", "あなたの投稿と、集まった灯り、届いたお礼。本人だけが見られます。") + _hb_root("techo", inner)


_HB_V = _hl.sha1((pathlib.Path(__file__).parent / "assets" / "hiroba.css").read_bytes() + (pathlib.Path(__file__).parent / "assets" / "hiroba.js").read_bytes()).hexdigest()[:8]


_IKEN_V = _hl.sha1((pathlib.Path(__file__).parent / "assets" / "iken.css").read_bytes() + (pathlib.Path(__file__).parent / "assets" / "iken.js").read_bytes()).hexdigest()[:8]
guide = _guide_index()
PAGES = [
    ("index.html", "灯原｜夜が24分つづく、灯りをつなぐマインクラフトサーバー", "灯籠を置いた場所だけが安全。灯りをつないで道をつくり、灯りを喰いに来る夜から守る。Java版・統合版対応、参加無料のサバイバルサーバー「灯原」。シーズン1「灯ノ海」開催中（2026年11月7日開幕）。", index),
    ("start.html", "はじめる｜灯原", "灯原への入り方を機種別に。Java版、スマホ、Windows、Switch・PS・Xbox。最初の夜の過ごし方と、よくある質問。", start),
    ("guide.html", "遊び方｜灯原", f"灯原のしくみを{len(CH)}の章で。灯籠と光の道、昼4分・夜24分の長い夜、灯りを消しに来る灯喰い、8つの加護、10の道・130の技「技」、327種の灯魚と釣り、{len(HM['defs'])}の特別な付呪「紋」、{AK_COUNT}の進捗「実績」、名前つき灯籠と灯りの色、仲間と開く里と5つの職「里」、仲間。", guide),
] + chapter_pages() + [
    ("events.html", "夜祭｜灯原", "毎週土曜21時。人数がそろえば「祭の町」で遊びを3つ続けて、合計の点で順位。色合わせ・空島合戦・消える床・灯籠づくり・釣り大会・夜明けまでから毎週3つ。3週に1度は狐の面だけの「狐の夜」。", events),
    ("playstyle.html", "遊び方を選ぶ｜灯原", "みんなで・身内で・ひとりで。3つの遊び方ごとのマニュアル。はじめの5つ、よく使うコマンド、コツ、気をつけること。", playstyle()),
    ("rules.html", "きまり｜灯原", "灯原のきまり。してはいけないこと、しくみで守られていること、困ったときの連絡先、保護者の方へ。", rules),
] + WIKI_PAGES + AK_PAGES + HM_PAGES + HS_PAGES + [
    ("support.html", "支える｜灯原", "灯原を支える（寄付）。Discord から PayPay で、500円から（1000円・3000円・5000円で名前の印が変わる）。お礼は名前につく灯の印と「支え手の壁」への掲載だけで、強さには関わりません。", support),
    ("characters.html", "ひとびと｜灯原", "灯原の案内役、6人の旅人（ヒノ・モモ・ソラ・ワカ・シノ・ユキ）と、灯りを喰う灯喰い、夜の敵。予告編に出てくるドット絵の登場人物たち。", characters),
    ("words.html", "ことばの辞典｜灯原", "灯原だけのことばを、ひとことで。灯籠・光の道・格・細る灯・加護のかけら・技の種・紋のかけら・灯銭・鱗・鱗とり場・里・夜祭など。", words),
    ("patch.html", "パッチノート｜灯原", "灯原のパッチノート。新しいこと・変えたこと・直したことを、版ごとに。", patch_page()),
    ("rekishi.html", "灯原の歴史｜灯原", "灯原の年表。2026年11月7日の開幕から、市場・里・ボス・深層・夜祭・灯籠の大きな更新まで、出来事を日付の順に。", rekishi_page()),
    ("satos.html", "里の一覧｜灯原", "灯原のいまの里。格・民の数・土地・施設・名所・里の年代記。サーバーから自動で届きます。", satos_page),
    ("commands.html", "コマンド一覧｜灯原", "灯原のすべてのコマンド。灯原のメニュー（/menu）、灯籠と光の道（/tomoshibi）、里（/sato）、実績（/akashi）、技（/waza）、夜祭（/yomatsuri）、長い夜（/tokoyo）。", commands),
    ("iken.html", "意見の広場｜灯原", "いまの機能への★と声、これからの案。灯原をいっしょに育てる場所（Discord でログイン・名前を出さずにも書ける）。", iken_page()),
    ("hiroba.html", "広場｜灯原", "灯原のいま（遊んでいる人・夜・灯籠・番付）、運営からの問い、案の歩み、意見の広場と自分の帳面。声を出すと、ゲームで称号のお礼が届きます。", hiroba_page()),
    ("techo.html", "自分の帳面｜灯原", "ゲームの自分（灯籠・位・技・紋・里）、意見の広場で書いた案と声、集まった灯り、届いたお礼。自分だけが見られる帳面。", techo_page()),
    ("fuguai.html", fuguai_page.TITLE, fuguai_page.DESC, fuguai_page.body()),
    ("404.html", "ページが見つかりません｜灯原", "お探しのページは見つかりませんでした。", notfound),
]
out = pathlib.Path(__file__).parent

import budoux
from bs4 import BeautifulSoup, NavigableString

PARSER = budoux.load_default_japanese_parser()
PHRASE = "h1,h2,h3,p,li,summary,th,td,a,button,span.addr-t small,.stat span,.legend span,b"
SKIP = {"script", "style", "code", "svg", "title"}


def finish(html):
    """日本語を文節の切れ目でだけ改行させる（<wbr> を入れ、CSS で keep-all にする）。幅の狭い画面では表を縦に積む。"""
    soup = BeautifulSoup(html, "html.parser")
    for el in soup.select(".depth, .band-y, .ch-big, .wb-k, .ch > ul, .say"):
        el.decompose()
    for el in soup.select(PHRASE):
        for node in list(el.descendants):
            if not isinstance(node, NavigableString) or node.parent is None:
                continue
            if any(p.name in SKIP or "kbd" in (p.get("class") or []) or "nw" in (p.get("class") or []) for p in node.parents if p.name):
                continue
            text = str(node)
            if len(text.strip()) < 6 or "<wbr>" in text:
                continue
            parts = PARSER.parse(text)
            merged = []
            for p in parts:
                if merged and (len(merged[-1].strip()) < 2 or len(p.strip()) < 2):
                    merged[-1] += p
                else:
                    merged.append(p)
            parts = merged
            if len(parts) < 2:
                continue
            frag = BeautifulSoup("<wbr>".join(p.replace("&", "&amp;").replace("<", "&lt;") for p in parts), "html.parser")
            node.replace_with(frag)
    for table in soup.select("table:not(.compare-grid)"):
        head = table.find("thead")
        if not head:
            continue
        labels = [th.get_text(strip=True) for th in head.find_all("th")]
        body = table.find("tbody")
        first_is_th = all(tr.find(["th", "td"], recursive=False).name == "th" for tr in body.find_all("tr"))
        longest = max((len(td.get_text(strip=True)) for td in body.find_all("td")), default=0)
        if len(labels) >= 3:
            table["class"] = (table.get("class") or []) + ["stack"]
        elif first_is_th and longest > 14:
            table["class"] = (table.get("class") or []) + ["stack2"]
        if "stack" in (table.get("class") or []):
            for td in body.find_all("td"):
                inner = soup.new_tag("span")
                for ch in list(td.contents):
                    inner.append(ch.extract())
                td.append(inner)
        for tr in table.find("tbody").find_all("tr"):
            i = 0
            for cell in tr.find_all(["th", "td"], recursive=False):
                span = int(cell.get("colspan", 1))
                if cell.name == "td":
                    cell["data-label"] = "効果" if span > 1 else (labels[i] if i < len(labels) else "")
                i += span
    return str(soup)


for f, t, d, b in PAGES:
    (out / f).write_text(finish(page(f, t, d, b)), encoding="utf-8")
# サイト内検索の索引（Ctrl+K）
_idx = []
for f, t, d, b in PAGES:
    if f == "404.html":
        continue
    _idx.append({"k": "ページ", "t": t.split("｜")[0], "s": d[:60], "u": f})
for i, p in enumerate(HW["paths"]):
    for n in p["nodes"]:
        _idx.append({"k": "技", "t": n["name"], "s": p["name"] + "・" + _desc(n)[:40], "u": f"wiki-{p['id']}.html#{n['id']}", "c": _PCOL[i]})
for c_ in H5["combos"]:
    _idx.append({"k": "合わせ技", "t": c_["name"], "s": _PLAIN(_NODE[c_["a"]][1]["name"]) + " ＋ " + _PLAIN(_NODE[c_["b"]][1]["name"]) + "・" + c_["effect"][0][:30], "u": f"wiki-combo.html#{c_['id']}", "c": "#F2B544"})
for x_ in H5["hiden"]:
    _idx.append({"k": "秘伝", "t": x_["name"], "s": _PLAIN(_NODE[x_["base"]][1]["name"]) + " が化ける・" + x_["effect"][:30], "u": f"wiki-hiden.html#{x_['id']}", "c": "#F2B544"})
for i_, u_ in enumerate(H5["ude"]):
    _idx.append({"k": "腕試し", "t": u_["name"], "s": HW["paths"][i_]["name"] + "・" + u_["rule"][:34], "u": f"wiki-ude.html#u-{HW['paths'][i_]['id']}", "c": "#F2B544"})
for w_ in OW["list"]:
    _idx.append({"k": "大技", "t": w_["name"], "s": HW["paths"][w_["path"]]["name"] + "・" + w_["effect"][0][:34], "u": f"wiki-oowaza.html#{w_['id']}", "c": _PCOL[w_["path"]]})
for f_ in HB["fires"]:
    _idx.append({"k": "名のある火", "t": f_["jp"], "s": HB["band"][f_["band"]] + "火・" + f_["about"][:30], "u": f"wiki-hihakobi.html#{f_['id']}", "c": f_["color"]})
_RN = ["", "並", "良", "珍", "稀", "秘"]
for fsh in HW["fish"]:
    if fsh.get("name") and fsh["rarity"] <= 4:
        _idx.append({"k": "灯魚", "t": fsh["name"], "s": _RN[fsh["rarity"]] + "・" + fsh["where"] + "・" + fsh["when"], "u": f"wiki-hiuo.html#f-{fsh['id']}", "c": "#4FD8C8"})
for x in AK["defs"]:
    if not x["hidden"]:
        _idx.append({"k": "実績", "t": x["name"], "s": AK["cats"][x["cat"]]["name"] + "・" + x["desc"][0], "u": f"akashi-{_AK_SLUG[x['cat']]}.html#{x['id']}", "c": _TCOL[x["tier"]]})
_kn = 0
_cmd_at = {}
for g in _CMDS:
    for r in g[5]:
        _kn += 1
        _cmd_at[r[0]] = f"commands.html#k{_kn}"
        _idx.append({"k": "コマンド", "t": (r[0] + " " + r[1]).strip(), "s": _re0.sub("<[^>]+>", "", r[2])[:50], "u": f"commands.html#k{_kn}", "c": g[1]})
# よくある用事：攻略の名前を知らなくても、ことばで着く（a = 別の言い方。ここに当たると上に出る）
_GUIDE = [
    ("アドレスとポート（入り方）", f"アドレス {ADDR}・統合版のポート 5156。機種ごとの入り方", "start.html#join", "ポート 5156 アドレス 入り方 参加 接続 サーバー 入る つなぐ ip はじめて 初めて 始め方 はじめかた スマホ iPhone iPad Android Switch スイッチ PS Xbox Windows Java 統合版"),
    ("入れないとき", "アドレスの打ちまちがい・古いバージョン・統合版はポート 5156。それでもだめなら Discord へ", "start.html#trouble", "入れない つながらない 繋がらない 接続できない 参加できない ログインできない 入れません"),
    ("自分の名前つき灯籠に帰る", "/tomoshibi home　「帰る場所」に決めた名前つき灯籠へ灯渡り", _cmd_at.get("/tomoshibi home", "commands.html"), "帰りたい 帰る 戻る 戻りたい 家 拠点 ホーム home"),
    ("里に帰る", "/sato home　里灯へ帰る（待ち時間あり）", _cmd_at.get("/sato home", "commands.html"), "帰りたい 帰る 戻る 戻りたい 里 ホーム home"),
    ("ランタンを置いても安全にならない", "ふつうのランタンは飾り。守るのは灯原の「灯籠」だけ（作り方・置き方）", "guide-lantern.html", "ランタン 安全 安全にならない 敵が湧く 湧く 守られない 灯籠"),
    ("旅立ちの紋（はじめに選ぶ紋）", "/himon kari　弱い紋つきの道具を1つ。育つと本物の紋に", "himon.html#kari", "旅立ち 仮紋 はじめ 最初 初期 選ぶ 鉤縄 二段跳び 受け流し 不屈"),
    ("ブロックが多すぎる（ブロック倉庫にしまう）", "/tawara　同じブロックは1山だけ持ち歩き、のこりは自動でブロック倉庫へ。置けば手に補充", _cmd_at.get("/tawara", "commands.html"), "圧縮 まとめる しまう 多すぎる いっぱい 持ち物 あふれる 整地 丸石 土 砂利 原木 木材 板材 ブロック倉庫 たわら 容量 倉庫"),
    ("薬や効果つきの矢をまとめて作る（大釜）", "/ookama　火の上の水入り大釜を素手で右クリック。薬27本・矢64本まで、20秒", "wiki-guide-more.html#ookama", "大釜 おおがま 醸造 ポーション 薬 大量 まとめて 残留 矢 効果 毒 鈍化"),
    ("ブロックをたくさん集める（資源ワールド）", "/shigen　敵のいない、毎週まっさらになる土地。1日30分から", "wiki-guide-more.html#shigen", "資源 しげん 集める 掘る 採掘 整地 石 土 砂 木 原木 ブロック 資源ワールド 素材"),
    ("年越し・お年玉・おみくじ・合言葉", "/kisetsu　12月31日 23:50から年越しの演出。合言葉は /aikotoba", "wiki-guide-more.html#kisetsu", "正月 お正月 年越し 新年 花火 お年玉 おみくじ 合言葉 コード 報酬 初日の出 季節 催し"),
    ("はじめの道（最初にやること）", "/higoyomi　5段：最初の夜・灯籠を2基つなぐ（はじめの2基は混んだ場所でも置ける）・鉄の道具・里・夜祭（会場の見学でもよい）。そばの先輩は新人の手助けに", _cmd_at.get("/higoyomi", "commands.html"), "はじめ 最初 なにをする 何をすればいい 次 やること 初心者 新人 新人の手助け はじめの道"),
    ("今週のこと・腕比べ・みんなの目標", "/higoyomi　ふだんの遊びが点に。週150点まで、季の称号、週に1つの腕比べ", _cmd_at.get("/higoyomi", "commands.html"), "今週のこと ひごよみ 腕比べ 季 称号 今週 番付 新星 奉納 みんなの目標 シーズン"),
    ("夜祭に出ない（見送る）", "/yomatsuri out　今回の夜祭を見送る", _cmd_at.get("/yomatsuri out", "events.html"), "見送る 出ない 参加しない 夜祭 不参加"),
]
for t, s_, u, a in reversed(_GUIDE):
    _idx.insert(0, {"k": "案内", "t": t, "s": s_, "u": u, "c": "#F2B544", "a": a})
for x in HM["defs"]:
    _idx.append({"k": "紋", "t": x["name"], "s": HM["rarity"][x["r"]]["jp"] + "・" + x["on"] + "・" + x["desc"][0][:36], "u": f"himon.html#m-{x['id']}", "c": HM["rarity"][x["r"]]["hex"]})
for j in HS["jobs"]:
    _idx.append({"k": "職", "t": j["jp"], "s": j["role"] + "・棟梁の務め「" + j["service"] + "」", "u": f"wiki-guide-shoku.html#j-{j['key']}", "c": _HS_JC[j["key"]]})
for f in HS["facilities"]:
    _idx.append({"k": "施設", "t": f["jp"], "s": f["grade"] + "・" + f["text"][:40], "u": "hisato.html#facilities", "c": "#E9824A"})
for _gi, g in enumerate(_WORDS):
    for _k, (w, yomi, d, u) in enumerate(g[4]):
        _idx.append({"k": "ことば", "t": w, "s": yomi + "・" + d[:44], "u": f"words.html#w{_gi}-{_k}", "c": g[1], "a": yomi})
(out / "assets" / "search.json").write_text(_wj.dumps(_idx, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
today = datetime.date.today().isoformat()
import reiji_page
reiji_page.build(out)
(out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}/{'' if f == 'index.html' else f}</loc><lastmod>{today}</lastmod></url>\n" for f, *_ in PAGES if f != "404.html") + "</urlset>\n", encoding="utf-8")
(out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
# 独自ドメインを使うときは、GitHub の Settings → Pages の Custom domain に入れる（CNAME はそこで自動で作られる）
print("built", len(PAGES))
