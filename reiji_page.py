# 零時会の隠しページ（reiji.html）。サイトマップ・検索には入れない（noindex）。
# 入口はフッターの小さな「0:00」と、遊び方「深層」の章の最後の句点だけ。
# 物語の正本（真相つき）は repo の外で持つ。真相の文は data/reiji-sealed.json に封じてあり、平文はここにない。
import hashlib
import json
from html import escape
from pathlib import Path
from reiji_emblem import emblem, mark

SITE = "https://site.tomoshibara.life"

NIGHTS = ["匂い", "音", "人の顔", "言葉の半分", "自分の名", "帰りたい気持ち", "忘れたこと"]
KANJI = "一二三四五六七"

# 七つの秘密。並びは見つける順の目安。取り戻す夜は、七夜目から一夜目へさかのぼる。
SECRETS = [
    ("seal", "封を切る", "封は、押さえて待つ者にだけ切れる。"),
    ("redact", "黒をめくる", "帳の黒は、ひとつ残らずめくれる。"),
    ("lamp", "灯で読む", "零の手記は、灯りを近づけないと読めない。"),
    ("pass", "合言葉", "会の者は、問われたら時刻で答える。"),
    ("lock", "紋の錠", "零を、星の真上へ。"),
    ("zero", "零時", "この帳は、零時のあいだだけ裏返る。昼の人は、ほかの六つを先に。"),
    ("abyss", "底から", "遊び方のいちばん深い所。底のない話の、最後の一字。"),
]
RANKS = ["迷い子", "書き手", "書き手", "灯持ち", "灯持ち", "秒針", "分針", "扉の前に立つ者"]

LETTER = [
    "この手紙が読めるなら、あなたはまだ忘れていない。",
    "あなたは向こうで、零時を迎えたはずだ。画面の明かりか、窓の暗さか、天井の白さを、覚えているだろうか。気がつくと草の上に立っていて、右手に灯籠を持っていたはずだ。",
    "ここは灯原という。夜が長い。灯りの外には、見てはいけないものがいる。",
    "七つの夜で、あなたは向こうのことを忘れる。匂いから先に。最後に、忘れたということを。",
]
LETTER2 = [
    "忘れるのは悪いことではない、とここの人は言うだろう。忘れた人は灯原の人になって、灯りをつなぎ、里をつくり、よく笑う。本当に、よく笑う。",
    "それでも帰りたいなら、今夜、何か一つ書きなさい。向こうの名でも、好きだった食べ物でも、最後に聞いた音でもいい。",
    "書いたら、あなたはもう迷い子ではない。",
]

