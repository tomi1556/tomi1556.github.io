"""遊び方の最初の一画面。本文へのリンクは JS がなくても使える。"""
from html import escape

# 選ぶ目的、答えの前半・強調、次の行動、本文の目次番号（1始まり）、挿絵
LESSONS = {
    "asobiba": [
        ("遊びに行く", "みんなの遊び場を", "/asobu で探す", "「遊びに行く」で作品を選び、入口まで行くと始められます。", 1, "moyooshi"),
        ("作ってみる", "部品を置くと", "そのまま動く", "自分の灯籠の明かりの中で /asobu →「作る」。ひな形を選んで、上に出る順に置こう。", 2, "lantern"),
        ("しかけを作る", "線でつなぐと", "敵を倒して扉が開く", "3番の道具で「敵」→「扉」の順に押すだけ。もう一度で外れます。", 3, "deep")],
    "lantern": [
        ("1基目を置く", "最初の灯籠は", "拠点の真ん中に", "もらった3基のうち1基で、半径10ブロックを守れます。", 1, "lantern"),
        ("道をつなぐ", "次の灯籠は", "16ブロック以内に", "近くの灯籠と自動でつながり、光の道の上を速く走れます。", 1, "lantern"),
        ("灯籠を作る", "作業台の中央に", "ランタンを置く", "上下にアメジストの欠片、左右に金インゴット。", 2, "lantern")],
    "night": [
        ("昼のうちに", "昼の4分で", "帰る場所を作る", "拠点に灯籠を置こう。夜の24分はベッドで飛ばせません。", 1, "lantern"),
        ("夜になったら", "敵の体力は", "昼の2.5倍", "攻撃力も2倍。危なくなったら灯りの中へ。", 2, "night"),
        ("月が赤い", "7夜に一度の", "朱月の夜", "敵の強さは1.4倍。群れや精鋭も増えます。", 3, "higui")],
    "higui": [
        ("知らせが来た", "方角と距離を見て", "光の道の端へ", "画面下の案内をたどり、灯籠が喰われる前に倒そう。", 1, "higui"),
        ("残り時間", "喰い終わるまで", "何秒ある？", "基本は5秒。道1本で＋5秒、灯りの中の1人で＋3秒。", 2, "night"),
        ("火が青い", "青い火は", "素手で右クリック", "灯し直すと、守りと光の道が戻ります。", 1, "lantern")],
    "buff": [
        ("解放する", "最初は", "かけらを4個", "敵を倒して集め、/tomoshibi buffs で解放しよう。", 3, "buff"),
        ("集める", "精鋭なら", "60%で入手", "灯喰いは35%、夜に強い敵は12%、ふつうの敵は5%。", 2, "higui"),
        ("効かない", "まずは", "灯りの中へ", "Lv1〜3は灯りの中だけ。Lv4からは外でもしばらく続きます。", 4, "lantern")],
    "hiwaza": [
        ("技を探す", "好きな遊びから", "最初の技を選ぶ", "いつもしていることを選ぶと、その道の技と使い方が分かります。", 1, "hiwaza"),
        ("覚える", "レベルが上がると", "技の種が1つ", "/waza の技の木から、覚えたい技を選ぼう。", 2, "buff"),
        ("育てる", "よく遊ぶ3つの道を", "型に選ぶ", "成長が1.5倍に。型は7日に1回変えられます。", 1, "hiwaza")],
    "himon": [
        ("初めての紋", "まずは", "旅立ちの紋を1つ", "高い場所へ飛ぶなら鉤縄、空中で跳ぶなら二段跳び。", 2, "himon"),
        ("紋書を引く", "紋書を引くには", "/himon", "経験値と「引ける回数」を使います。最初は3枚分。", 1, "akashi"),
        ("刻む", "紋書の力を", "道具や防具に", "刻む前に、対象の道具と必要な経験値を確認しよう。", 3, "hiwaza")],
    "fish": [
        ("釣れる魚", "釣り場と時間で", "灯魚を探す", "釣り場と時間を選ぼう。魚ごとに天気や季節の条件もあります。", 2, "fish"),
        ("当たり！", "浮きが沈んだら", "画面の合図を見る", "「巻け！」で竿を使い続け、「ゆるめろ！」で手を止めよう。", 1, "fish"),
        ("ヌシを狙う", "まずは釣り場を", "1か所極める", "季節の魚を除く全種を釣ろう。図鑑は /isaribi から。", 3, "akashi")],
    "akashi": [
        ("始める", "最初の一歩は", "夜を越えること", "達成した実績は /akashi で確認できます。", 1, "night"),
        ("今月の目標", "みんな共通の", "月の実績は6つ", "すべて達成すると、その月の称号がもらえます。", 1, "akashi"),
        ("位を上げる", "実績を集めて", "点をためる", "易は10点、並は25点、難は50点。難しいほど高得点です。", 2, "buff")],
    "more": [
        ("移動する", "二ノ灯から", "灯籠の間を3秒で", "目的地の灯籠に名前をつけよう。ひとつを帰る場所にできます。", 1, "lantern"),
        ("色を変える", "夜祭に5回で", "桜色の灯り", "10回で水縹、20回で若竹。灯りの強さは変わりません。", 2, "more"),
        ("招待する", "友達に", "招待コードを送る", "/tomoshibi invite で確認。友達に7日以内に入力してもらおう。", 3, "musubi")],
    "sato": [
        ("里を開く", "仲間3人で", "里開きへ", "組の「拠点を持つ」で庵へ。里開き後7日以内に礎を納めよう。", 2, "sato"),
        ("土地を広げる", "里灯とつながる", "灯りが里の土地", "里灯から道が切れると、その先の土地が欠けます。", 1, "lantern"),
        ("夜襲に備える", "朱月の夜は", "土地の縁を守る", "民が土地にいると、里には3波、庵には1波の敵が来ます。", 4, "higui")],
    "shoku": [
        ("職を選ぶ", "里での役目を", "5つの職から選ぶ", "建てるなら大工、灯籠を守って土地を広げるなら灯守。", 1, "shoku"),
        ("依頼を受ける", "毎日0時に", "日課が3つ届く", "一人前からは月曜に週課も2つ届きます。", 3, "sato"),
        ("転職する", "新しい職で", "14日以内に6件", "今の依頼を終えるか手放してから奉公へ。転職後60日は変更できません。", 4, "musubi")],
    "musubi": [
        ("組を作る", "仲間の画面で", "「組」を選ぶ", "/nakama で仲間を誘おう。里がなくても12人まで組めます。", 1, "musubi"),
        ("合流する", "相手が承認したら", "近くの灯りへ", "「合流」で相手の近くまで3秒で移動できます。", 1, "lantern"),
        ("品を送る", "留守の友達には", "小包を送る", "品を手紙に添えよう。30日間受け取られなければ戻ります。", 1, "mise")],
    "ichiba": [
        ("買う", "市場で", "「買う」を選ぶ", "/ichiba で欲しい品の札を選ぼう。値段は1組分です。", 3, "ichiba"),
        ("売る", "自分の値段で", "「売ります」を出す", "品と組数、値段を決めよう。売れた分の手数料は5%です。", 4, "mise"),
        ("頼む", "仕事を頼むなら", "お礼を先に預ける", "運搬・建築・手伝いは依頼へ。品を集めたいなら「ほしい札」へ。", 5, "musubi")],
    "mise": [
        ("開店する", "1軒目は無料", "要るのは部屋だけ", "/mise で名前と種類を決め、部屋で「ここを店に」を選ぼう。", 1, "mise"),
        ("部屋を作る", "店の種類で", "必要な物が変わる", "店に必要な物を確認して、部屋にそろえよう。", 2, "sato"),
        ("品を並べる", "売りたい品を", "手に持って帳場へ", "「品を並べる」を選ぼう。その店に合う品だけ持ち込めます。", 1, "ichiba")],
    "moyooshi": [
        ("参加する", "催しを探すなら", "/moyo", "メニュー下段の「催し」からも開けます。Discordからも参加できます。", 1, "moyooshi"),
        ("主催する", "まずは", "日時と会場を決める", "人数・参加費・賞品を決めて公開すると、全体に通知されます。", 2, "musubi"),
        ("賞品を渡す", "順位が決まると", "賞品は自動で届く", "賞品の灯銭や品は市場に預け、分け方を決めておこう。", 3, "akashi")],
    "boss": [
        ("挑む", "はじめの道を", "3段越える", "/boss で開こう。前のボスを倒すと次が開きます。", 2, "boss"),
        ("赤い輪", "足元が赤くなったら", "輪の外へ", "足元を叩く合図です。光ったら突進を横によけよう。", 3, "higui"),
        ("必殺技", "必殺技の予告で", "緑の輪に入る", "輪の中なら、ほとんどダメージを受けません。", 3, "buff")],
    "deep": [
        ("初めて潜る", "入口の広場で", "/shinsou", "持ち物を預け、深層の品で出発。ひとりでも仲間とでも。", 2, "deep"),
        ("暗くなった", "青い火の灯皿で", "油を足す", "油が減ると暗くなり、体力も少しずつ減ります。", 2, "lantern"),
        ("回復したい", "部屋を片付けると", "体力が20%回復", "自然回復はありません。泉や薬、敵が落とす灯の粒も使えます。", 2, "buff")],
    "casino": [
        ("会場へ行く", "はじめの道を", "すべて終える", "/casino を選び、その場で3秒待とう。", 1, "casino"),
        ("遊び方を見る", "台の上にある", "光る看板を確認", "近づくと画面下にも案内が出ます。台を右クリックで開始。", 3, "akashi")],
    "naoshi": [
        ("始める前に", "5つの道が", "Lv50で解放", "/naoshi で見積もりを確認。実行すると技や図鑑の記録が消えます。", 1, "naoshi"),
        ("失うもの", "技と図鑑は", "リセットされる", "道のLv・★・極意、加護のLv、ボス討伐の記録も消えます。", 1, "hiwaza"),
        ("残るもの", "持ち物と里は", "そのまま残る", "実績・位・称号のほか、灯籠や光の道、灯銭も残ります。", 1, "sato")],
}


