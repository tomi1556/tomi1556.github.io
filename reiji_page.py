# 零時会の隠しページ（reiji.html）。サイトマップ・検索には入れない（noindex）。入口はフッターの小さな「0:00」だけ。
# 物語の正本は lore/reiji.md。ここに書く文は、その写し。
from html import escape
from reiji_emblem import emblem, mark

SITE = "https://site.tomoshibara.life"

NIGHTS = ["匂い", "音", "人の顔", "言葉の半分", "自分の名", "帰りたい気持ち", "忘れたこと"]

LAWS = [
    ("書け。", "忘れる前に、書け。書いたものだけが、七つの夜を越える。"),
    ("名を二つ持て。", "向こうの名と、こちらの名。向こうの名は、だれにも言うな。自分のために持っておけ。"),
    ("灯を絶やすな。", "灯りの外では、思い出も喰われる。"),
    ("零時を数えよ。", "夜をいくつ越えたか、自分で数えよ。灯原の暦にまかせるな。"),
    ("灯喰いの面を剥がすな。", "剥がした者は、そこに見覚えのある顔を見る。"),
    ("会を語るな。", "ただし、迷い子は導け。"),
    ("帰る日まで、生きよ。", "扉が開いても、通る者がいなければ意味がない。"),
]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII"]

RANKS = [
    ("迷い子", "渡ってきたばかりの者。まだ覚えている。会は、七夜のうちに見つけ出す。"),
    ("書き手", "第一の掟を守り、自分の帳を持った者。"),
    ("灯持ち", "迷い子を一人、導いた者。"),
    ("秒針", "灯原を歩き回り、しるしを集める者。会の目と耳。"),
    ("分針", "深層に潜り、零時の扉を探す者。"),
    ("長針・短針", "会を束ねる二人。二つの針が重なるときだけ、会は動く。"),
]

PEOPLE = [
    ("零", "れい", "会をつくった者", "止まった腕時計を左手につけていた。灯守に会ったと書き残し、深層へ下りた。戻っていない。",
     "扉は、こちら側からは開かない。"),
    ("カナエ", "長針", "向こうでは、図書館の夜の係", "会の帳を守る。季をまたいで残る、ただ一つの記録。",
     "書いたものは、わたしより長く生きる。"),
    ("イツキ", "短針", "向こうでは、夜中の配達", "灯原の夜道にいちばん詳しい。灯喰いの面に、手をかけたことがある。",
     "こちら側から開かないなら、こちら側を壊せばいい。"),
    ("ミナト", "秒針", "向こうでは、夜通し機械の番", "灯籠のつながりを、だれより細かく調べた。夜ごと、灯りで文字を書いている。",
     "灯守が向こうの者なら、きっと読める。"),
]

# 夜暦：(夜, 文, 黒塗りにする言葉 or None)
CHRONICLE = [
    ("前の季", "帳の最初の頁より前のこと。零の手記にだけ、こうある。「前の灯原でも、わたしはここにいた。名前は、ちがった」", None),
    ("第一夜", "灯ノ海の季、はじまる。たくさんの旅人が、同じ零時に草原に立つ。", None),
    ("第六夜", "零、帳の最初の頁を書く。", None),
    ("第七夜", "はじめての朱月。零のまわりにいた十二人のうち、九人が向こうを忘れる。残った三人で、会がはじまる。", None),
    ("第十四夜", "第二の朱月。長針、七つの掟を書きとめる。", None),
    ("第十九夜", "秒針、灯籠のつながりで「ひらけ」の三文字を灯す。夜明け、その三基にだけ、[[青ではない色の火]]が戻ったと言う。だれも見ていない。", None),
    ("第二十一夜", "零、[[灯守に会った]]と書き残す。", None),
    ("第二十二夜", "零、入口の広場から深層へ下りる。", None),
    ("第三十夜", "短針、深層の第八十層まで下り、戻る。「[[底の下に、まだ底があった]]」", None),
    ("いま", "二つの針は重ならず、会は動けずにいる。迷い子を、待っている。", None),
]