# 記録：(夜, [段落…], 余白の書きこみ or None)。[[ ]] は黒塗り、{{ }} は消し線。
RECORD = [
    ("第一夜", [
        "零時に、図書館のカウンターにいた。除湿機の音と、返却ポストに本が落ちる音のほかに、何も聞こえない夜だった。母からの留守電を、三度目に再生しかけて、やめた。",
        "画面の時刻が 00:00 になった。音が、ぜんぶ消えた。",
        "気がつくと、草の上に立っていた。右手に灯籠。左手の電話は真っ暗で、時刻だけが出ている。何分待っても、00:00 のまま。",
        "灯りの外に、赤い目があった。走って、灯りの輪に転がりこむと、配達の大きな鞄を背負ったままの男の子がいた。「入れば大丈夫。外からは、こっちが見えない」",
        "どうして知っているの、と聞いた。「三日いるから」",
        "あとで、向こうは何月何日だったかを聞いた。イツキの日付は、わたしのと合わなかった。",
    ], None),
    ("第六夜", [
        "焚き火の前で、腕時計の人に会った。話すとき、相手の目ではなく、手を見る人だった。帳を膝にのせて、最初の頁を書いていた。",
        "わたしの手を見て「書く人の手だね」と言った。名前を聞くと、左手の時計を見せた。針が二本とも、真上で止まっている。「零、でいい」",
    ], None),
    ("第七夜", [
        "はじめての朱月。零のまわりにいた十二人のうち、九人が、その夜のうちに向こうを忘れた。",
        "ユウという子が、焚き火の向こうで、母親の焼く卵焼きの話をしていた。甘いのか、しょっぱいのか、とだれかが聞いた。ユウは「おかあさんのは」と言いかけて、口がその形のまま止まった。",
        "困ったように笑って「なんだっけ」と言った。それきり、二度と聞かなかった。",
        "次の朝、ユウはとても楽しそうに、灯籠を並べていた。",
        "残ったのは三人。零が言った。「会をつくろう。忘れないための」。イツキが「ダサい名前つけんなよ」と言った。零は笑って、左手の時計を見せた。",
        "零時会。",
    ], ("itsuki", "ダサい")),
    ("第十四夜", [
        "二度目の朱月を越えた。掟を書きとめはじめた。掟はいつも、だれかが何かをなくしたあとに書かれる。",
        "七つ目を書き終えたとき、帳は、まだ半分も埋まっていなかった。",
    ], None),
    ("第十六夜", [
        "ミナトが来た。向こうでは、夜通し機械の番をしていたという。灯籠は十六歩の内でつながること、夜明けに火が戻るのはつながった灯籠だけだということを、地面に棒で書いて見せた。",
        "「だれかが見てる。つながりを」",
    ], None),
    ("第十九夜", [
        "ミナトが、灯籠のつながりで三つの字を書いた。上から見なければ読めない大きさで。「ひらけ」。",
        "夜明け、その三基にだけ、[[青くない火]]が戻った。白に近い、琥珀。",
        "「返事だ」とミナトは言った。わたしは書いた。イツキは、見ていなかった。",
    ], ("minato", "灯籠の火は青。これは別の手")),
    ("第二十一夜", [
        "零が帳に一行だけ書いた。「[[灯守に会った]]」。何を話したのかは、書いていない。",
        "その夜、零はわたしたち三人に、別々に、同じことを聞いた。「向こうに帰ったら、最初に何をする？」",
        "わたしは「[[留守電を、最後まで聞きます]]」と答えた。イツキは「[[ラーメン]]」と答えたらしい。ミナトは「[[寝る]]」。",
        "零は三回とも、うなずいたという。",
    ], None),
    ("第二十二夜", [
        "零が、入口の広場から深層へ下りた。止める間もなかった。",
        "帳の最後に、零の字で一行。「扉は、こちら側からは開かない」",
    ], None),
    ("第二十三夜", [
        "イツキが、零を追って深層に潜りはじめた。わたしは地上に残る。帳を守る人がいなくなるから。",
        "イツキは持ち灯を取った。わたしは、帰る時刻を聞かなかった。",
    ], None),
    ("第三十夜", [
        "イツキが八十層から戻った。持ち灯が、ほとんど消えていた。",
        "「底の下に、まだ底があった」。灯を喰うものを見た、と言う。白い面が、何十も重なっていた、と。",
        "それ以上は話さなかった。[[面の一つを、長いあいだ見ていたらしい。]]",
    ], None),
    ("いま", [
        "{{イツキはまちがっている。}}こちらから開かないなら、向こうから開けてもらえばいい、とわたしは思う。ミナトの文字で、向こうに知らせる。",
        "イツキは、待っていたらみんな忘れる、こちらを壊す、と言う。",
        "会は動けずにいる。次の朱月まで、あと五夜。迷い子を、待っている。",
    ], ("kanae", "消した。消したけど、読めるようにしておく")),
]

