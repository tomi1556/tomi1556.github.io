# 灯原サイトの「見てわかる」部品：ドット絵のアイコン・カード・手順・棒グラフ・目盛り・図。
# 文字は短く。くわしい説明は more()（押すと開く）へ。
import html as _h

# 12×12 のドット絵。# は線（明るい色）、o は灯りの色（--c）。
I = {
    "lantern": ["....####....", "...######...", "...#oooo#...", "...#oooo#...", "...#oooo#...", "...######...", ".....##.....", ".....##.....", ".....##.....", ".....##.....", "....####....", "............"],
    "moon": ["....oooo....", "..ooo.......", ".oo.........", ".oo.........", "oo..........", "oo..........", "oo..........", "oo.......o..", ".oo.....oo..", ".ooo..ooo...", "..oooooo....", "....oo......"],
    "sun": [".....oo.....", ".o...oo...o.", "..o......o..", "....####....", "...#oooo#...", "oo.#oooo#.oo", "oo.#oooo#.oo", "...#oooo#...", "....####....", "..o......o..", ".o...oo...o.", ".....oo....."],
    "clock": ["...######...", "..#oooooo#..", ".#oooo#ooo#.", "#ooooo#oooo#", "#ooooo#oooo#", "#ooooo###oo#", "#oooooooooo#", "#oooooooooo#", ".#oooooooo#.", "..#oooooo#..", "...######...", "............"],
    "shield": ["############", "#oooooooooo#", "#oooooooooo#", "#ooooo#oooo#", "#oooo###ooo#", ".#ooo#.#oo#.", ".#oooooooo#.", "..#oooooo#..", "..#oooooo#..", "...#oooo#...", "....#oo#....", ".....##....."],
    "x": ["oo........oo", "ooo......ooo", ".ooo....ooo.", "..ooo..ooo..", "...oooooo...", "....oooo....", "....oooo....", "...oooooo...", "..ooo..ooo..", ".ooo....ooo.", "ooo......ooo", "oo........oo"],
    "ok": ["............", "..........oo", ".........ooo", "........ooo.", ".......ooo..", "oo....ooo...", "ooo..ooo....", ".oooooo.....", "..oooo......", "...oo.......", "............", "............"],
    "heart": ["............", ".###....###.", "#ooo#..#ooo#", "#oooo##oooo#", "#oooooooooo#", "#oooooooooo#", ".#oooooooo#.", "..#oooooo#..", "...#oooo#...", "....#oo#....", ".....##.....", "............"],
    "people": ["............", "..##....##..", ".#oo#..#oo#.", ".#oo#..#oo#.", "..##....##..", "............", ".####..####.", "#oooo##oooo#", "#oooo##oooo#", "#oooo##oooo#", "#oooo##oooo#", "############"],
    "one": ["............", ".....##.....", "....#oo#....", "....#oo#....", ".....##.....", "............", "....####....", "...#oooo#...", "...#oooo#...", "...#oooo#...", "...#oooo#...", "...######..."],
    "house": [".....##.....", "....#oo#....", "...#oooo#...", "..#oooooo#..", ".#oooooooo#.", "############", ".#oooooooo#.", ".#o##ooooo#.", ".#o##o##oo#.", ".#ooooo##o#.", ".#ooooo##o#.", ".##########."],
    "chat": ["............", ".##########.", "#oooooooooo#", "#oooooooooo#", "#oo#oo#oo#o#", "#oooooooooo#", "#oooooooooo#", ".###.######.", "...#.#......", "...##.......", "............", "............"],
    "warn": [".....##.....", "....#oo#....", "....#oo#....", "...#o##o#...", "...#o##o#...", "..#oo##oo#..", "..#oo##oo#..", ".#oooooooo#.", ".#ooo##ooo#.", "#oooo##oooo#", "#oooooooooo#", "############"],
    "star": [".....oo.....", ".....oo.....", "....oooo....", "oooooooooooo", ".oooooooooo.", "..oooooooo..", "...oooooo...", "...oooooo...", "..ooo..ooo..", "..oo....oo..", ".oo......oo.", "............"],
    "chest": ["............", ".##########.", "#oooooooooo#", "#oooooooooo#", "#####oo#####", "#oooo##oooo#", "#oooooooooo#", "#oooooooooo#", "#oooooooooo#", "############", "............", "............"],
    "pick": ["..oooooooo..", ".oooooooooo.", "oo...##...oo", "o....##....o", ".....##.....", ".....##.....", ".....##.....", ".....##.....", ".....##.....", ".....##.....", ".....##.....", "............"],
    "fish": ["............", "............", "....####....", "..##oooo#..#", ".#oooooooo##", "#o#ooooooo#.", "#oooooooooo.", ".#oooooooo##", "..##oooo#..#", "....####....", "............", "............"],
    "book": ["............", "############", "#oooo##oooo#", "#o##o##o##o#", "#oooo##oooo#", "#o##o##o##o#", "#oooo##oooo#", "#oooo##oooo#", "############", "............", "............", "............"],
    "phone": ["...######...", "..#oooooo#..", "..#oooooo#..", "..#oooooo#..", "..#oooooo#..", "..#oooooo#..", "..#oooooo#..", "..#oooooo#..", "..#oooooo#..", "..#ooo#oo#..", "...######...", "............"],
    "pc": ["############", "#oooooooooo#", "#oooooooooo#", "#oooooooooo#", "#oooooooooo#", "#oooooooooo#", "############", ".....##.....", ".....##.....", "...######...", "............", "............"],
    "pad": ["............", "............", ".##########.", "#oooooooooo#", "#o#ooooo#oo#", "###oooo#o#o#", "#o#ooooo#oo#", "#oooooooooo#", "#ooo####ooo#", ".###....###.", "............", "............"],
    "bolt": [".......ooo..", "......ooo...", ".....ooo....", "....ooo.....", "...oooooooo.", "..oooooooo..", ".......ooo..", "......ooo...", ".....ooo....", "....oo......", "...o........", "............"],
    "fire": [".....#......", "....#o#.....", "....#oo#....", "...#ooo#.#..", "..#oooo##o#.", "..#ooooooo#.", ".#oooooooo#.", ".#ooo##ooo#.", ".#oo####oo#.", ".#oo####oo#.", "..#oooooo#..", "...######..."],
    "eye": ["............", "............", "...######...", ".##oooooo##.", "#ooo####ooo#", "#oo##oo##oo#", "#ooo####ooo#", ".##oooooo##.", "...######...", "............", "............", "............"],
    "lock": ["...######...", "..#......#..", "..#......#..", "..#......#..", "############", "#oooooooooo#", "#oooo##oooo#", "#oooo##oooo#", "#ooooo#oooo#", "#oooooooooo#", "############", "............"],
    "gift": ["..##....##..", "...#o..o#...", "############", "#ooooo#oooo#", "############", ".#oooo#ooo#.", ".#oooo#ooo#.", ".#oooo#ooo#.", ".#oooo#ooo#.", ".##########.", "............", "............"],
    "coin": ["...######...", "..#oooooo#..", ".#oo#oo#oo#.", "#ooo#oo#ooo#", "#oooo##oooo#", "#oo######oo#", "#ooooo#oooo#", "#oo######oo#", "#ooooo#oooo#", ".#oooo#ooo#.", "..#oooooo#..", "...######..."],
    "flag": [".#..........", ".#oooooooo..", ".#ooooooooo.", ".#oooooooo..", ".#ooooooo...", ".#..........", ".#..........", ".#..........", ".#..........", ".#..........", "###.........", "............"],
    "pin": ["...######...", "..#oooooo#..", ".#ooo##ooo#.", ".#oo#..#oo#.", ".#ooo##ooo#.", "..#oooooo#..", "..#oooooo#..", "...#oooo#...", "....#oo#....", ".....##.....", "............", "............"],
    "sword": ["..........##", ".........#o#", "........#o#.", ".......#o#..", "......#o#...", ".#...#o#....", "..#.#o#.....", "...#o#......", "..#.#.......", ".#...#......", "#...........", "............"],
    "hammer": [".#######....", ".#ooooo##...", ".#ooooo###..", ".#######....", "....##......", "....##......", "....##......", "....##......", "....##......", "....##......", "...####.....", "............"],
    "link": ["............", ".#####......", "#ooooo#.....", "#o...o#.....", "#o...#####..", "#o..#oooo#..", ".###o...o#..", "....#o...o#.", "....#o...o#.", "....#ooooo#.", ".....#####..", "............"],
    "path": ["............", "oo..........", "oo..........", "..o.........", "...o........", "....oo....oo", "......o..o..", ".......oo...", "............", "............", "............", "............"],
    "camera": ["............", "............", "########....", "#oooooo#..##", "#oooooo#.#o#", "#oooooo##oo#", "#oooooo##oo#", "#oooooo#.#o#", "#oooooo#..##", "########....", "............", "............"],
    "bell": [".....##.....", "....####....", "...#oooo#...", "..#oooooo#..", "..#oooooo#..", "..#oooooo#..", ".#oooooooo#.", ".#oooooooo#.", "############", ".....##.....", "............", "............"],
    "seed": [".....o......", "....ooo.....", "...oo.oo....", ".....o......", ".....o......", ".....o......", "..########..", ".#oooooooo#.", "..#oooooo#..", "..#oooooo#..", "...######...", "............"],
    "trophy": ["############", "#oooooooooo#", "#oooooooooo#", ".#oooooooo#.", "..#oooooo#..", "...#oooo#...", "....#oo#....", ".....##.....", ".....##.....", "...######...", "..########..", "............"],
    "map": ["............", "##..####..##", "#o##oooo##o#", "#oo#oooo#oo#", "#oo#oooo#oo#", "#oo#oooo#oo#", "#oo#oooo#oo#", "#oo#oooo#oo#", "#o##oooo##o#", "##..####..##", "............", "............"],
    "q": ["...######...", "..#oooooo#..", ".#ooo##ooo#.", ".#oo#..#oo#.", ".....#.#oo#.", "....#oo#....", "....#oo#....", "....#oo#....", "............", "....#oo#....", "....#oo#....", "............"],
}