# 操作だけでは伝わりにくい理由・例・注意を各場面に一つ。図や計算で分かる箇所は重ねない。
NOTES = {
    "asobiba": [
        ("途中で迷ったら", "画面の上のバーに、次にすることが出ます。挑戦をやめるときは /asobu leave。"),
        ("まよったら", "はじめは「アスレチック」か「謎とき」。3〜4つ置けば遊べます。7番で試して、8番の「まとめ」から公開しよう。"),
        ("もう一つ足すなら", "敵の設定で「ボスにする」、扉の奥に「宝箱」。敵 → 宝箱 とつなぐと、倒した人だけが開けられます。")],
    "lantern": (None, None, None),
    "night": [
        ("どこに置く？", "よく使うチェストと作業台が、灯籠から10ブロック以内に入る場所を選ぼう。"),
        ("最初の夜は", "初心者の間は受けるダメージが半分。プレイ5時間か、鉄の防具が一式そろうまで続きます。"),
        ("里にいるなら", "民がいる里では、土地の縁から敵がやってきます。離れた灯籠から見回ろう。")],
    "higui": [
        ("なぜ端から？", "人の近くで、光の道が少ない灯籠ほど狙われます。画面のゲージは、すでに喰われた割合です。"),
        None,
        ("夜明けまで待つと", "火が残っている灯籠とつながっていれば、夜明けに火が移ります。孤立した灯籠は自分で灯し直そう。")],
    "buff": [
        ("どれを選ぶ？", "よく掘る人は「採掘速度」、体力が心配なら「再生」。どちらも灯りの中で力を発揮します。"),
        ("精鋭を見つけたら", "精鋭から得られる経験値は通常の4倍。かけらと経験値を一緒に集められます。"),
        ("レベルが低く見えるとき", "加護の強さには灯籠のつながりも関係します。たとえば一ノ灯では、Lv3を解放していてもLv1です。")],
    "hiwaza": [
        None,
        ("種を使う前に", "石を掘ると「掘の道」、魚を釣ると「釣の道」が育ちます。数値が上がる技の一部は、種なしで覚えられます。"),
        ("選ばなかった道は？", "ほかの道も今まで通り育ちます。型に入れた道は技の待ち時間も10%短くなります。")],
    "himon": [
        ("道具も一緒にもらえる", "鉤縄には釣り竿、二段跳びには革のブーツが付いてきます。最初から道具を用意しなくても使えます。"),
        ("回数を増やすには", "歩いたり掘ったりして遊んだ時間が20分たまると、もう1回引けます。放置中は増えません。"),
        ("どこに置く？", "「刻む」を開き、持ち物から道具と紋書を順に選ぼう。その組み合わせで刻めるか画面に表示されます。")],
    "fish": [
        None,
        ("「来るぞ！」が出たら", "魚が暴れる前ぶれです。次の「巻け！」と「ゆるめろ！」を見分けて、竿を使うか休めるか決めよう。"),
        ("あと何種類？", "釣り竿を持つと、画面の下に今いる釣り場とヌシまでの残りの数が出ます。")],
    "akashi": [
        ("次の目標を決める", "最初の夜を越えたら、次は月が赤くなる朱月の夜に挑んでみよう。難しさが一段上がります。"),
        ("いつ変わる？", "目標は毎月入れ替わります。仲間と同じ6つに挑めるので、まだ終わっていないものを一緒に進めよう。"),
        ("点と称号の違い", "点をためると位が上がります。月ごとの称号が欲しいときは、その月の実績を6つそろえよう。")],
    "more": [
        ("二ノ灯にするには", "灯籠を5基つなげよう。拠点とよく行く場所の両方に名前をつけておくと、行き来が楽になります。"),
        ("友達を招いても増える", "1人招くと白銀、3人で藤、5人で曙。灯りの色を変えても、守れる範囲は同じです。"),
        ("友達に伝えること", "サーバーアドレスと招待コードを一緒に送ろう。受け取った人は /tomoshibi code の後にコードを入力します。")],
    "sato": [
        ("まだ3人いないとき", "庵はひとりでも開けます。先に拠点を作り、仲間がそろってから里開きに進めます。"),
        None,
        ("守るのは灯籠", "建物は壊れません。灯籠が喰われると道が切れるので、里灯と外側を結ぶ灯籠を優先しよう。")],
    "shoku": [
        ("技との違い", "技は自分の遊びで育ち、職は里での役割を担うと育ちます。職の経験は依頼から7割、行動から3割です。"),
        ("依頼の中身は？", "里に足りないものから、自分の職に合う仕事が届きます。まずは今日の依頼を1つ選ぼう。"),
        ("前の職はどうなる？", "新しい職は見習いからです。前の職で積んだ経験と位は残るので、後から戻れます。")],
    "musubi": [
        ("組を作ると", "離れていても仲間の方角と体力が分かります。組だけのチャットと、みんなで使える箱も開けます。"),
        ("どこに着く？", "移動先は相手の近くにある灯りです。合流後は、組の画面で仲間の方角を確認しよう。"),
        ("相手がいないときも", "手紙は相手が遊んでいない間にも届きます。メッセージだけなら、品を付ける必要はありません。")],
    "ichiba": [
        None, None,
        ("お礼が渡るタイミング", "引き受けた人が仕事を終えたら、内容を確認して「受け取る」を押そう。預けたお礼が相手に渡ります。")],
    "mise": [
        ("次にすること", "売り台にするブロックを決め、品を作って店を開けよう。迷ったら帳場の光っている札を選びます。"),
        ("たとえば食べ物屋なら", "かまど、焚き火、燻製器が使えます。不足している物は店の画面に「×」で表示されます。"),
        ("どこで買える？", "売り買いできるのは店の部屋の中だけです。買った品の効果は、店を出ても使えます。")],
    "moyooshi": [
        ("参加する前に", "日時・会場・参加費を確かめよう。開催が近づくと参加者に知らせが届きます。"),
        ("遊び方は自由", "たとえば建築のお題を出して見せ合う会も開けます。集合場所と、何をするかを先に決めておこう。"),
        ("分け方の例", "上位3人で分けると、1位が60%、2位が30%、3位が10%。1位だけに渡すこともできます。")],
    "boss": [
        ("ひとりでも大丈夫？", "ひとりでも、近くの仲間と組んでも挑めます。倒れたらその回は負けですが、持ち物は落としません。"),
        ("青い印が出たら", "青い印には雷が落ちます。赤い輪と同じように、印の外まで移動しよう。"),
        ("白い輪との見分け方", "白く広がる輪は跳んでよける合図です。必殺技で逃げ込む場所は緑の輪です。")],
    "deep": [
        ("最初の区切り", "部屋の敵を倒すと扉が開きます。最初は5層の休み場を目指そう。10層には区域の主が待っています。"),
        ("体力が減る前に", "持ち灯の油は明るさを保つためのもの。暗くなったら、次の部屋に進む前に灯皿を探そう。"),
        ("次の層まで進めると", "層を抜けたときにも体力が30%戻ります。途中で足りなくなったら泉や薬を使おう。")],
    "casino": [
        ("元の場所に戻るには", "入口の上の絵を右クリックするか、もう一度 /casino を使います。"),
        ("台の場所", "両わきにスロット、中央に大輪、いちばん奥に灯魚レースがあります。")],
    "naoshi": [
        ("何がもらえる？", "育てた分が「熾」に変わり、1,200熾で灯宝を1つ選べます。確定前に見積もりと失うものを確認しよう。"),
        ("図鑑と持ち物の違い", "灯魚と紋の図鑑はリセットされます。道具に刻んだ紋やボスの品は手元に残ります。"),
        ("もう一度育てるとき", "灯し直すたびに道の成長が10%速くなります。上限は合計30%です。")],
}


