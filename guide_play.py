"""遊び方の最初の一画面。本文へのリンクは JS がなくても使える。"""
from html import escape

# 選ぶ目的、答えの前半・強調、次の行動、本文の目次番号（1始まり）、挿絵
LESSONS = {
    "lantern": [
        ("1基目を置く", "最初の灯籠は", "拠点の真ん中に", "最初にもらう3基のうち、1基を置こう。半径10ブロックが守られます。", 1, "lantern"),
        ("道をつなぐ", "次の灯籠は", "16ブロック以内に", "光の道が自動でつながり、道の上を速く走れます。", 1, "lantern"),
        ("灯籠を作る", "作業台の中央に", "ランタンを置く", "上下にアメジストの欠片、左右に金インゴットを置こう。", 2, "lantern")],
    "night": [
        ("昼のうちに", "昼の4分で", "帰る場所を作る", "最初に拠点へ灯籠を置こう。夜は24分続き、ベッドでは飛ばせません。", 1, "lantern"),
        ("夜になったら", "敵の体力は", "昼の2.5倍", "攻撃力も2倍。危なくなったら、灯籠の明かりに戻ろう。", 2, "night"),
        ("月が赤い", "7夜に一度の", "朱月の夜", "敵の強さが1.4倍に。群れや精鋭も増えるので、仲間と備えよう。", 3, "higui")],
    "higui": [
        ("知らせが来た", "方角と距離を見て", "光の道の端へ", "画面下の案内を頼りに急ごう。灯籠が喰われる前に灯喰いを倒せば守れます。", 1, "higui"),
        ("残り時間", "喰い終わるまで", "何秒ある？", "基本は5秒。光の道1本につき5秒、灯りの中の1人につき3秒延びます。", 2, "night"),
        ("火が青い", "青い火は", "素手で右クリック", "灯し直せば、止まっていた守りと光の道が戻ります。", 1, "lantern")],
    "buff": [
        ("解放する", "最初は", "かけらを4個", "敵が落とすかけらを集めて、/tomoshibibuffs で加護を解放しよう。", 3, "buff"),
        ("集める", "精鋭なら", "60%で入手", "灯喰いは35%、夜に強い敵は12%、ふつうの敵は5%でかけらを落とします。", 2, "higui"),
        ("効かない", "まずは", "灯りの中へ", "Lv1〜3の加護が働くのは灯りの中だけ。Lv4からは外でもしばらく続きます。", 4, "lantern")],
    "hiwaza": [
        ("技を探す", "好きな遊びから", "最初の技を選ぶ", "やりたいことを選んで、技の使い方を見てみよう。", 1, "hiwaza"),
        ("覚える", "レベルが上がると", "技の種が1つ", "ゲーム内で /waza を開き、技の木から覚えたい技を選ぼう。", 2, "buff"),
        ("育てる", "よく遊ぶ3つの道を", "型に選ぶ", "選んだ道は育ちが1.5倍に。型は7日に1回変更できます。", 1, "hiwaza")],
    "himon": [
        ("初めての紋", "まずは", "旅立ちの紋を1つ", "高い所へ行くなら鉤縄、空中でもう一度跳ぶなら二段跳びがおすすめです。", 2, "himon"),
        ("紋書を引く", "紋書を引くには", "/himon", "経験値と「引ける回数」が必要です。最初は3枚分あります。", 1, "akashi"),
        ("刻む", "紋書の力を", "道具や防具に", "刻むときにも経験値が必要です。先に対象の道具と必要なレベルを確認しよう。", 3, "hiwaza")],
    "fish": [
        ("釣れる魚", "釣り場と時間で", "灯魚を探す", "天気や季節の条件は、魚の名前の横に表示します。", 2, "fish"),
        ("当たり！", "浮きが沈んだら", "画面の合図を見る", "「巻け！」なら竿を使い続け、「ゆるめろ！」なら手を止めよう。", 1, "fish"),
        ("ヌシを狙う", "まずは釣り場を", "1か所極める", "季節の魚を除いて、その場所の魚をすべて釣ろう。図鑑は /isaribi で開けます。", 3, "akashi")],
    "akashi": [
        ("始める", "最初の一歩は", "夜を越えること", "達成した実績は /akashi で確認できます。いつもの遊びが記録に残ります。", 1, "night"),
        ("今月の目標", "みんな共通の", "月の実績は6つ", "その月の実績を全部そろえると、月ごとの称号が手に入ります。", 1, "akashi"),
        ("位を上げる", "実績を集めて", "点をためる", "難しい実績ほど高得点。易は10点、並は25点、難は50点です。", 2, "buff")],
    "more": [
        ("移動する", "二ノ灯から", "灯籠の間を3秒で", "目的地の灯籠に名前をつけよう。ひとつを帰る場所に決めておけます。", 1, "lantern"),
        ("色を変える", "夜祭に5回で", "桜色の灯り", "10回で水縹、20回で若竹。色を変えても灯りの強さは変わりません。", 2, "more"),
        ("招待する", "友達に", "招待コードを送る", "/tomoshibiinvite でコードを確認。友達に7日以内に入力してもらおう。", 3, "musubi")],
    "sato": [
        ("里を開く", "仲間3人で", "里開きへ", "仲間の画面で組を作り、「拠点を持つ」で庵を開こう。里開きが始まったら7日以内に礎を納めます。", 2, "sato"),
        ("土地を広げる", "里灯とつながる", "灯りが里の土地", "地図のマスに灯籠を置いてみよう。道が切れると、その先の土地が欠けます。", 1, "lantern"),
        ("夜襲に備える", "朱月の夜は", "土地の縁を守る", "民が土地にいると夜襲が来ます。里は3波、庵は1波。灯籠を守ろう。", 4, "higui")],
    "shoku": [
        ("職を選ぶ", "里での役目を", "5つの職から選ぶ", "道や建物を作るなら大工、灯籠を守って土地を広げるなら灯守がおすすめ。", 1, "shoku"),
        ("依頼を受ける", "毎日0時に", "日課が3つ届く", "自分の職に合った依頼から始めよう。一人前からは月曜に週課も2つ届きます。", 3, "sato"),
        ("転職する", "新しい職で", "14日以内に6件", "今の依頼を終えるか手放してから、転職先の奉公の依頼を果たそう。転職後60日は変更できません。", 4, "musubi")],
    "musubi": [
        ("組を作る", "仲間の画面で", "「組」を選ぶ", "/nakama から今いる仲間を誘おう。里に入っていなくても12人まで組めます。", 1, "musubi"),
        ("合流する", "相手が承認したら", "近くの灯りへ", "「合流」で相手の近くに移動できます。移動にかかる時間は3秒です。", 1, "lantern"),
        ("品を送る", "留守の友達には", "小包を送る", "手紙に品を添えよう。30日間受け取られなければ、送り主に戻ります。", 1, "mise")],
    "ichiba": [
        ("買う", "市場で", "「買う」を選ぶ", "/ichiba を開き、欲しい品の札を選ぼう。値段は1組分です。", 3, "ichiba"),
        ("売る", "自分の値段で", "「売ります」を出す", "持ち物から品を選び、1組の数、組数、値段を決めます。売れた分の手数料は5%です。", 4, "mise"),
        ("頼む", "仕事を頼むなら", "お礼を先に預ける", "運ぶ、建てる・直す、手伝うの3種類。品を集めたいときは「ほしい札」を使おう。", 5, "musubi")],
    "mise": [
        ("開店する", "開店には", "部屋と300銭", "/mise で名前と種類を決めよう。部屋の中で「ここを店に」を選びます。", 1, "mise"),
        ("部屋を作る", "店の種類で", "必要な物が変わる", "開きたい店の材料を確認してから、部屋の中に必要な物をそろえよう。", 2, "sato"),
        ("品を並べる", "売りたい品を", "手に持って帳場へ", "「品を並べる」を選ぼう。持ち込めるのはその店に合う品だけです。", 1, "ichiba")],
    "moyooshi": [
        ("参加する", "催しを探すなら", "/moyo", "メニューのいちばん下にある「催し」からも開けます。参加はゲームかDiscordから。", 1, "moyooshi"),
        ("主催する", "まずは", "日時と会場を決める", "人数・参加費・賞品を決めて公開すると、ゲーム内とDiscordに知らせが届きます。", 2, "musubi"),
        ("賞品を渡す", "順位が決まると", "賞品は自動で届く", "灯銭や品は先に市場が預かります。開催前に分け方を決めておこう。", 3, "akashi")],
    "boss": [
        ("挑む", "はじめの道を", "3段越える", "メニューの「ボス」か /boss で開こう。前のボスを倒すと次が開きます。", 2, "boss"),
        ("赤い輪", "足元が赤くなったら", "輪の外へ", "足元を叩く攻撃の予告です。光ったときは突進が来るので横へよけよう。", 3, "higui"),
        ("必殺技", "必殺技の予告で", "緑の輪に入る", "緑の輪の中なら、ほとんどダメージを受けません。", 3, "buff")],
    "deep": [
        ("初めて潜る", "入口の広場で", "/shinsou", "ひとりでも仲間とでも出発できます。持ち物を預けたら、深層の品で進もう。", 2, "deep"),
        ("暗くなった", "青い火の灯皿で", "油を足す", "持ち灯の油が減ると暗くなり、体力も少しずつ減っていきます。", 2, "lantern"),
        ("回復したい", "部屋を片付けると", "体力が20%回復", "体力は自然には戻りません。泉や薬を使ったり、敵が落とす灯の粒を拾おう。", 2, "buff")],
    "casino": [
        ("会場へ行く", "はじめの道を", "すべて終える", "メニューの「カジノの会場へ」か /casino を選び、3秒間その場で待とう。", 1, "casino"),
        ("遊び方を見る", "台の上にある", "光る看板を確認", "台に近づくと画面の下にも案内が出ます。遊びたい台を右クリックして始めます。", 3, "akashi")],
    "naoshi": [
        ("始める前に", "5つの道が", "Lv50で解放", "ゲーム内の /naoshi で見積もりを確認。実行すると、育てた技や図鑑の記録が消えます。", 1, "naoshi"),
        ("失うもの", "技と図鑑は", "リセットされる", "道のLv・★・極意・技、灯魚と紋の図鑑、倒したボス、加護のLvが消えます。", 1, "hiwaza"),
        ("残るもの", "持ち物と里は", "そのまま残る", "実績・位・称号・灯籠と光の道・灯銭も残ります。持ち物には刻んだ紋やボスの品も含みます。", 1, "sato")],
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
</svg>''', '<p>壊して回収すれば、別の場所に置き直せます。</p>'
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
            '<p>アメジストの欠片 ×2　金インゴット ×2　ランタン ×1</p>')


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
    for path, name in zip(hw["paths"], names, strict=True):
        key, n = path["id"], path["nodes"][0]
        options.append(f'<option value="{key}"{" selected" if key=="mine" else ""}>{name}</option>')
        panels.append(f'''<div data-skill="{key}" hidden>
          <b>{path["name"]}　/　{n["name"]}</b>
          <p>{escape("".join(n["desc"]))}</p>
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
        return (f'<p>取引の練習　·　1組100銭の例</p>{_select("1組の数", prefix+"size", [1,8,16,32,64], "個")}'
                f'{_select("組数", prefix+"sets", range(1,11), "組")}<output id="{prefix}bill"></output>')
    if key == "higui" and i == 1:
        return (_select("光の道", "roads", range(7), "本") + _select("灯りの中", "people", range(11), "人")
                + '<output id="seconds"></output>')
    if key == "sato" and i == 1:
        return '<a class="map-jump" href="#land-demo">地図に灯籠を置いてみる ↓</a>'
    return ""


def render(c, anchors, labels, art, hw, lamp, recipe):
    key = c["id"]
    tabs, panels = [], []
    for i, (label, title, focus, lead, num, picture) in enumerate(LESSONS[key]):
        anchor = anchors[num-1]
        first = i == (1 if key == "lantern" else 0)
        tabs.append(f'<a href="#{anchor}" aria-controls="lesson-{i}">{label}</a>')
        if key == "lantern":
            scene, tool = _lantern(i, lamp, recipe)
        else:
            scene, tool = art(picture, "lesson-art"), _exercise(key, i, hw)
        if key == "hiwaza" and i == 0:
            scene = _skill_stage(art)
        if key == "sato" and i == 1:
            scene = art("sato", "lesson-art") + scene
        panels.append(f'''<div id="lesson-{i}" class="lesson-panel" {"" if first else "hidden"}>
          <div class="lesson-world"><h2 class="disp">{title}<em>{focus}</em></h2>
            <p>{lead}</p><div class="lesson-scene">{scene}</div></div>
          {f'<div class="lesson-tools">{tool}</div>' if tool else ""}
          <a class="lesson-more" href="#{anchor}">{labels[num-1]}を詳しく見る ↓</a>
        </div>''')
    return f'''<div class="lesson" id="content" data-lesson="{key}">
      <div class="stars" aria-hidden="true"></div>
      <div class="lesson-head"><a href="guide.html">‹ 遊び方</a><h1>{c["t"]}</h1><a href="#chapter-notes">章の目次 ↓</a></div>
      <nav class="lesson-tabs" aria-label="目的を選ぶ">{"".join(tabs)}</nav>
      {"".join(panels)}
    </div>'''
