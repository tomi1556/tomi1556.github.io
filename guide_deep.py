# 遊び方の章「深層」（Fukami 1.7.1）。数はプラグインの config.yml・skills.yml・growth.yml と合わせる。
from viz import ic, more, cards, steps, stats

# 深層を、だれでも入れるようにしたら True に（config.yml の open: true と同じ日に）。
DEEP_OPEN = True

ZONES = [
    # (区域, 色, 主, 罠, ひとこと)
    ("苔の坑道", "#8FB36B", "古い掘り手", "落石", "ゾンビ・クモ・骨の坑道。まずはここで慣れる"),
    ("沈んだ書庫", "#4FA3D9", "沈んだ司書", "水の噴き出し", "水に沈んだ本の間。溺れた者と、本を抱えたゾンビ"),
    ("骨の回廊", "#D9D2BF", "骨の王", "骨の槍", "骨の柱が並ぶ廊下。矢と、黒い骨の剣士"),
    ("溶けた鍛冶場", "#FF7A3C", "火の番人", "火の噴き出し", "溶けた鉄の熱。マグマキューブ・ブレイズ・ピグリン"),
    ("氷の井戸", "#9FE6FF", "凍える母", "氷柱", "凍った井戸の底。氷の弓と、白い熊"),
    ("きのこの森", "#C98BFF", "胞子の大王", "胞子の噴き出し", "胞子の舞う森。分かれるスライムと、魔女の毒"),
    ("黒い寺", "#C04A5A", "黒の僧", "回る刃", "鐘の鳴る寺。斧の兵と、風の使い"),
    ("灯の届かない所", "#8E7CF0", "灯を喰うもの", "影の手", "灯の届かない闇。主は、部屋の灯皿を2つ以上ともすと弱る"),
    # 1.6.0：81〜120層の深い4区域
    ("水晶の洞", "#7FE0D2", "水晶の巨人", "晶の槍", "光を割る水晶の洞。水晶の小人・晶の射手・鏡の亡霊"),
    ("大樹の根", "#B98A5A", "根の母", "絡む根", "大きな木の根の下。根の絞め手と樹皮の甲虫、樹液の塊"),
    ("忘れられた都", "#E8C25A", "忘れられた帝", "落ちる金", "金に埋もれた古い都。金の衛士・獅子の像・銭の擬き"),
    ("星の淵", "#5C7CFF", "星を呑むもの", "流れ星", "いちばん深い所。星の子・堕ちた星・星を喰う口"),
]
FLOORS = len(ZONES) * 10  # 一巡りの層の数（120）

# 着く層の目安（tools/balance_sim.py の中央値。1.4.1 の試算・灯の樹と防具を育てる前。1.6.0 で 120層までの強さは変えていない）
REACH = [("はじめて", 12, "#F2B544"), ("なれた人", 24, "#6FD39A"), ("強い人", 40, "#5AAAFF"), ("極めた人", 73, "#F29BB8")]


def _shaft():
    zones = ""
    for i, (name, c, boss, trap, say) in enumerate(ZONES):
        a, b = i * 10 + 1, i * 10 + 10
        zones += f'''<li class="dz" style="--z:{c};--i:{i}">
      <span class="dz-f dot">{a}<i>〜</i>{b}</span>
      <div class="dz-b"><b class="disp">{name}</b><span>{say}</span>
        <span class="dz-t"><span class="dz-k"><i class="m-rest" aria-hidden="true"></i>{a + 4}層：休み場</span><span class="dz-k"><i class="m-boss" aria-hidden="true"></i>{b}層：{boss}</span><span class="dz-k"><i class="m-trap" aria-hidden="true"></i>罠：{trap}</span></span>
      </div>
    </li>'''
    pins = "".join(
        f'<li class="dp-pin" style="--y:{(f - 0.5) / FLOORS * 100:.2f}%;--c:{c}"><span class="dot">{f}層</span><b>{who}</b></li>' for who, f, c in REACH)
    return f'''<div class="dp-shaft">
    <div class="dp-col">
      <ol class="dp-zones" aria-label="区域（10層ずつ・{FLOORS}層で一巡り）">{zones}</ol>
      <ol class="dp-pins" aria-label="どこまで潜れるかの目安">{pins}</ol>
    </div>
    <p class="dp-abyss"><span class="dot">{FLOORS + 1}層〜</span><b class="disp">二周目</b><span>同じ{len(ZONES)}の区域が、もっと暗い色で。よその区域の敵が混ざり、主の技が速くなる。底はありません<a class="dp-end" href="reiji.html?from=abyss" rel="nofollow">。</a></span></p>
  </div>'''