def _lantern(i, lamp, recipe):
    if i == 0:
        return f'''<svg class="diagram" viewBox="0 0 720 310" role="img" aria-label="灯籠が中心にあると、周囲10ブロックが守りの範囲に入ります">
<defs>
<radialGradient id="protection">
<stop stop-color="#ffcf63" stop-opacity=".06"/>
<stop offset="1" stop-color="#ffb547" stop-opacity=".4"/>
</radialGradient>
</defs>
<ellipse cx="360" cy="190" rx="321" ry="100" stroke="#ffe199" stroke-width="2.5" stroke-dasharray="8 6" fill="url(#protection)"/>
<image href="{lamp}" width="280" height="210" x="214" y="59"/>
<path d="M360 200H674m0 -10v20" fill="none" stroke="#ffe6ae" stroke-width="3"/>
<rect x="481" y="133" width="184" height="50" rx="12" fill="#0b1429"/>
<text x="573" y="167" text-anchor="middle" font-size="25" fill="#ffe7a9">10ブロック</text>
</svg>''', '<aside class="field-note"><h3>置く場所に迷ったら</h3><p>作業台とチェストが灯りの中に入る位置がおすすめです。壊して回収すれば、何度でも置き直せます。</p></aside>'
    if i == 1:
        return f'''<svg id="move" class="diagram" viewBox="0 0 1000 340" role="img" aria-label="2基の灯籠を結ぶ光の道">
<defs><linearGradient id="block" x2="0" y2="100%"><stop stop-color="#ffda78"/><stop offset=".55" stop-color="#fff6b7"/><stop offset="1" stop-color="#ffbd4c"/></linearGradient></defs>
<g id="walk"><path id="rim" d="M260 161H740V204H260Z" fill="#b65d34"/><path id="tiles" d="M260 161H740V196H260Z" fill="url(#block)" stroke="#ffe1a1" stroke-width="2"/><path id="glint" fill="none" stroke="#fffde4" stroke-width="4" stroke-dasharray="8 64"/></g>
<path id="gap" stroke="#ffb6a2" stroke-width="4" stroke-dasharray="8 10" fill="none"/>
<image id="one" href="{lamp}" width="280" height="210" x="114" y="44"/><image id="two" href="{lamp}" width="280" height="210" x="594" y="44"/>
<path id="shade" fill="none" stroke="#0b1429" opacity=".65" stroke-width="5"/><path id="brace" fill="none" stroke="#ffe6b6" stroke-width="2" opacity=".87"/>
<text id="measure" stroke="#0b1429" stroke-width="9" stroke-linejoin="round" paint-order="stroke" text-anchor="middle" x="500" y="294" class="disp" font-size="25" fill="#ffebb6">16 ブロック</text>
</svg>''', '''
<div class="lesson-status" role="status"><span id="feedback">光の道がつながる</span></div>
<div class="lesson-range"><button aria-label="1ブロック近づける" id="minus">−</button><input type="range" id="distance" min="8" max="24" value="16" aria-label="灯籠の間隔（ブロック）"><button aria-label="1ブロック離す" id="plus">＋</button></div>
<p id="hint" class="lesson-hint">＋を押して、17ブロックを試そう</p><button id="fix" hidden>16ブロックに戻す</button>
'''
    return (f'<div class="lesson-craft">{recipe}<span>→</span><img src="{lamp}" width="280" height="210" alt="灯籠"></div>',
            '<aside class="field-note"><h3>用意するもの</h3><p>アメジストの欠片2個、金インゴット2個、ランタン1個。普通のランタンだけでは拠点は守れません。</p></aside>')