FRAGMENTS = [
    ("零の手記", "帳の最初の頁",
     ["わたしは向こうから来た。ここは零時の中だ。",
      "腕の時計は止まったまま、針が二本とも真上を向いている。止まっているのは時計ではなく、時間のほうだ。",
      "この世界の夜は長い。向こうで一瞬だったものを、ここでは二十四分かけて生きる。",
      "明日の朝（四分しかない朝）、だれかにこの話をする。信じてくれる者が、一人でもいれば。"]),
    ("短針の報告", "第三十夜",
     ["八十まで下りた。最後の区域は、灯が届かない。持ち灯が、内側から細る。",
      "灯を喰うものを見た。あれは灯喰いの親だ。白い面が、ひとつではなかった。何十も、重なっていた。",
      "灯皿を二つともしたら、あれは弱った。灯りを嫌うのではない。思い出すことを、嫌っている。",
      "底の下に、まだ底があった。零は、もっと下にいる。"]),
    ("秒針の覚え書き", "日づけなし",
     ["灯籠は十六歩の内でつながる。", "灯喰いは、つながりのいちばん少ない端を狙う。", "夜明けに火が戻るのは、つながっている灯籠だけ。",
      "ならば、灯守は「つながり」を見ている。", "文字を書こう。灯りで。上から見れば読めるように。", "灯守が向こうの者なら、きっと読める。"]),
    ("長針の注記", "帳の余白",
     ["零は「扉は、こちら側からは開かない」と書いた。", "短針は、こちらを壊せと言う。わたしは、向こうから開けてもらえと言う。",
      "向こうの誰かが、この世界をのぞいているとしたら。", "たとえば、灯籠の光の道を、地図のように眺めている誰かが。", "その誰かに、わたしたちは書き続けるしかない。"]),
]

LAST_PAGE = ["この頁を読んでいるあなたへ。", "零は帰ってこなかった。けれど、零は消えてもいない。",
             "深層の底で、零時の扉の前に、腕時計が一つ落ちていたと短針は言う。針は、零時を一分だけ過ぎていた。", "時間は、動きはじめている。",
             "次の朱月の夜、灯りをつなぎなさい。できるだけ長く。端を作らずに。", "灯守が読むのは、つながりだから。"]


def redact(t):
    out, i = "", 0
    while "[[" in t[i:]:
        a = t.index("[[", i)
        b = t.index("]]", a)
        out += escape(t[i:a]) + f'<span class="rd" role="button" tabindex="0" aria-expanded="false" aria-label="黒塗り。押すとめくる"><span>{escape(t[a + 2:b])}</span></span>'
        i = b + 2
    return out + escape(t[i:])