# 見本の層（7×7。手帳の地図と同じ形）。(x, z, 種類, 名前, 説明)
ROOMS = [
    (1, 1, "start", "はじまり", "下りてきた所。ここから部屋をつないで進みます。"),
    (2, 1, "fight", "戦いの部屋", "入ると扉が閉まり、敵が波で湧きます。全部倒すと扉が開き、体力が少し戻ります。金色に光る精鋭は、ときどき鍵を落とします。"),
    (3, 1, "trap", "罠の間", "床の赤い輪が出たら、1秒で離れる。当たらずに抜けると火の粉がもらえます。区域ごとに罠がちがいます。"),
    (2, 2, "spring", "泉", "水を右クリックで、体力が半分戻ります（1層に1回）。"),
    (3, 2, "fight", "戦いの部屋", ""),
    (4, 2, "fight", "戦いの部屋", "波は2つ・3つと続くことも。技は数で押されたときに。"),
    (4, 1, "puzzle", "灯合わせの間", "灯を押すと、灯る順が見せられます。同じ順に押せば、箱と鍵が出ます。3回しくじると灯は消えます。"),
    (5, 2, "locked", "鍵の箱", "鍵で開く箱。鍛えの石か爆ぜ石と、めずらしい以上の恵みが入っています。鍵は組で使い回せます。"),
    (4, 3, "fight", "戦いの部屋", "部屋の外に出ても、敵は部屋の中へ戻されます。"),
    (3, 3, "altar", "祭壇", "2回押すと、呪いを1つ受けるかわりに、めずらしい以上の恵みが出ます。"),
    (4, 4, "treasure", "宝の部屋", "宝箱を開けると、火の粉と持ち帰りの品。ときどき鍛えの石や爆ぜ石も。……でも、息をしている箱には気をつけて（擬態の箱）。"),
    (5, 4, "hidden", "隠し部屋", "ひびの壁の向こう。近くを通ると砂ぼこりが落ちます。叩く（統合版は右クリック）か、爆ぜ石で壊します。"),
    (4, 5, "goal", "下り口", "光る台（ロードストーン）を右クリックで、次の層へ。抜けるたびに恵みを1つ選びます。"),
]
GLYPH = {"start": ("★", "#F2B544"), "fight": ("■", "#E0453A"), "trap": ("▲", "#FF7A3C"), "spring": ("◎", "#5AAAFF"), "puzzle": ("◇", "#C98BFF"),
         "locked": ("鍵", "#F2B544"), "altar": ("✚", "#B46CFF"), "treasure": ("■", "#F2B544"), "hidden": ("？", "#9AA3B5"), "goal": ("◆", "#6FD39A")}


def _floor_map():
    pos = {(x, z): (t, n) for x, z, t, n, _ in ROOMS}
    links = {((1, 1), (2, 1)), ((2, 1), (3, 1)), ((2, 1), (2, 2)), ((3, 1), (4, 1)), ((3, 1), (3, 2)), ((3, 2), (4, 2)), ((4, 2), (5, 2)), ((4, 2), (4, 3)),
             ((4, 3), (3, 3)), ((4, 3), (4, 4)), ((4, 4), (5, 4)), ((4, 4), (4, 5))}

    def linked(a, b):
        return (a, b) in links or (b, a) in links

    cells = ""
    for z in range(1, 6):
        for x in range(1, 6):
            if (x, z) not in pos:
                cells += '<span class="dmap-e" aria-hidden="true"></span>'
                continue
            t, n = pos[(x, z)]
            g, c = GLYPH[t]
            cls = "dmap-r"
            if linked((x, z), (x + 1, z)):
                cls += " ea" + (" crk" if pos.get((x + 1, z), ("",))[0] == "hidden" else "")
            if linked((x, z), (x, z + 1)):
                cls += " so"
            if t == "hidden":
                cls += " hid"
            cells += f'<button type="button" class="{cls}" style="--c:{c}" data-t="{t}" aria-controls="dmap-{t}" aria-pressed="false"><span class="dmap-g" aria-hidden="true">{g}</span><span class="sr">{n}</span></button>'
    legend, seen = "", set()
    for x, z, t, n, d in ROOMS:
        if t in seen:
            continue
        seen.add(t)
        g, c = GLYPH[t]
        legend += f'<li id="dmap-{t}" style="--c:{c}"><span class="dmap-lg" aria-hidden="true">{g}</span><span><b>{n}</b><span>{d}</span></span></li>'
    return f'''<div class="dmap">
    <figure class="dmap-map">
      <div class="dmap-grid" role="group" aria-label="層の見本（押すと説明）">{cells}</div>
      <figcaption>部屋を押すと、右の説明が光ります。手帳（9番）の地図も、この形です。</figcaption>
    </figure>
    <ol class="dmap-leg">{legend}</ol>
  </div>'''