def _fish(hw):
    import json
    options = "".join(f'<option value="{g["id"]}"{" selected" if g["id"]=="pond" else ""}>{escape(g["name"])}</option>'
                      for g in hw["grounds"])
    # 図鑑で名前を伏せている魚の ID は出力しない。
    rows = [[f["ground"], f["name"], f["when"], f["id"] if f["name"] else "", f["nushi"]]
            for f in hw["fish"] if f["ground"]]
    data = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    return f'''<div class="lesson-fish">
      <label>釣り場<select id="pond">{options}</select></label>
      <label>時間帯<select id="hour"><option value="">指定なし</option><option>昼</option><option>夜</option><option>夜明け</option><option>夕暮れ</option></select></label>
      </div><div class="catch"><p id="catch-count" role="status"></p><ul id="catch-list"></ul>
      <button id="all-fish" hidden></button></div><script type="application/json" id="fish-data">{data}</script>'''


def _skills(hw):
    names = ["灯りを使う", "夜を歩く", "鉱石を掘る", "木を切る", "作物を収穫", "魚を釣る", "箱を整頓", "旅をする", "動物を育てる", "経験値を集める"]
    options, panels = [], []
    tips = dict(light="松明やランタンを手に持つと、周囲が明るくなります。", night="気力を使って暗闇を見通せます。",
                mine="しゃがんで同じ鉱石をまとめ掘り。灯りの外では1個につき気力を1消費。",
                wood="しゃがんで幹を切ると、木を丸ごと切り倒せます。", farm="実った作物をクワで右クリックして、まとめて収穫。",
                fish="魚がかかるまでの時間が短くなります。", craft="しゃがんで素手で箱を左クリックすると整頓できます。",
                travel="歩く速さと走る速さが上がります。", ranch="動物を殖やすと、ときどき双子が生まれます。",
                arcane="手に入る経験値が増えます。")
    for path, name in zip(hw["paths"], names, strict=True):
        key, n = path["id"], path["nodes"][0]
        options.append(f'<option value="{key}"{" selected" if key=="mine" else ""}>{name}</option>')
        panels.append(f'''<div data-skill="{key}" hidden>
          <b>{path["name"]}　/　{n["name"]}</b>
          <p>{escape(tips[key])}</p>
          <a href="wiki-{key}.html#{n["id"]}">Lv{n["req"][0]}から　{escape(n["effect"][0])}　›</a></div>''')
    return f'''<label>やりたいこと<select id="skill">{"".join(options)}</select></label>
      <div class="lesson-skills" aria-live="polite">{"".join(panels)}</div>'''