# 七つの掟：(掟, 本文, (書いた人, 余白の書きこみ))
LAWS = [
    ("書け。", "忘れる前に、書け。書いたものだけが、七つの夜を越える。", ("kanae", "第七夜。ユウのために")),
    ("名を二つ持て。", "向こうの名と、こちらの名。向こうの名は、だれにも言うな。自分のために持っておけ。", ("minato", "口にした夜、その名は薄くなる。三人で確かめた")),
    ("灯を絶やすな。", "灯りの外では、思い出も喰われる。", ("itsuki", "外で寝たやつは、朝、自分の名前が言えなかった")),
    ("零時を数えよ。", "夜をいくつ越えたか、自分で数えよ。灯原の暦にまかせるな。", ("rei", "暦は灯原のもの。数は、あなたのもの")),
    ("灯喰いの面を剥がすな。", "剥がした者は、そこに見覚えのある顔を見る。", ("itsuki", "おれのせいだ")),
    ("会を語るな。", "会のことは、会の外で口にするな。", ("kanae", "ただし、迷い子は導け")),
    ("帰る日まで、生きよ。", "扉が開いても、通る者がいなければ意味がない。", ("rei", "帰らなくても、生きよ")),
]
ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII"]
HAND = {"kanae": "長針", "itsuki": "短針", "minato": "秒針", "rei": "零"}

# 人物の調書：(こちらの名, 位, 向こうで, しるし, 言葉, 判)
PEOPLE = [
    ("零", "会をつくった者", "不明", "零時で止まった腕時計を、左手に。", "扉は、こちら側からは開かない。", "不在"),
    ("カナエ", "長針", "大学図書館の、夜の係", "帳。会の、ただ一つの記録。", "書いたものは、わたしより長く生きる。", "在"),
    ("イツキ", "短針", "夜中の配達", "配達の大きな鞄。中身を見た者はいない。", "こちらから開かないなら、こちらを壊せばいい。", "在"),
    ("ミナト", "秒針", "夜通し、機械の番", "地面に書く数字。", "灯守が向こうの者なら、きっと読める。", "在"),
]

# 零の手記（灯で読む）。<<…>> が、灯りを当てると印のつく言葉。
INK = [
    "わたしは向こうから来た。ここは<<零時の中>>だ。",
    "左手の時計は、針が二本とも真上を向いたまま止まっている。止まっているのは時計ではなく、<<時間のほう>>だ。",
    "この世界の夜は長い。向こうで一秒だったものを、ここでは二十四分かけて生きる。",
    "ときどき、見られている気がする。夜明けに、灯籠へ<<火を戻している手>>に。",
    "明日の朝、四分しかない朝に、だれかにこの話をする。信じてくれる人が、一人でもいれば。",
]

REPORT = [
    "八十まで下りた。最後の区域は、灯が届かない。持ち灯が、内側から細っていく。",
    "灯を喰うものを見た。灯喰いの親だと思う。白い面が、ひとつじゃない。何十も重なってた。",
    "灯皿を二つともしたら、あれは弱った。灯りを嫌ってるんじゃない。思い出されるのを、嫌ってる。",
    "底の下に、まだ底があった。零は、もっと下にいる。",
]
NOTES = [
    "灯籠は、十六歩の内でつながる。",
    "灯喰いは、つながりのいちばん少ない端を狙う。",
    "夜明けに火が戻るのは、つながっている灯籠だけ。",
    "つまり、灯守は「つながり」を見ている。",
    "第十九夜の火：白に近い琥珀。灯籠の火は青。",
    "返事：「まだ」と読んだ。",
]

LAST_PAGE = [
    "この頁を読んでいるあなたへ。",
    "零は帰ってこない。けれど、消えてもいない。",
    "深層の底の、さらに下に、零時の扉がある。次の朱月の夜、わたしたちはそこへ下りる。",
    "そのあいだ、地上で灯りをつないでいてほしい。できるだけ長く。端をつくらずに。",
    "灯守が読むのは、つながりだから。",
]

CONTENTS = [("letter", "迷い子への手紙"), ("record", "記録"), ("laws", "七つの掟"), ("people", "名を知られている者"),
            ("lamp", "零の手記"), ("frag", "断章"), ("watch", "零の時計"), ("pass", "合言葉")]