def _hotbar():
    slots = [("1", "sword", "#E9EEF6", "武器", "構えで変わる"), ("2", "bolt", "#5AAAFF", "技", ""), ("3", "fire", "#FF9A3C", "技", ""), ("4", "star", "#C98BFF", "技", ""),
             ("5", "shield", "#6FD39A", "技", "持っていく4つ"), ("6", "heart", "#E0453A", "回復の薬", "3本"), ("7", "path", "#C9D0DC", "身かわし", "0.5秒無敵"),
             ("8", "warn", "#FF7A3C", "爆ぜ石", "拾ったときだけ"), ("9", "book", "#F2B544", "手帳", "地図・恵み")]
    s = "".join(f'<li style="--c:{c}"><span class="hb-n dot">{n}</span><span class="hb-s">{ic(i, c)}</span><b>{t}</b><small>{d}</small></li>' for n, i, c, t, d in slots)
    return f'''<div class="hb">
    <div class="hb-off" style="--c:#F2B544"><span class="hb-s">{ic("lantern", "#F2B544")}</span><b>持ち灯</b><small>左手・外せない</small></div>
    <ol class="hb-bar" aria-label="深層の持ち物（1〜9番）">{s}</ol>
  </div>'''


STANCES = [
    # (名前, 位, 色, アイコン, ひとこと, [届く, 速さ, まとめて]) 1体への強さは、どれも同じくらい
    ("剣", 1, "#E9EEF6", "sword", "3回目は強打（1.5倍・押し返す）。迷ったらこれ。", [2, 3, 2]),
    ("槍", 8, "#5AAAFF", "flag", "当てた敵のうしろの1体にも。3回目は5ブロック先まで貫く。", [3, 2, 2]),
    ("双刃", 16, "#F2B544", "bolt", "いちばん速い。会心が出やすく、4回目ごとにもう1回斬る。", [1, 4, 1]),
    ("大槌", 26, "#FF7A3C", "hammer", "遅いが重い。3回目は地を割り、まわりをはね飛ばす。", [2, 1, 4]),
]


def _stances():
    out = ""
    for name, lv, c, i, d, (r, sp, aoe) in STANCES:
        def bar(label, v):
            return f'<span class="st-b"><span>{label}</span><span class="st-m" role="img" aria-label="{label} {v}/4">' + "".join(f'<i class="{"on" if k < v else ""}"></i>' for k in range(4)) + "</span></span>"
        out += f'''<li class="st" style="--c:{c}">
      <span class="st-h">{ic(i, c)}<b class="disp">{name}</b><span class="dot">{"はじめから" if lv == 1 else f"位 {lv} から"}</span></span>
      <span class="st-p">{d}</span>
      <span class="st-bs">{bar("届く", r)}{bar("速さ", sp)}{bar("まとめて", aoe)}</span>
    </li>'''
    return f'<ul class="sts">{out}</ul>'


SCHOOLS = [
    ("剣の道", "#E9EEF6", "前へ出て斬る", [("一閃", 1), ("回し斬り", 3), ("影渡り", 4), ("狂い咲き", 28)]),
    ("灯と火の道", "#F2B544", "焼く・照らす", [("火の輪", 2), ("置き灯", 14), ("灯の精", 24), ("最後の灯", 40)]),
    ("雷と氷の道", "#5AAAFF", "まとめて打つ・止める", [("矢の雨", 8), ("鎖の雷", 10), ("凍る息", 12), ("雷鎚", 18)]),
    ("守りと組の道", "#6FD39A", "守る・治す・集める", [("灯の盾", 5), ("癒しの灯", 6), ("引き寄せ", 7), ("呼び戻し", 32)]),
]


def _schools():
    out = ""
    for name, c, sub, sk in SCHOOLS:
        lis = "".join(f'<li><span>{n}</span><span class="dot">位{lv}</span></li>' for n, lv in sk)
        out += f'<li class="sc" style="--c:{c}"><b class="disp">{name}</b><span class="sc-s">{sub}</span><ul>{lis}</ul></li>'
    return f'<ul class="scs">{out}</ul>'


