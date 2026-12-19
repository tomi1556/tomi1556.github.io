(() => {
  const host = document.getElementById("aw-studio");
  if (!host || host.shadowRoot) return;
  const scenes = [
    ["port", "霧の港", "船着き場", "帆柱", "灯台", "海図", "#8adffd"],
    ["wood", "迷いの森", "木の根", "泉", "古い祠", "木の実", "#96ecad"],
    ["sky", "空の都", "雲の駅", "浮島", "星の門", "白い羽", "#c2b4ff"],
    ["mine", "水晶鉱山", "坑道", "地底湖", "昇降機", "水晶片", "#ecadff"],
    ["fair", "夏の夜市", "屋台", "太鼓台", "花火席", "引換券", "#ffbd77"],
    ["snow", "雪の城", "雪の庭", "大広間", "氷の玉座", "雪の紋章", "#d4eeff"]
  ];
  const modes = [
    ["trail", "足あと", "順に歩こう。最後の印で花火が上がる。"],
    ["dash", "短距離走", "45秒以内に、3つの印を順に駆け抜けよう。"],
    ["hunt", "宝さがし", "最初の2か所は好きな順に。宝を両方調べたらゴールへ。"],
    ["code", "秘密の扉", "最初の場所で合言葉を読み、次の扉で答えよう。"],
    ["quiz", "記憶の試練", "絵の題名を覚えて、二択のクイズに挑もう。"],
    ["delivery", "お届け物", "「＊」を受け取り、次の場所で渡そう。"],
    ["fork", "ふたつの結末", "最初の場所で行き先を選ぶ。選んだ先で完走！"],
    ["stars", "星あつめ", "2か所で10点と20点を集めて最後の場所へ。"],
    ["pair", "ふたりの鐘", "真ん中の鐘は2人で鳴らそう。仲間を誘って出発！"],
    ["stages", "三幕の旅", "一幕ずつ進む物語。二幕で復帰地点を記録する。"],
    ["switch", "封印解除", "2本の鍵を集めて最後の門を開けよう。"]
  ];
  const root = host.attachShadow({mode:"open"});
  root.innerHTML = `
    <style>
    :host {display:block;margin:1.3rem 0;--tint:#8adffd;color:#fff7e4;line-height:1.6}
    * {box-sizing:border-box}
    section {overflow:hidden;padding:clamp(16px,3vw,30px);border-radius:18px;border:1px solid #49506c;
      background:radial-gradient(ellipse at 4% 0%,color-mix(in srgb,var(--tint) 17%,transparent),transparent 65%),#141d36}
    .grid {display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:clamp(20px,4vw,60px);align-items:center}
    b,label {font-size:14px;color:var(--tint);font-weight:bold}
    h2 {font-size:clamp(21px,2.4vw,29px);line-height:1.35;margin:4px 0 14px}
    .pair {display:grid;grid-template-columns:1fr 1fr;gap:10px}
    label {min-width:0}
    select,input,button {font:inherit;border-radius:9px;min-width:0;min-height:46px}
    select,input {color:#f5f7ff;background:#0c152c;border:1px solid #556580;padding:6px 8px;width:100%}
    select {margin-top:4px;font-size:16px}
    :focus-visible {outline:3px solid var(--tint);outline-offset:2px}
    button {cursor:pointer;background:linear-gradient(#ffeca6,#ffc768);color:#341b0d;padding:8px 16px;font-weight:bold;border:0;box-shadow:0 3px #ad622c}
    button:hover {filter:brightness(1.09)}
    button:active {transform:translateY(2px);box-shadow:none}
    .route {display:flex;align-items:center;gap:8px;flex-wrap:wrap;color:var(--tint);font-weight:bold}
    .route span {color:#fff7e4}
    p {font-size:15px;margin:6px 0 14px}
    .copy {display:flex;gap:8px;align-items:center}
    input {font:14px monospace;flex:1}
    small {display:block;color:#c1cde6;margin-top:10px;font-size:13px}
    @media(max-width:800px){.grid{grid-template-columns:1fr;gap:16px}}
    @media(max-width:460px){.copy{display:grid;grid-template-columns:1fr} button{width:100%}}
    @media(max-width:369px){.pair{grid-template-columns:1fr}}
    </style>
    <section aria-label="見本を選ぶ"><div class="grid"><div>
    <b>制作見本　/　6つの舞台 × 11の遊び</b>
    <h2>どんな遊び場を作る？</h2>
    <div class="pair"><label>舞台<select id="scene"></select></label>
    <label>遊び方<select id="mode"></select></label></div></div>
    <div><div aria-live="polite"><div class="route"></div><p></p></div>
    <div class="copy"><input readonly aria-label="ゲームで見本を開くコマンド"><button type="button">コピー</button></div>
    <small role="status"></small></div></div></section>`;
  const get = s => root.querySelector(s);
  const input = get("input"), status = get("small");
  const note = "ゲーム内で見本を開く（催し 2.12.0 導入後）";
  function render() {
    const scene = scenes[get("#scene").selectedIndex], mode = modes[get("#mode").selectedIndex];
    host.style.setProperty("--tint",scene[6]);
    const route = get(".route");
    route.replaceChildren();
    scene.slice(2,5).forEach((name,i) => {
      if (i) route.append(i === 2 && mode[0] === "fork" ? " または " : " → ");
      const stop = document.createElement("span");
      stop.textContent = name;
      route.append(stop);
    });
    get("p").textContent = mode[2].replace("＊",scene[5]);
    input.value = "/asobu plan " + scene[0] + " " + mode[0];
    status.textContent = note;
  }
  for (const [id, choices] of [["#scene", scenes], ["#mode", modes]]) {
    choices.forEach(([key, title]) => get(id).add(new Option(title, key)));
    get(id).addEventListener("change",render);
  }
  get("button").addEventListener("click",async () => {
    const value = input.value;
    try {
      await navigator.clipboard.writeText(value);
      if (input.value === value) status.textContent = "コピーしました。催し 2.12.0 導入後、ゲーム内のチャットに貼ってください。";
    } catch {
      input.focus();
      input.select();
      status.textContent = "選択したコマンドを手動でコピーしてください。";
    }
  });
  render();
  host.hidden = false;
})();