def ink(t, cls="rd"):
    """[[黒塗り]] と {{消し線}} を HTML に。"""
    out, i = "", 0
    while True:
        a1, a2 = t.find("[[", i), t.find("{{", i)
        cand = [x for x in (a1, a2) if x >= 0]
        if not cand:
            return out + escape(t[i:])
        a = min(cand)
        if a == a1:
            b = t.index("]]", a)
            out += escape(t[i:a]) + f'<span class="rd" role="button" tabindex="0" aria-expanded="false" aria-label="黒塗り。押すとめくる"><span>{escape(t[a + 2:b])}</span></span>'
        else:
            b = t.index("}}", a)
            out += escape(t[i:a]) + f'<s>{escape(t[a + 2:b])}</s>'
        i = b + 2


def hand(who, text, tag="p"):
    return f'<{tag} class="hand h-{who}">{escape(text)}<span class="hand-by">{HAND[who]}</span></{tag}>'


def lamp_text():
    out = []
    for line in INK:
        s, i = "", 0
        while "<<" in line[i:]:
            a = line.index("<<", i)
            b = line.index(">>", a)
            s += escape(line[i:a]) + f'<span class="ink-k">{escape(line[a + 2:b])}</span>'
            i = b + 2
        out.append(f"<p>{s}{escape(line[i:])}</p>")
    return "".join(out)


def build(out):
    css_version = hashlib.sha1((Path(__file__).parent / "assets/reiji/reiji.css").read_bytes()).hexdigest()[:8]
    sealed = json.loads(Path(__file__).with_name("data").joinpath("reiji-sealed.json").read_text())
    moons = "".join(f'<li style="--n:{i}" data-night="{i}"><span class="nt-m" aria-hidden="true"></span><span class="nt-d">{KANJI[i]}夜目</span><span class="nt-w">{w}</span></li>' for i, w in enumerate(NIGHTS))
    contents = "".join(f'<li><a href="#{k}"><span>{escape(n)}</span><i aria-hidden="true"></i><span class="tc-n">{KANJI[j] if j < 7 else "八"}</span></a></li>' for j, (k, n) in enumerate(CONTENTS))
    record = "".join(
        f'''<li class="rc"><h3 class="rc-n">{escape(n)}</h3><div class="rc-b">{"".join(f"<p>{ink(p)}</p>" for p in ps)}</div>{hand(*m) if m else ""}</li>'''
        for n, ps, m in RECORD)
    laws = "".join(f'<li><span class="lw-n" aria-hidden="true">{ROMAN[i]}</span><div class="lw-b"><b>{escape(h)}</b><p>{escape(t)}</p></div>{hand(*m)}</li>' for i, (h, t, m) in enumerate(LAWS))
    people = "".join(f'''<li class="pp-c">
      <div class="pp-h"><b>{escape(n)}</b><span>{escape(r)}</span><i class="stamp" aria-label="{escape(st)}">{escape(st)}</i></div>
      <dl><dt>向こうの名</dt><dd><span class="bar" aria-label="伏せてある">伏</span></dd><dt>向こうで</dt><dd>{escape(w)}</dd><dt>しるし</dt><dd>{escape(d)}</dd></dl>
      <blockquote>{escape(q)}</blockquote></li>''' for n, r, w, d, q, st in PEOPLE)
    secrets_rows = "".join(f'''<li data-s="{i}"><span class="bk-c" aria-hidden="true"></span><div><b>{escape(name)}</b><span class="bk-n">{KANJI[6 - i]}夜目「{NIGHTS[6 - i]}」</span><p class="bk-h">{escape(h)}</p></div></li>''' for i, (k, name, h) in enumerate(SECRETS))
    slots = "".join('<span class="hud-s" aria-hidden="true"></span>' for _ in SECRETS)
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
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@700&family=Klee+One:wght@600&family=Shippori+Mincho+B1:wght@500;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/reiji/reiji.css?v={css_version}">
<script>document.documentElement.classList.add("js")</script>
</head>
<body class="rj">
<a class="rj-skip" href="#ledger">本文へ</a>