def _select(label, key, choices, unit=""):
    options = "".join(f'<option value="{n}">{n}{unit}</option>' for n in choices)
    return f'<label>{label}<select id="{key}">{options}</select></label>'


def _skill_stage(art):
    # 3×3 のうち中心を除く同じ鉱石8個。掘る様子を順に見せる。
    vein = "".join(f'<use href="#ore-block" x="{140+32*(x-y)}" y="{94+15*(x+y)}" style="--i:{x+3*y}"/>'
                   for x in range(3) for y in range(3) if (x,y) != (1,1))
    mine = f'''<svg class="lesson-art" viewBox="0 0 280 210" aria-hidden="true">
      <defs><g id="ore-block">
        <path d="M-31 0 0 15 0 40-31 25Z" fill="#5b6080"/>
        <path d="M0 15 31 0 31 25 0 40Z" fill="#323750"/>
        <path d="M-31 0 0 -15 31 0 0 15Z" fill="#9d9ab4"/>
        <path d="M-16 0l8-4 7 4-8 4zm17-6 7-3 7 3-7 4zm-2 12 6-3 7 3-7 3z" fill="#fff2a0"/>
        <path d="M-21 12l8 4v6l-8-4zm6 12 6 3v5l-6-3zM10 16l7-3v6l-7 3z" fill="#ffb353"/>
      </g></defs>
      {art("rock","ore-ground").replace('<svg ', '<svg width="280" height="210" ')}
      <g class="vein">{vein}</g></svg>'''
    pictures = dict(light="lantern", night="night", wood="hiwaza", farm="sato", fish="fish",
                    craft="mise", travel="more", ranch="musubi", arcane="buff")
    return ''.join(f'<div class="skill-stage" data-show="{key}" {"" if key=="mine" else "hidden"}>'
                   f'{mine if key=="mine" else art(icon, "lesson-art")}<i></i><i></i><i></i></div>'
                   for key, icon in [("mine", None), *pictures.items()])