def ic(name, color="var(--amber)", size=None, cls=""):
    rows = I[name]
    n = len(rows)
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
            r.append(f'<rect x="{x}" y="{y}" width="{w}" height="1"{" class=\"o\"" if ch == "o" else ""}/>')
            x += w
    st = f' style="--c:{color}' + (f';width:{size}px;height:{size}px' if size else "") + '"'
    return f'<svg class="vi {cls}"{st} viewBox="0 0 {n} {n}" aria-hidden="true">' + "".join(r) + "</svg>"


def more(summary, inner, open_=False):
    """押すと開く「くわしく」。"""
    return f'<details class="vmore"{" open" if open_ else ""}><summary><span>{summary}</span></summary><div class="vmore-b">{inner}</div></details>'


def cards(items, cols=3, cls=""):
    """items: (アイコン, 色, 見出し, ひとこと[, リンク]) の並び。"""
    out = []
    for it in items:
        name, color, title, text = it[:4]
        href = it[4] if len(it) > 4 else None
        body = f'<span class="vc-i">{ic(name, color) if name in I else name}</span><span class="vc-x"><span class="vc-t">{title}</span>' + (f'<span class="vc-p">{text}</span>' if text else "") + "</span>"
        tag = f'<a class="vc" href="{href}" style="--c:{color}">' + body + '<i class="vc-go" aria-hidden="true"></i></a>' if href else f'<div class="vc" style="--c:{color}">{body}</div>'
        out.append(f"<li>{tag}</li>")
    return f'<ul class="vcs c{cols} {cls}">' + "".join(out) + "</ul>"