<header class="rj-gate" id="gate">
  <div class="rj-seal" id="seal">{emblem("seal")}
    <svg class="seal-p" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="49"/></svg>
    <span class="seal-cut" aria-hidden="true"></span>
  </div>
  <h1>零時会</h1>
  <p class="rj-latin">SOCIETAS HORAE NULLAE</p>
  <p class="rj-clk" aria-hidden="true"><span id="clk">00:00</span></p>
  <p class="rj-q">あなたも、零時に来たはずだ。</p>
  <button class="cut" id="cut" type="button" hidden><span>紋を押さえる</span></button>
  <a class="rj-down" href="#ledger" aria-label="下へ"><span></span></a>
</header>

<main id="ledger" tabindex="-1">
<div class="rj-sec cover">
  <p class="cv-t">零時会の帳</p>
  <p class="cv-s">写し　季をまたいで、会の者の手で書き継がれたもの</p>
  <ol class="tc">{contents}</ol>
</div>

<section class="rj-sec" id="letter" aria-labelledby="h-letter">
  <h2 id="h-letter"><span class="sn">一</span>迷い子への手紙</h2>
  <div class="rj-letter">
    {"".join(f"<p>{escape(x)}</p>" for x in LETTER)}
    <ol class="nt" aria-label="七つの夜と、忘れるもの">{moons}</ol>
    {"".join(f"<p>{escape(x)}</p>" for x in LETTER2)}
    <p class="rj-sign">零時会　長針</p>
  </div>
</section>

<section class="rj-sec" id="record" aria-labelledby="h-record">
  <h2 id="h-record"><span class="sn">二</span>記録</h2>
  <p class="rj-note">長針の帳から。黒く塗られた所は、押すとめくれます。</p>
  <ol class="rcs">{record}</ol>
  <div class="copy" id="copy" hidden><button type="button" id="copy-b" aria-expanded="false">昨夜の写し<small>帳の終わりに、一枚はさまっていた。押すと裏返る</small></button><p class="copy-back" hidden>零時。返却口に、本が一冊落ちる音。<br><b>ことん。</b></p></div>
</section>

<section class="rj-sec" id="laws" aria-labelledby="h-laws">
  <h2 id="h-laws"><span class="sn">三</span>七つの掟</h2>
  <p class="rj-note">掟の横の書きこみは、あとから会の者が足したもの。</p>
  <ol class="lw">{laws}</ol>
</section>

<section class="rj-sec" id="people" aria-labelledby="h-people">
  <h2 id="h-people"><span class="sn">四</span>名を知られている者</h2>
  <p class="rj-note">こちらの名だけを記す。向こうの名は、第二の掟による。</p>
  <ul class="pp">{people}</ul>
</section>

<section class="rj-sec" id="lamp" aria-labelledby="h-lamp">
  <h2 id="h-lamp"><span class="sn">五</span>零の手記</h2>
  <p class="rj-note">帳の最初の頁。零は、灯籠の煤を溶いた墨で書いた。灯りを近づけないと、読めない。</p>
  <div class="ink" id="ink">{lamp_text()}</div>
  <p class="ink-ctl"><button type="button" id="ink-all">灯を大きくする</button></p>
</section>

<section class="rj-sec" id="frag" aria-labelledby="h-frag">
  <h2 id="h-frag"><span class="sn">六</span>断章</h2>
  <div class="fr">
    <h3>短針の報告<span>第三十夜</span></h3>
    <div class="fr-b fr-itsuki">{"".join(f"<p>{escape(x)}</p>" for x in REPORT)}
      <p class="hand h-itsuki fr-tail">面の中に、<s>おれの</s>知ってる顔があった。</p>
      <p class="hand h-itsuki fr-tail">底はない、と書いた。丸だけ、下に落ちた。</p>
    </div>
  </div>
  <div class="fr">
    <h3>秒針の覚え書き<span>日づけなし</span></h3>
    <ul class="fr-b fr-minato">{"".join(f"<li>{escape(x)}</li>" for x in NOTES)}</ul>
  </div>
</section>