def _exercise(key, i, hw):
    if key == "fish" and not i:
        return _fish(hw)
    if key == "hiwaza" and not i:
        return _skills(hw)
    if key == "ichiba" and i < 2:
        prefix = "sale-" if i else ""
        return (f'<p>1組100銭で試す　·　{ "手数料は売れた分の5%" if i else "品の総数は1組の数 × 組数" }</p>{_select("1組の数", prefix+"size", [1,8,16,32,64], "個")}'
                f'{_select("組数", prefix+"sets", range(1,11), "組")}<output id="{prefix}bill"></output>')
    if key == "higui" and i == 1:
        return (_select("光の道", "roads", range(7), "本") + _select("灯りの中", "people", range(11), "人")
                + '<output id="seconds"></output>')
    if key == "sato" and i == 1:
        return '<p>地図のマスに灯籠を置くと、里の土地の広がりを確認できます。</p><a class="map-jump" href="wiki-guide-sato.html#land-demo">地図に灯籠を置いてみる ›</a>'
    return ""


def render(c, anchors, labels, art, hw, lamp, recipe, wiki):
    key = c["id"]
    tabs, panels = [], []
    for i, (lesson, note) in enumerate(zip(LESSONS[key], NOTES[key], strict=True)):
        label, title, focus, lead, num, picture = lesson
        anchor = anchors[num-1]
        first = i == (1 if key == "lantern" else 0)
        tabs.append(f'<a href="{wiki}#{anchor}" aria-controls="lesson-{i}">{label}</a>')
        if key == "lantern":
            scene, tool = _lantern(i, lamp, recipe)
        else:
            scene, tool = art(picture, "lesson-art"), _exercise(key, i, hw)
        if key == "hiwaza" and i == 0:
            scene = _skill_stage(art)
        if key == "sato" and i == 1:
            scene = art("sato", "lesson-art") + scene
        if note:
            tool = f'<aside class="field-note"><h3>{note[0]}</h3><p>{note[1]}</p></aside>'
        if key == "asobiba":
            example, name = [("modes", "6つの遊び方"), ("link", "組み合わせの例"), ("money", "公開したあと")][i]
            tool += f'<a class="map-jump" href="{wiki}#{example}">{name} ›</a>'
        panels.append(f'''<div id="lesson-{i}" class="lesson-panel" {"" if first else "hidden"}>
          <div class="lesson-world"><h2 class="disp">{title}<em>{focus}</em></h2>
            {f"<p>{lead}</p>" if lead else ""}<div class="lesson-scene">{scene}</div></div>
          <div class="lesson-tools">{tool}</div>
          <a class="lesson-more" href="{wiki}#{anchor}"><span>くわしく</span>{labels[num-1]}を見る ›</a>
        </div>''')
    more = ('<a href="asobiba-wiki.html">攻略Wiki ›</a>' if key == "asobiba" else
            '<a href="wiki-guide.html">くわしく<span>探す</span> ›</a>')
    return f'''<div class="lesson" id="content" data-lesson="{key}" data-wiki="{wiki}">
      <div class="stars" aria-hidden="true"></div>
      <div class="lesson-head"><a href="guide.html">‹ 遊び方</a><h1>{c["t"]}</h1>{more}</div>
      <nav class="lesson-tabs" aria-label="目的を選ぶ">{"".join(tabs)}</nav>
      {"".join(panels)}
    </div>'''