def steps(items, cls=""):
    """横に並ぶ手順。items: (アイコン, 色, 見出し, ひとこと)。"""
    out = []
    for i, (name, color, title, text) in enumerate(items):
        out.append(f'<li style="--c:{color}"><span class="vs-n dot">{i + 1}</span><span class="vs-i">{ic(name, color)}</span><b class="vs-t">{title}</b>' + (f'<span class="vs-p">{text}</span>' if text else "") + "</li>")
    return f'<ol class="vsteps {cls}">' + "".join(out) + "</ol>"


def stats(items):
    """大きな数字。items: (アイコン, 色, 数, 単位, 説明)。"""
    out = [f'<li style="--c:{c}">{ic(n, c)}<b class="disp">{v}<small>{u}</small></b><span>{t}</span></li>' for n, c, v, u, t in items]
    return '<ul class="vstats">' + "".join(out) + "</ul>"


def bars(rows, unit="", maxv=None, cls=""):
    """横の棒グラフ。rows: (名前, 値, 色[, 横の説明])。"""
    m = maxv or max(r[1] for r in rows) or 1
    out = []
    for r in rows:
        label, v, color = r[:3]
        note = r[3] if len(r) > 3 else ""
        vt = r[4] if len(r) > 4 else f"{v:g}{unit}"
        out.append(f'<li style="--c:{color};--w:{max(3, v / m * 100):.1f}%"><span class="vb-l">{label}</span><span class="vb-t"><i></i></span><b class="vb-v dot">{vt}</b>' + (f'<span class="vb-n">{note}</span>' if note else "") + "</li>")
    return f'<ul class="vbars {cls}">' + "".join(out) + "</ul>"


