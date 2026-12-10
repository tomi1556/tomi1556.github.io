# ax/ — サイトで使う Astryx

Meta の [Astryx](https://github.com/meta/astryx)（React のデザインシステム）を、サイトの一部だけで使うための置き場所。

- **技の組み立て**（`wiki-build.html`）の操作部分（道のタブ・Lv・試練・覚える/外す・リンクのコピー・確認の窓）が Astryx。技の木の札は灯原のドット絵のまま。
- **灯原テーマ**（`theme/tomoshibara.ts`）：夜の紺と琥珀、角は四角、字はサイトと同じ3書体。色の値は `assets/site.css` の `:root` と同じ。

- **Liquid Glass**（[liquidglass.onemorethink.dev](https://liquidglass.onemorethink.dev)・MIT）：押す所だけガラスにする。`src/liquid-glass/` は写したまま変えない（作者の決まり：見た目は中の数値で決まる）。差しかえは `src/lg-island.jsx`：
  - `a.pbtn`（色つきのガラス）・`a.gbtn`（すきとおったガラス）→ GlassButton。ガラスにしたくないボタンは、まわりに `data-no-glass`
  - 機種のタブ（`.tabs[role=tablist]`）と Wiki の切り替え（`nav.wsw`）→ GlassLens（選んだ所をガラスの玉が動く）
  - JS や WebGL2 がない人は、今までの見た目のまま。CSS は `assets/lg/lg.css`（Tailwind の使う分だけ・リセットなし）、サイト側の合わせは `site.css` の末尾
  - 版は固定（`@ui-sdk/*` 0.1.0-beta.13・Tailwind 4.3.5）

## 直したら

```sh
cd ax
npm install        # はじめの1回
npm run build      # テーマ → assets/ax/（技の組み立て）と assets/lg/（ガラス）を作り直す
cd .. && python3 build.py
```

- 計算のきまりは `src/skillcalc.js`（旧 `assets/build.js` と同じ。共有リンクの形も同じ）。
- テーマの「reset」層は `build.mjs` で外している（`<html>` に付くため、残すとサイト全体の字が変わる）。
- Astryx はまだベータ版なので版は固定（`0.7.19`）。上げるときは画面を見て確かめる。
