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
    <p class="lead">起きたことを運営に伝えて、修正の進み具合を確認できます。</p>

  </div>
</div>

<link rel="stylesheet" href="assets/fuguai.css?v={V}">
<div id="fuguai" data-api="{escape(api)}">
  <div class="wrap">
    <div class="fg-cheer" aria-live="polite" hidden></div>
  </div>

  <div class="pl-error" role="alert" hidden><span>報告を読み込めませんでした。</span><button type="button">再読み込み</button></div>
  <div class="fg-bar"><div class="fg-bar-in">
    <nav class="fg-seg" aria-label="報告メニュー">{seg("send", "報告する")}{seg("list", "報告一覧")}{seg("mine", "自分の報告")}<i class="fg-pill" aria-hidden="true"></i></nav>
  </div></div>
  <div class="fg-who pl-account"></div>

  <section class="fg-panel" id="fg-p-send" data-view="send" hidden><div class="wrap">
    <div class="fg-done" hidden></div>
    <form class="fg-form" novalidate autocomplete="off">
      <h2 class="sr">不具合を報告する</h2>
      <ol class="fg-rail" aria-label="報告の手順">
        <li data-step="1"><button type="button"><i>1</i><span>場所</span></button></li><li data-step="2"><button type="button"><i>2</i><span>種類</span></button></li>
        <li data-step="3"><button type="button"><i>3</i><span>内容</span></button></li><li data-step="4"><button type="button"><i>4</i><span>確認</span></button></li>
      </ol>
      <p class="fg-context" hidden></p>
      <input type="hidden" name="place"><input type="hidden" name="kind">
      <fieldset class="fg-step" data-step="1">
        <legend>どこで起きましたか？</legend>
        <div class="fg-pick" data-pick="place">
          <button type="button" class="fg-pick-btn" aria-expanded="false" aria-controls="fg-pick-place" aria-haspopup="listbox">
            <span class="fg-pick-ic" aria-hidden="true"></span><span class="fg-pick-t"><b>場所を選ぶ</b><small>一覧から選ぶと次に進みます</small></span><i class="fg-pick-caret" aria-hidden="true"></i></button>
          <div class="fg-pick-list" id="fg-pick-place" role="listbox" aria-label="起きた場所" hidden></div>
        </div>
      </fieldset>
      <fieldset class="fg-step" data-step="2" hidden>
        <legend>どんな不具合ですか？</legend>
        <div class="fg-pick" data-pick="kind">
          <button type="button" class="fg-pick-btn" aria-expanded="false" aria-controls="fg-pick-kind" aria-haspopup="listbox">
            <span class="fg-pick-ic" aria-hidden="true"></span><span class="fg-pick-t"><b>種類を選ぶ</b><small>一覧から選ぶと次に進みます</small></span><i class="fg-pick-caret" aria-hidden="true"></i></button>
          <div class="fg-pick-list" id="fg-pick-kind" role="listbox" aria-label="不具合の種類" hidden></div>
        </div>
      </fieldset>
      <fieldset class="fg-step" data-step="3" hidden>
        <legend>何が起きましたか？</legend>
        <div class="fg-field"><label for="fg-saw">不具合の内容<span>必須・5〜400字</span></label>
          <textarea id="fg-saw" required minlength="5" class="fg-in" name="saw" maxlength="400" placeholder="例：店をたたんだのに、置いた自分の姿が消えない"></textarea><i class="fg-cnt" data-for="saw">0 / 400</i></div>
        <div class="fg-maybe" aria-live="polite"></div>
        <details class="fg-extra"><summary>状況を補足する<span>任意</span></summary>
        <div class="fg-field"><label for="fg-did">その前に何をしていましたか</label>
          <input id="fg-did" class="fg-in" name="did" maxlength="300" placeholder="例：自分の姿を置いたまま店をたたみ、別の店を開いた"></div>
        <div class="fg-row">
          <div class="fg-group" role="radiogroup" aria-label="もう一度起こせるか"><p>もう一度起こせますか</p>{chip("often", "always", "毎回")}{chip("often", "some", "ときどき")}{chip("often", "once", "一度だけ")}{chip("often", "unknown", "わからない")}</div>
          <div class="fg-group" role="radiogroup" aria-label="遊んでいる版"><p>遊んでいる版</p>{chip("ed", "java", "Java 版")}{chip("ed", "bedrock", "統合版")}</div>
        </div>
        <div class="fg-field fg-game"><label for="fg-game">ゲームでの名前<span>Discord 連携済みなら不要</span></label>
          <input id="fg-game" class="fg-in" name="game" maxlength="17" placeholder="例：Steve_01" spellcheck="false" autocapitalize="off"></div>
        </details>
        <div class="fg-flags">
          <label class="fg-secret fg-urgent"><input type="checkbox" name="urgent"><span><b>急ぎ</b>
            <small>遊べない・物や灯銭が消える・ずっと続く</small></span></label>
          <label class="fg-secret"><input type="checkbox" name="secret"><span><b>悪用できそう</b>
            <small>物が増える・とばせる など。ほかの人には伏せます</small></span></label>
        </div>
      </fieldset>
      <div class="fg-step" data-step="4" hidden>
        <p class="fg-legend" tabindex="-1">報告内容の確認</p>
        <div class="fg-review"></div>
      </div>
      <div class="fg-nav">
        <button type="button" class="fg-back" hidden>← もどる</button>
        <p class="fg-why" aria-live="polite"></p>
        <button type="button" class="fg-next" hidden disabled><span>次へ</span></button>
        <button type="submit" class="fg-go" hidden><span>報告を送る</span></button>
      </div>
      <p class="pl-feedback" role="status"></p>
    </form>
  </div></section>

  <section class="fg-panel" id="fg-p-list" data-view="list" hidden><div class="wrap">
    <header class="fg-ph"><h2 class="disp">みんなの報告</h2>
      <p>同じことが起きたら「わたしも」を。数が多いものから先に調べます。</p></header>
    <ol class="fg-flow" aria-label="報告のあとの進み">{flow}</ol>
    <div class="fg-stats" aria-live="polite">
      <div class="fg-stat"><b data-k="all">–</b><span>報告総数</span></div>
      <div class="fg-stat"><b data-k="open">–</b><span>対応中</span></div>
      <div class="fg-stat ok"><b data-k="fixed">–</b><span>直った</span></div>
    </div>
    <div class="fg-tools">
      <div class="fg-chips" role="group" aria-label="しぼりこみ">
        <button type="button" data-f="all" aria-pressed="true">すべて<em data-c="all"></em></button>
        <button type="button" data-f="open" aria-pressed="false">対応中<em data-c="open"></em></button>
        <button type="button" data-f="fixed" aria-pressed="false">直った<em data-c="fixed"></em></button>
        <button type="button" data-f="answered" aria-pressed="false">回答済み<em data-c="answered"></em></button>
      </div>
      <div class="fg-find">
        <select class="fg-in sm" aria-label="場所でしぼる"><option value="">すべての場所</option></select>
        <input class="fg-in sm" type="search" placeholder="ことばでさがす" aria-label="ことばでさがす">
      </div>
    </div>
    <p class="fg-wait">読みこみ中…</p>
    <div class="fg-list" data-list="list"></div>
    <section class="fg-fixed" aria-labelledby="fg-fixed-h" hidden>
      <h2 id="fg-fixed-h" class="fg-mini"><i aria-hidden="true"></i>最近 直ったもの</h2>
      <div class="fg-fixed-row"></div>
    </section>
  </div></section>

  <section class="fg-panel" id="fg-p-mine" data-view="mine" hidden><div class="wrap">
    <header class="fg-ph"><h2 class="disp">自分の報告</h2>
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