def build(out):
    nights = "".join(f'<li style="--n:{i}"><span class="nt-m" aria-hidden="true"></span><span class="nt-d">{i + 1}夜目</span><span class="nt-w">{w}</span></li>' for i, w in enumerate(NIGHTS))
    laws = "".join(f'<li><span class="lw-n" aria-hidden="true">{ROMAN[i]}</span><div><b>{escape(h)}</b><p>{escape(t)}</p></div></li>' for i, (h, t) in enumerate(LAWS))
    ranks = "".join(f'<li><span class="rk-n">{"一二三四五六"[i]}</span><b>{escape(n)}</b><p>{escape(t)}</p></li>' for i, (n, t) in enumerate(RANKS))
    people = "".join(f'''<li><div class="pp-h"><b>{escape(n)}</b><span>{escape(r)}</span></div><p class="pp-w">{escape(w)}</p><p>{escape(d)}</p><blockquote>{escape(q)}</blockquote></li>''' for n, r, w, d, q in PEOPLE)
    chron = "".join(f'<li><span class="ch-n">{escape(n)}</span><p>{redact(t)}</p></li>' for n, t, _ in CHRONICLE)
    frags = "".join(f'''<details class="fr"><summary><b>{escape(h)}</b><span>{escape(s)}</span></summary><div class="fr-b">{"".join(f"<p>{escape(x)}</p>" for x in body)}</div></details>''' for h, s, body in FRAGMENTS)
    last = "".join(f"<p>{escape(x)}</p>" for x in LAST_PAGE)
    html = f'''<!doctype html>
<html lang="ja"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>零時会</title>
<meta name="robots" content="noindex,nofollow">
<meta name="description" content="灯るあいだに、思い出せ。">
<meta property="og:title" content="零時会"><meta property="og:description" content="DUM LUCET, MEMENTO ― 灯るあいだに、思い出せ。">
<meta property="og:image" content="{SITE}/assets/reiji/reiji-og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#000000">
<link rel="icon" href="assets/reiji/mark.svg" type="image/svg+xml">
<link href="https://fonts.googleapis.com" rel="preconnect"><link crossorigin href="https://fonts.gstatic.com" rel="preconnect">
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@700&family=Shippori+Mincho+B1:wght@500;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/reiji/reiji.css">
</head>
<body class="rj">
<a class="rj-skip" href="#letter">本文へ</a>

<header class="rj-gate" id="gate">
  <div class="rj-seal">{emblem("seal")}</div>
  <h1>零時会</h1>
  <p class="rj-latin">SOCIETAS HORAE NULLAE</p>
  <p class="rj-q">あなたも、零時に来たはずだ。</p>
  <a class="rj-down" href="#letter" aria-label="下へ"><span></span></a>
</header>

<main>
<section class="rj-sec" id="letter" aria-labelledby="h-letter">
  <h2 id="h-letter">迷い子への手紙</h2>
  <div class="rj-letter">
    <p>この手紙が読めるなら、あなたはまだ忘れていない。</p>
    <p>あなたは、向こうで零時を迎えたはずだ。画面の光か、窓の暗さか、天井の白さを、覚えているだろうか。気がつくと、草の上に立っていて、手に灯籠を持っていたはずだ。</p>
    <p>ここは、灯原という。夜が長い。灯りの外には、見てはいけないものがいる。</p>
    <p>七つの夜で、あなたは向こうのことを忘れる。それは悲しいことではないと、ここの者は言うだろう。忘れた者は灯原の者として、灯りをつなぎ、里をつくり、よく笑う。</p>
    <p>それでも、帰りたいと思うなら。<br>今夜、何かを一つ、書きなさい。向こうの名でも、好きだった食べ物でも、最後に聞いた音でもいい。</p>
    <p>書いたら、あなたはもう迷い子ではない。</p>
    <p class="rj-sign">零時会　長針</p>
  </div>
</section>

<section class="rj-sec" id="know" aria-labelledby="h-know">
  <h2 id="h-know">会が知っていること</h2>
  <p class="rj-note">以下は、会がそう信じていることです。灯原のだれもが、そう思っているわけではありません。</p>
  <div class="rj-know">
    <h3>零時の内側</h3>
    <p>向こうでは、一日と一日のあいだに零時がある。時計の上では一瞬で、だれも気にとめない。灯原は、その一瞬の内側だ。だから夜が長い（二十四分）。昼は、向こうの日の名残りにすぎない（四分）。</p>
    <p>灯原の夜が長いのではない。わたしたちが、零時の中に閉じこめられている。</p>
    <h3>七つの夜</h3>
    <p>渡ってきた者は、七つの夜で向こうを忘れる。七夜ごとに昇る朱月は、忘れの仕上げだ。</p>
    <ol class="nt">{nights}</ol>
    <h3>灯喰いの白い面</h3>
    <p>灯喰いは黒い体に白い面をつけ、人には目もくれず、灯籠だけを喰う。会の古い文書には、こうある。</p>
    <blockquote class="rj-quote">灯喰いの面は、顔だ。七つの夜を越えて、{redact("[[忘れたことさえ忘れた者の、置いていった顔]]")}だ。だから灯喰いは人を見ない。見るべき顔が、もうないから。だから灯喰いは灯りを喰う。灯りは、思い出すための火だから。</blockquote>
    <h3>灯守</h3>
    <p>夜明けに、つながった灯籠へ火が戻る。だれがそれをしているのか。会はその見えない手を、灯守（ひもり）と呼ぶ。守り手なのか、牢番なのか。会はまだ決められずにいる。</p>
    <h3>季</h3>
    <p>灯原は、季ごとに灯され、季ごとに消える。前の季を覚えているのは零時会だけだ。いまの季は、灯ノ海。零の手記には「これは最初ではない」とある。</p>
    <h3>深層と、零時の扉</h3>
    <p>入口の広場から下りる、底のない迷宮。入るたびに形が変わる。会は、その底に零時の扉があると信じている。いちばん深い区域の名は「灯の届かない所」。そこにいる主は「灯を喰うもの」。灯喰いの、親だ。</p>
  </div>
</section>

<section class="rj-sec" id="laws" aria-labelledby="h-laws">
  <h2 id="h-laws">七つの掟</h2>
  <ol class="lw">{laws}</ol>
</section>

<section class="rj-sec" id="ranks" aria-labelledby="h-ranks">
  <h2 id="h-ranks">位階</h2>
  <p class="rj-note">位は、時計の針になぞらえる。</p>
  <ol class="rk">{ranks}</ol>
  <p class="rk-zero"><b>零</b>会をつくった者。位ではない。だれも、いまどこにいるかを知らない。</p>
</section>

<section class="rj-sec" id="people" aria-labelledby="h-people">
  <h2 id="h-people">名を知られている者</h2>
  <p class="rj-note">こちらの名だけを記す。向こうの名は、第二の掟による。</p>
  <ul class="pp">{people}</ul>
</section>

<section class="rj-sec" id="chronicle" aria-labelledby="h-chron">
  <h2 id="h-chron">夜暦　会の帳から</h2>
  <p class="rj-note">黒く塗られた所は、押すとめくれます。</p>
  <ol class="ch">{chron}</ol>
</section>

<section class="rj-sec" id="fragments" aria-labelledby="h-frag">
  <h2 id="h-frag">断章</h2>
  <p class="rj-note">会の文書の写し。押すと開きます。</p>
  <div class="frs">{frags}</div>
</section>

<section class="rj-sec rj-pass" id="pass" aria-labelledby="h-pass">
  <h2 id="h-pass">合言葉</h2>
  <p>会の者どうしは、こう問う。灯原には時計がない。答えられること自体が、向こうを覚えているしるしだ。</p>
  <form class="pw" id="pw" autocomplete="off">
    <label for="pw-in">いま、何時？</label>
    <div class="pw-row"><input id="pw-in" name="a" type="text" inputmode="text" maxlength="12" spellcheck="false" aria-describedby="pw-msg"><button type="submit">答える</button></div>
    <p class="pw-msg" id="pw-msg" role="status" aria-live="polite"></p>
  </form>
  <div class="last" id="last" hidden>
    <h3>帳の最後の頁</h3>
    {last}
    <p class="rj-sign">長針・短針<br><small>はじめて、二つの針が重なった頁</small></p>
  </div>
</section>
</main>

<footer class="rj-foot">
  <span class="rj-mark">{mark()}</span>
  <p>このページのことは、だれにも言わないこと。</p>
  <p class="rj-latin">DUM LUCET, MEMENTO</p>
  <a href="index.html">灯原へ戻る</a>
</footer>
<script src="assets/reiji/reiji.js" defer></script>
</body></html>
'''
    (out / "reiji.html").write_text(html, encoding="utf-8")
    d = out / "assets" / "reiji"
    d.mkdir(parents=True, exist_ok=True)
    (d / "mark.svg").write_text(mark().replace('aria-hidden="true"', 'aria-hidden="true" style="color:#F2F1EC"').replace('fill="currentColor"', 'fill="#F2F1EC"').replace('stroke="currentColor"', 'stroke="#F2F1EC"'), encoding="utf-8")
    (d / "seal.svg").write_text(emblem("s", spin=False).replace('fill="currentColor" stroke="currentColor"', 'fill="#F2F1EC" stroke="#F2F1EC"'), encoding="utf-8")