def scale(segs, cls=""):
    """色の目盛り（軽い→重い など）。segs: (上の字, 下の字, 色, 幅)。"""
    out = "".join(f'<li style="--c:{c};flex:{w}"><b>{t}</b><span>{s}</span></li>' for t, s, c, w in segs)
    return f'<ol class="vscale {cls}">{out}</ol>'


def dodont(dos, donts, do_t="してよいこと", dont_t="してはいけないこと"):
    def col(items, kind):
        name, color = ("ok", "#6FD39A") if kind == "do" else ("x", "#E0453A")
        return "".join(f'<li>{ic(name, color)}<span><b>{t}</b>' + (f"<small>{s}</small>" if s else "") + "</span></li>" for t, s in items)
    return f'''<div class="vdd"><div class="vdd-c do"><h3 class="dot">{do_t}</h3><ul>{col(dos, "do")}</ul></div><div class="vdd-c dont"><h3 class="dot">{dont_t}</h3><ul>{col(donts, "dont")}</ul></div></div>'''


def timeline(items):
    """時間の流れ。items: (いつ, アイコン, 色, 見出し, ひとこと)。"""
    out = "".join(f'<li style="--c:{c}"><time class="dot">{w}</time><span class="vt-i">{ic(n, c)}</span><b>{t}</b><span>{p}</span></li>' for w, n, c, t, p in items)
    return f'<ol class="vtl">{out}</ol>'


# ───────── 図 ─────────
def daynight(day=4, night=24):
    """昼と夜の長さの輪。"""
    tot = day + night
    import math
    r, cx, cy = 80, 100, 100
    a = day / tot * 2 * math.pi
    x1, y1 = cx + r * math.sin(a), cy - r * math.cos(a)
    large = 1 if a > math.pi else 0
    return f'''<figure class="vfig vdn"><svg viewBox="0 0 200 200" role="img" aria-label="昼{day}分・夜{night}分">
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#2A2F6B" stroke-width="30"/>
  <path d="M{cx} {cy - r} A{r} {r} 0 {large} 1 {x1:.1f} {y1:.1f}" fill="none" stroke="#F2B544" stroke-width="30"/>
  <text x="{cx}" y="{cy - 6}" text-anchor="middle" class="t1">{night}分</text><text x="{cx}" y="{cy + 22}" text-anchor="middle" class="t2">が夜</text>
</svg><figcaption><span><i style="background:#F2B544"></i>昼 {day}分</span><span><i style="background:#2A2F6B"></i>夜 {night}分</span></figcaption></figure>'''