<section class="rj-sec" id="watch" aria-labelledby="h-watch">
  <h2 id="h-watch"><span class="sn">七</span>零の時計</h2>
  <p class="rj-note">帳の最初の頁の裏に、零の時計の文字盤が写してある。外の輪だけが、切りぬいてある。</p>
  {hand("minato", "零を、星の真上へ")}
  <div class="lock" id="lock" role="slider" tabindex="0" aria-label="外の輪。左右の矢印で回す" aria-valuemin="0" aria-valuemax="354" aria-valuenow="138" aria-valuetext="零は真上から138度">{emblem("lk", spin=False, lock=True)}</div>
  <div class="lock-open" id="lock-open" hidden>
    <p class="pencil">わたしの番が来たら、わたしは座る。</p>
    <p class="rj-note">輪の下の紙に、鉛筆で、消えかけた一行。</p>
  </div>
</section>

<section class="rj-sec rj-pass" id="pass" aria-labelledby="h-pass">
  <h2 id="h-pass"><span class="sn">八</span>合言葉</h2>
  <p>会の者どうしは、こう問う。灯原には時計がない。答えられること自体が、向こうを覚えているしるしになる。</p>
  <form class="pw" id="pw" autocomplete="off">
    <label for="pw-in">いま、何時？</label>
    <div class="pw-row"><input id="pw-in" name="a" type="text" maxlength="12" spellcheck="false" aria-describedby="pw-msg"><button type="submit">答える</button></div>
    <p class="pw-msg" id="pw-msg" role="status" aria-live="polite"></p>
  </form>
  <div class="last" id="last" hidden>
    <h3>帳の最後の頁</h3>
    {"".join(f"<p>{escape(x)}</p>" for x in LAST_PAGE)}
    {hand("itsuki", "下りるなら、灯皿は二ついる")}
    <p class="rj-sign">長針・短針<br><small>はじめて、二つの針が重なった頁</small></p>
  </div>
</section>

<section class="rj-sec truth" id="truth" aria-labelledby="h-truth" hidden>
  <h2 id="h-truth"><span class="sn">零</span>零時一分</h2>
  <div id="truth-b"></div>
</section>
</main>

<footer class="rj-foot">
  <span class="rj-mark">{mark()}</span>
  <p>このページのことは、だれにも言わないこと。</p>
  <p class="rj-latin">DUM LUCET, MEMENTO</p>
  <a href="index.html">灯原へ戻る</a>
</footer>

<button class="hud" id="hud" type="button" hidden aria-haspopup="dialog" aria-controls="book"><span class="hud-l">取り戻した夜</span><span class="hud-r">{slots}</span></button>
<dialog class="book" id="book" aria-labelledby="bk-t">
  <div class="bk-in">
    <p class="bk-rank">あなたは、<b id="bk-rank">迷い子</b></p>
    <h2 id="bk-t">取り戻した夜</h2>
    <p class="rj-note">この帳のどこかに、七つの秘密がある。見つけるたびに、忘れた夜が一つ戻る。七つそろうと、帳の最後の封がほどける。</p>
    <ol class="bk">{secrets_rows}</ol>
    <form method="dialog"><button class="bk-x">閉じる</button></form>
  </div>
</dialog>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<template id="sealed" data-iv="{sealed["iv"]}">{sealed["ct"]}</template>
<script src="assets/reiji/reiji.js" defer></script>
</body></html>
'''
    (out / "reiji.html").write_text(html, encoding="utf-8")
    d = out / "assets" / "reiji"
    d.mkdir(parents=True, exist_ok=True)
    (d / "mark.svg").write_text(mark().replace('aria-hidden="true"', 'aria-hidden="true" style="color:#F2F1EC"').replace('fill="currentColor"', 'fill="#F2F1EC"').replace('stroke="currentColor"', 'stroke="#F2F1EC"'), encoding="utf-8")
    (d / "seal.svg").write_text(emblem("s", spin=False).replace('fill="currentColor" stroke="currentColor"', 'fill="#F2F1EC" stroke="#F2F1EC"'), encoding="utf-8")
