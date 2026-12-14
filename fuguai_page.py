# 不具合の報告（fuguai.html）。中身は受け取り役（Tomoshibara-Project の src/iken・bugs.js）から。
# 見た目と動きは assets/fuguai.css・assets/fuguai.js にまとめ、build.py からはこの body() を呼ぶだけ（ほかのページの作りに触れない）。
import hashlib
import json
import pathlib
from html import escape

ROOT = pathlib.Path(__file__).parent
V = hashlib.sha1((ROOT / "assets" / "fuguai.css").read_bytes() + (ROOT / "assets" / "fuguai.js").read_bytes()).hexdigest()[:8]
TITLE = "不具合の報告｜灯原"
DESC = "灯原で見つけたおかしな動きを知らせる場所。届いた・調べている・直している・直した・直ったの進みと、運営からの答えが、だれでも見られます（Discord でログイン）。"

STEPS = [("new", "届いた"), ("look", "調べている"), ("fix", "直している"), ("done", "直した"), ("live", "直った")]


def body():
    api = json.loads((ROOT / "data" / "iken.json").read_text(encoding="utf-8")).get("api", "")
    flow = "".join(f'<li class="fg-flow-{k}"><i aria-hidden="true"></i><span>{t}</span></li>' for k, t in STEPS)
    seg = lambda v, t: f'<button type="button" data-view="{v}" aria-controls="fg-p-{v}" aria-current="false"><span>{t}</span><em data-n="{v}"></em></button>'
    chip = lambda name, v, t, sub="": (f'<label class="fg-chip"><input type="radio" name="{name}" value="{v}"><span><b>{t}</b>'
                                       + (f'<small>{sub}</small>' if sub else "") + '</span></label>')
    return f'''<div class="hero fg-hero">
  <div class="sky"></div><div class="stars" aria-hidden="true"></div><div class="moon" aria-hidden="true"></div>
  <div class="wrap phead" id="content">
    <p class="ch-big dot">BUG REPORT</p>
    <h1 class="disp h1-sub">不具合の報告</h1>
    <p class="lead">おかしな動きを見つけたら、ここへ。直ったら、この場所に灯りがともります。</p>
    <ol class="fg-flow" aria-label="報告のあとの進み">{flow}</ol>
    <div class="fg-stats" aria-live="polite">
      <div class="fg-stat"><b data-k="all">–</b><span>届いた報告</span></div>
      <div class="fg-stat"><b data-k="open">–</b><span>いま動いている</span></div>
      <div class="fg-stat ok"><b data-k="fixed">–</b><span>直った</span></div>
    </div>
  </div>
</div>

<link rel="stylesheet" href="assets/fuguai.css?v={V}">
<div id="fuguai" data-api="{escape(api)}">
  <div class="wrap">
    <div class="fg-cheer" aria-live="polite" hidden></div>
    <section class="fg-fixed" aria-labelledby="fg-fixed-h" hidden>
      <h2 id="fg-fixed-h" class="fg-mini"><i aria-hidden="true"></i>最近 直ったもの</h2>
      <div class="fg-fixed-row"></div>
    </section>
  </div>

  <div class="fg-bar"><div class="fg-bar-in">
    <nav class="fg-seg" aria-label="場所">{seg("send", "知らせる")}{seg("list", "みんな<span class=\"fg-lg\">の報告</span>")}{seg("mine", "自分<span class=\"fg-lg\">の報告</span>")}<i class="fg-pill" aria-hidden="true"></i></nav>
    <div class="fg-who"></div>
  </div></div>

  <section class="fg-panel" id="fg-p-send" data-view="send" hidden><div class="wrap">
    <header class="fg-ph"><h2 class="disp">何が、おかしかったですか。</h2>
      <p>選ぶだけの段が2つと、ひとことの段が1つ。よくある「わざとこうしている所（仕様）」は、書いている途中にお知らせします。</p></header>
    <div class="fg-done" hidden></div>
    <form class="fg-form" novalidate autocomplete="off">
      <ol class="fg-rail" aria-label="段">
        <li data-step="1"><i>1</i><span>どこで</span></li><li data-step="2"><i>2</i><span>どんな</span></li>
        <li data-step="3"><i>3</i><span>ひとこと</span></li><li data-step="4"><i>4</i><span>送る</span></li>
      </ol>
      <input type="hidden" name="place"><input type="hidden" name="kind">
      <fieldset class="fg-step" data-step="1">
        <legend>どこで起きましたか？</legend>
        <div class="fg-pick" data-pick="place">
          <button type="button" class="fg-pick-btn" aria-expanded="false" aria-controls="fg-pick-place" aria-haspopup="listbox">
            <span class="fg-pick-ic" aria-hidden="true"></span><span class="fg-pick-t"><b>場所を選ぶ</b><small>押すと一覧が出ます</small></span><i class="fg-pick-caret" aria-hidden="true"></i></button>
          <div class="fg-pick-list" id="fg-pick-place" role="listbox" aria-label="起きた場所" hidden></div>
        </div>
      </fieldset>
      <fieldset class="fg-step" data-step="2" hidden>
        <legend>どんな不具合ですか？</legend>
        <div class="fg-pick" data-pick="kind">
          <button type="button" class="fg-pick-btn" aria-expanded="false" aria-controls="fg-pick-kind" aria-haspopup="listbox">
            <span class="fg-pick-ic" aria-hidden="true"></span><span class="fg-pick-t"><b>種類を選ぶ</b><small>押すと一覧が出ます</small></span><i class="fg-pick-caret" aria-hidden="true"></i></button>
          <div class="fg-pick-list" id="fg-pick-kind" role="listbox" aria-label="不具合の種類" hidden></div>
        </div>
      </fieldset>
      <fieldset class="fg-step" data-step="3" hidden>
        <legend>ひとことで教えてください</legend>
        <div class="fg-field"><label for="fg-saw">何が起きましたか<span>5字から</span></label>
          <textarea id="fg-saw" class="fg-in" name="saw" maxlength="400" placeholder="例：店をたたんだのに、置いた自分の姿が消えない"></textarea><i class="fg-cnt" data-for="saw">0 / 400</i></div>
        <div class="fg-maybe" aria-live="polite"></div>
        <div class="fg-field"><label for="fg-did">その前に何をしていましたか<span>なくてもよい・わかる所だけ</span></label>
          <input id="fg-did" class="fg-in" name="did" maxlength="300" placeholder="例：自分の姿を置いたまま店をたたみ、別の店を開いた"></div>
        <div class="fg-row">
          <div class="fg-group" role="radiogroup" aria-label="もう一度起こせるか"><p>もう一度起こせますか</p>{chip("often", "always", "毎回")}{chip("often", "some", "ときどき")}{chip("often", "once", "一度だけ")}{chip("often", "unknown", "わからない")}</div>
          <div class="fg-group" role="radiogroup" aria-label="遊んでいる版"><p>遊んでいる版</p>{chip("ed", "java", "Java 版")}{chip("ed", "bedrock", "統合版")}</div>
        </div>
        <div class="fg-field fg-game"><label for="fg-game">ゲームでの名前<span>なくてもよい・Discord とつないでいれば不要</span></label>
          <input id="fg-game" class="fg-in" name="game" maxlength="17" placeholder="例：Steve_01" spellcheck="false" autocapitalize="off"></div>
        <div class="fg-flags">
          <label class="fg-secret fg-urgent"><input type="checkbox" name="urgent"><span><b>急ぎ</b>
            <small>遊べない・物や灯銭が消える・ずっと続く</small></span></label>
          <label class="fg-secret"><input type="checkbox" name="secret"><span><b>悪用できそう</b>
            <small>物が増える・とばせる など。ほかの人には伏せます</small></span></label>
        </div>
      </fieldset>
      <div class="fg-step" data-step="4" hidden>
        <p class="fg-legend">これで送ります</p>
        <div class="fg-review"></div>
      </div>
      <div class="fg-nav">
        <button type="button" class="fg-back" hidden>← もどる</button>
        <p class="fg-why" aria-live="polite"></p>
        <button type="button" class="fg-next" disabled><span>つぎへ</span></button>
        <button type="submit" class="fg-go" hidden><span>報告を送る</span></button>
      </div>
    </form>
  </div></section>

  <section class="fg-panel" id="fg-p-list" data-view="list" hidden><div class="wrap">
    <header class="fg-ph"><h2 class="disp">いま、どこまで進んでいるか。</h2>
      <p>同じことが起きたら「わたしも」を。数が多いものから先に調べます。</p></header>
    <div class="fg-tools">
      <div class="fg-chips" role="group" aria-label="しぼりこみ">
        <button type="button" data-f="all" aria-pressed="true">すべて<em data-c="all"></em></button>
        <button type="button" data-f="open" aria-pressed="false">動いている<em data-c="open"></em></button>
        <button type="button" data-f="fixed" aria-pressed="false">直った<em data-c="fixed"></em></button>
        <button type="button" data-f="answered" aria-pressed="false">答えたもの<em data-c="answered"></em></button>
      </div>
      <div class="fg-find">
        <select class="fg-in sm" aria-label="場所でしぼる"><option value="">すべての場所</option></select>
        <input class="fg-in sm" type="search" placeholder="ことばでさがす" aria-label="ことばでさがす">
      </div>
    </div>
    <p class="fg-wait">読みこみ中…</p>
    <div class="fg-list" data-list="list"></div>
  </div></section>

  <section class="fg-panel" id="fg-p-mine" data-view="mine" hidden><div class="wrap">
    <header class="fg-ph"><h2 class="disp">あなたが知らせたもの。</h2>
      <p>直ったら、ここで灯ります。運営から「もう少し教えて」と来たら、ここで書き足せます。</p></header>
    <div class="fg-list" data-list="mine"></div>
  </div></section>

  <section class="fg-else" aria-labelledby="fg-else-h"><div class="wrap">
    <h2 id="fg-else-h" class="fg-mini"><i aria-hidden="true"></i>不具合ではないときは</h2>
    <div class="fg-else-row">
      <a class="fg-else-c" href="iken.html#new"><b>こうしてほしい・新しい案</b><span>意見の広場へ。みんなの灯りで、案が育ちます。</span></a>
      <div class="fg-else-c"><b>困りごと・荒らし・人とのこと</b><span>ゲームで <code>/ticket</code>、または Discord の相談所へ。運営と直接話せます。</span></div>
      <a class="fg-else-c" href="start.html#faq"><b>遊び方がわからない</b><span>よくある質問と遊び方のページへ。</span></a>
    </div>
  </div></section>
</div>
<script src="assets/fuguai.js?v={V}" defer></script>'''