def lantern_map():
    """1ブロック = 8px。16離しても半径10の守りは重なる。"""
    def lamp(x):
        return f'''<g transform="translate({x} 106)" shape-rendering="crispEdges">
          <path fill="#4c2b29" d="M-4 0v-21h8V0h4v4H-8V0z"/>
          <path fill="#b2753a" d="M-2-21h2V1h-2z"/>
          <rect x="-13" y="-35" width="26" height="24" fill="#653924"/>
          <path fill="#ffda76" d="M-10-33h20v19h-20z"/>
          <path fill="#fff9c4" d="M-8-31H8v15H-8z"/>
          <path fill="#cc832f" d="M-1-34h2v21h-2zM-11-24h22v2h-22z"/>
          <path fill="#212036" d="M-17-34v-4h5v-4h7v-4H5v4h7v4h5v4z"/>
          <path fill="#ec9b45" d="M-16-35h32v2h-32zM-2-49h4v4h-4z"/>
        </g>'''
    return f'''<figure class="vfig vlm"><svg viewBox="0 0 360 210" role="img" aria-label="半径10ブロックの守り。灯籠どうしの間隔が16ブロック以内なら光の道がつながる">
  <defs>
    <radialGradient id="vg"><stop stop-color="#ffba4e" stop-opacity=".7"/><stop offset=".55" stop-color="#ffb245" stop-opacity=".22"/><stop offset="1" stop-color="#ffb245" stop-opacity=".08"/></radialGradient>
    <pattern id="plots" width="16" height="16" patternUnits="userSpaceOnUse" x="4" y="10"><path d="M16 0H0V16" fill="none" stroke="#8aa6dd" stroke-opacity=".15"/></pattern>
  </defs>
  <rect width="360" height="210" fill="#0a1428"/>
  <rect width="360" height="210" fill="url(#plots)"/>
  <g fill="url(#vg)" stroke="#ffc65c" stroke-dasharray="4 4">
    <circle cx="116" cy="106" r="80"/><circle cx="244" cy="106" r="80"/>
  </g>
  <path class="light-thread" d="M116 106H244" fill="none" stroke="#ffe599" stroke-width="4" stroke-dasharray="4 4"/>
  {lamp(116)}{lamp(244)}
  <text x="180" y="92" text-anchor="middle" class="t4">光の道</text>
  <path d="M116 121v7m0-3h128m0-4v7" stroke="#fff4cb"/>
  <text x="180" y="146" text-anchor="middle" class="t3">16ブロック</text>
  <path fill="#ff7063" d="M14 55h6v4h-6zm10 0h6v4h-6zm306 98h6v4h-6zm10 0h6v4h-6z"/>
  <text x="22" y="79" text-anchor="middle" class="t5">敵</text>
</svg><figcaption><span><i style="background:#F2B544"></i>守りの半径は10ブロック</span><span><i style="background:#FFF0B9"></i>光の道では足が速くなる</span></figcaption></figure>'''


def esc(s):
    return _h.escape(s)


def craft(grid):
    """作業台の 3×3。grid: 9個の (名前, 色) か None。"""
    # 作業台の素材を形でも区別する
    shapes = {
        "アメジスト": '<path fill="#9867e4" d="M2 9h3V5h2V2h6v8h-2v3H8v2H2z"/><path fill="#ebceff" d="M4 9h2V6h2V3h3v2H9v3H7v3H4z"/><path fill="#633cb0" d="M12 5h2v5h-3v3H8v2H5v-2h2v-2h3V8h2z"/>',
        "金": '<path fill="#e48b1c" d="M1 8h2V6h2V4h10v7h-2v2H1z"/><path fill="#ffe168" d="M1 8h2V6h2V4h10v2h-2v2h-2v2H1z"/><path fill="#fff4c7" d="M5 5h8v1H5zm-2 2h3v2H3z"/>',
        "ランタン": '<path fill="#99abdc" d="M3 14V5h2V3h2V1h2v2h2v2h2v9z"/><path fill="#ff9f28" d="M4 6h8v7H4z"/><path fill="#fff1a2" d="M5 7h2v5H5zm4 0h2v5H9z"/>',
    }
    cells = "".join(f'<span class="vcr-s"><svg viewBox="0 0 16 16" aria-hidden="true">{shapes.get(n, f"""<rect x="2" y="2" width="12" height="12" fill="{c}"/>""")}</svg><small>{n}</small></span>' if g else '<span class="vcr-s"></span>' for g in grid for n, c in ([g] if g else [("", "")]))
    return f'<div class="vcr">{cells}</div>'


def chain(items, color="var(--amber)"):
    """順に上がっていくもの（位階など）。"""
    return '<ol class="vchain" style="--c:' + color + '">' + "".join(f"<li>{x}</li>" for x in items) + "</ol>"


def swatches(items):
    """色の見本。items: (色, 名前, 手に入れ方)。"""
    return '<ul class="vsw">' + "".join(f'<li style="--c:{c}"><i></i><b>{n}</b><small>{h}</small></li>' for c, n, h in items) + "</ul>"


def eq(parts):
    """式を箱で。parts: (文字, 色) か "+"。"""
    out = []
    for p in parts:
        out.append('<span class="veq-op">＋</span>' if p == "+" else f'<span class="veq-b" style="--c:{p[1]}">{p[0]}</span>')
    return '<div class="veq">' + "".join(out) + "</div>"