TREE = [
    # (道, 色, ひとこと, 要の実)
    ("刃の道", "#E0453A", "剣と会心。打つ強さを上げる", "刃の極み"),
    ("盾の道", "#5AAAFF", "体力と守り。倒れにくくする", "不屈"),
    ("命の道", "#6FD39A", "癒しと薬。長く潜れるようにする", "命の極み"),
    ("灯の道", "#F2B544", "灯りと火の粉。暗い所に強くなる", "夜明けの灯"),
    ("風の道", "#7FE0D2", "速さと技。待ち時間を短くする", "風の極み"),
    ("運の道", "#C98BFF", "運と始まり。はじめから少し強い", "灯の申し子"),
]


def _tree():
    lis = "".join(f'<li class="sc" style="--c:{c}"><b class="disp">{n}</b><span class="sc-s">{d}</span><ul><li><span>実</span><span class="dot">20</span></li><li><span>要の実「{k}」</span><span class="dot">奥</span></li></ul></li>' for n, c, d, k in TREE)
    return f'<ul class="scs">{lis}</ul>'


def deep_sec():
    status = "" if DEEP_OPEN else '<p class="note dp-soon"><b>準備中。</b>いまは運営が試しています。だれでも入れるようになったら、お知らせとDiscordで知らせます。</p>'
    return f'''<section class="stratum s-deep dp-top" id="deep">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">深層の入口とダンジョンの仕組み</h2>
    <p class="lead">入るたびに形が変わる、底のないダンジョン。10層ごとに区域と主が変わり、{FLOORS}層で一巡りします。入口の広場で <span class="kbd">/shinsou</span>。</p>
    {status}
    <div class="dp-two">
      {_shaft()}
      <div class="dp-side">
        {stats([("map", "#6E8BFF", str(len(ZONES)), "区域", "10層ずつ。色も敵も罠も変わる"), ("warn", "#FF6B6B", "10", "層ごと", "主。体力が減ると本気になる"), ("house", "#6FD39A", "5", "層ごと", "休み場。全快・行商人・帰り口")])}
        <p class="note cold"><b>右の印は、どこまで潜れるかの目安。</b>はじめての人は10層の主の前後、深層の位と灯の樹・防具を育てるほど、深く行けます（育てる前の試算の中央値）。</p>
        <p class="note"><b>持ち物は消えません。</b>入るときに入口で預かり、出るとき（倒れても・帰っても・接続が切れても）に戻ります。中では深層の品だけを使います。</p>
      </div>
    </div>
  </div>
</section>

<section class="stratum s-soil tex" id="deep-run">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">出発から帰還まで</h2>
    {steps([("pin", "#6E8BFF", "入口で /shinsou", "ひとり か 近くの人と"), ("lock", "#F2B544", "持ち物を預ける", "深層の品が渡される"), ("map", "#E0453A", "部屋を進む", "倒すと扉が開く"), ("star", "#C98BFF", "恵みを1つ", "層を抜けるたび"), ("trophy", "#6FD39A", "地上へ", "灯銭・かけら・品")])}
    {cards([("heart", "#E0453A", "体力は勝手に戻らない", "部屋を片付けると +20%、層を抜けると +30%。泉・薬・敵が落とす灯の粒"), ("lantern", "#F2B544", "持ち灯の油", "減るほど暗くなり、暗いと少しずつ痛い。灯皿（青い火）で足せる"), ("gift", "#6FD39A", "持ち帰り", "灯銭・かけら・袋の品。深く潜るほど増える（1日・1週の上限あり）")])}
  </div>
</section>

<section class="stratum s-dusk" id="deep-rooms">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">部屋を抜けて下り口を探す</h2>
    <p class="lead">道の部屋だけ通れば下り口へ着きます。枝の部屋（宝・泉・祭壇・謎）は寄り道。寄るほど強くなり、寄るほど時間がかかります。</p>
    {_floor_map()}
  </div>
</section>

<section class="stratum s-rock" id="deep-kit">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">深層で使う9枠と持ち灯</h2>
    <p class="lead">技は1つずつ待ち時間があります。待っている間は、数字が持ち物の数に出ます。</p>
    {_hotbar()}
    <h3 class="disp vh3">拾う品</h3>
    {cards([("lock", "#F2B544", "鍵", "精鋭が落とす・灯合わせ・隠し部屋で。組で1つの財布。鍵の箱を開ける"), ("warn", "#FF7A3C", "爆ぜ石", "8番。見ている所（10ブロックまで）で爆ぜる。まわりの敵に大きなダメージ、ひびの壁も壊す。3つまで"), ("hammer", "#5AAAFF", "鍛えの石", "武器 +1（攻撃 +8%）。主を倒すと全員 +1。上限は深さで上がる（+10まで）")])}
    <h3 class="disp vh3">恵み：層を抜けるたびに、3つから1つ</h3>
    {cards([("fire", "#FF9A3C", "8つの系統", "火・雷・氷・光・血・守り・速さ・組。同じ系統を3つ集めると「揃い」で、もう1段強くなる"), ("star", "#F29BB8", "ふつう・めずらしい・伝説", "めずらしいほど強い。祭壇・鍵の箱・呪いの層で、めずらしい以上が出る"), ("link", "#5AAAFF", "持っていく技と相性", "技と同じ系統の恵みは出やすい。揃いを目ざしやすい")])}
  </div>
</section>

<section class="stratum s-stone" id="deep-stance">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">1番の武器で構えを決める</h2>
    <p class="lead">入口の「構え」で選びます。1体を叩き続けたときの強さは、どれもほぼ同じ。ちがうのは当たり方です。</p>
    {_stances()}
  </div>
</section>

<section class="stratum s-deep" id="deep-grow">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">潜って位を上げ、技を覚える</h2>
    <p class="lead">深層で育てたものは、深層の中だけで効きます。地上の技・紋とは別です。</p>
    {stats([("trophy", "#F2B544", "60", "位", "深層の位。経験は倒す・下りる・主で"), ("sword", "#FF6B6B", "+1", "%", "位1つごとの攻撃（体力も少し）"), ("book", "#5AAAFF", "+10", "%", "敵の図鑑：同じ敵を1000体で")])}
    <h3 class="disp vh3">技：4つの道・16の技（位が上がると開く）</h3>
    {_schools()}
    <p class="note"><b>点の振り方。</b>位が上がるたびに点が1つ。技（Lv5まで）・心得（16種）・極意（点3、1つだけ着けられる）に振ります。振り直しは1日1回ただ。入口の「深層の道」から。</p>
    {more("くわしく：心得と極意", "<p><b>心得（16種）</b>会心・連撃・吸命・足・丈夫・灯の広がり・守り・倒すと灯・倒すと待ち・受け身・運・宝の目・罠見・組の絆・火の粉集め・起こし手。宝の目は宝箱とひびの壁が光り（擬態の箱は赤・鍵の箱は金）、罠見は罠の輪がはっきり見えます。</p><p><b>極意（位20・30・40・50）</b>連鎖の灯（倒した敵が爆ぜる）・狂い灯（体力が減るほど強い）・千の矢（5回ごとに光の矢8本）・不死の灯（1層に1回、倒れずに3秒無敵）。</p><p><b>敵の図鑑</b>入口の「敵の図鑑」。同じ敵を50・250・1000体倒すと、その敵へのダメージが +3%・+6%・+10%。組で倒した敵は、その場の全員に数えます。</p>")}
  </div>
</section>

<section class="stratum s-dusk" id="deep-tree">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">灯の樹と防具を育てる</h2>
    <p class="lead">潜って集めた「かけら」と「灯の芽」で、次の潜りを強くします。入口の「灯の樹」「防具」から（<span class="kbd">/shinsou ki</span>・<span class="kbd">/shinsou bougu</span>）。</p>
    {stats([("seed", "#6FD39A", "120", "の実", "6つの道 × 20。灯の芽で取る"), ("shield", "#5AAAFF", "100", "Lv", "兜・胴・すね当て・靴。かけらで上げる"), ("star", "#F2B544", "11", "段", "10 Lv ごとに進化。錆びた → 星の")])}
    {_tree()}
    {cards([("gift", "#F2B544", "かけら", "敵を倒す（深い層ほど多い）・層を抜ける・主を倒すと入る。防具を上げるのに使う"), ("star", "#6FD39A", "灯の芽", "主を倒す・深層の位が上がる・いちばん深い層を10層ぶん更新すると入る。灯の樹の実を取るのに使う"), ("clock", "#C9D0DC", "取り直しは1日1回ただ", "灯の樹は全部返して取り直せる（しゃがみながら押す）。潜っているあいだは、木も防具も変えられない")])}
    <p class="note cold"><b>進化には、深さも要ります。</b>防具を Lv10・20…と次の段に上げるときは、かけらが多めに要り、その段に合ういちばん深い層（段2なら10層、段3なら20層…）まで行っている必要があります。上がるのは深層の中で渡す防具だけ。地上の持ち物は変わりません。</p>
  </div>
</section>

<section class="stratum s-soil tex" id="deep-party">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">近くの人と最大4人で潜る</h2>
    {steps([("people", "#6FD39A", "近くに集まる", "入口で8ブロック以内"), ("chat", "#6FD39A", "「近くの人と潜る」", "里・組は問わない"), ("ok", "#6FD39A", "みんなが「入る」", "30秒で締め切り"), ("map", "#6FD39A", "そろって入る", "始める層は、いちばん浅い人に")])}
    {cards([("heart", "#F29BB8", "倒れても、起こせる", "仲間がそばでしゃがみ続けると起きる。ひとりのときは1回だけ「ひとり灯」で持ちこたえる"), ("clock", "#C9D0DC", "接続が切れても3分", "戻れば続きから。3分たつと抜けたことに"), ("people", "#5AAAFF", "人数で強さが変わる", "人が多いほど、敵の体力と数が増える。そのぶん倒れても起こしてもらえる")])}
    <p class="note cold"><b>誘われた人は、</b>出てきた画面の「入る」か、チャットに <span class="kbd">/shinsou yes</span>（断るときは <span class="kbd">/shinsou no</span>）。誘えなかった人がいると、誘った人にその理由が出ます。仲間を広く集めたいときは、入口の「仲間を募る」（2分・Discord にも出ます）。</p>
  </div>
</section>

<section class="stratum s-dusk" id="deep-week">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">今週の地図と、毎日の潜り。</h2>
    {cards([("map", "#6E8BFF", "今週の地図", "1週間、みんな同じ形の層。変わりごとが2つ。どこまで行けたかで番付（1人・2人・3人以上）"), ("clock", "#F2B544", "毎日の潜り", "その日みんな同じ形・ひとりで10層まで。1日の1回目だけ、速さが番付に"), ("trophy", "#F29BB8", "番付", "いつもの最深層・今週・今日・先週。入口の看板と「番付」で")])}
    {more("くわしく：層の様子・呪い・祭壇", "<p><b>層の様子</b>6層から、ときどき層に様子がつきます。霧が濃い・群れ・静か・宝の層・灯喰いの層・急ぐ層・呪いの層。良いことと悪いことが、だいたい一緒に来ます。</p><p><b>呪い</b>暗い・重い・脆い・欲深・渇き・目立つ。その回のあいだ続きます。祭壇で受けると、かわりにめずらしい以上の恵み。</p><p><b>主の第3段</b>20層の主から、体力が4分の1を切ると怒って速くなり、「灯消し」を使います。床に琥珀の輪が出たら、輪の中へ逃げこんでください。</p>")}
  </div>
</section>

<section class="stratum s-rock" id="deep-how">
  <div class="edge"></div>
  <div class="wrap">
    <h2 class="disp h2">困ったときの対処法</h2>
    <div class="dp-cmd">
      <dl>
        <dt><span class="kbd">/shinsou</span></dt><dd>入口の画面（入口の広場で）。中で打つと手帳</dd>
        <dt><span class="kbd">/shinsou go</span></dt><dd>入口の広場へ</dd>
        <dt><span class="kbd">/shinsou yes</span> ／ <span class="kbd">no</span></dt><dd>誘いに答える</dd>
        <dt><span class="kbd">/shinsou claim</span></dt><dd>持ち帰りの受け取り待ちを受け取る（持ち物がいっぱいだったとき）</dd>
        <dt><span class="kbd">/shinsou ki</span></dt><dd>灯の樹（実を取る・取り直す）</dd>
        <dt><span class="kbd">/shinsou bougu</span></dt><dd>防具（Lv を上げる・進化）</dd>
        <dt><span class="kbd">/shinsou top</span></dt><dd>番付をチャットに</dd>
      </dl>
    </div>
    {cards([("pad", "#6FD39A", "統合版も同じに遊べる", "画面はフォームで。ひびの壁は右クリックでも壊せます"), ("eye", "#C9D0DC", "ダメージの数字", "入口の画面で、出す・出さないを切りかえ"), ("chat", "#5AAAFF", "おかしいと思ったら", "Discord の相談所へ。預かりが戻らないときも、運営が戻せます")])}
  </div>
</section>'''
