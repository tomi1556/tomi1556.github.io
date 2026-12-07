# 零時会の紋（SVG）。オリジナル：時計の文字盤・真上で重なった二本の針（零時）・その先の炎・向こうの空の星。
# 外の輪（羅名と標語）と目盛りの輪は、それぞれゆっくり回る（CSS の .rj-spin / .rj-spin-r）。
import math

TEXT = "SOCIETAS · HORAE · NULLAE  ✦  DUM · LUCET · MEMENTO  ✦  "


def emblem(uid="rj", spin=True, size=None, font="Cinzel, 'Times New Roman', serif", lock=False):
    c = 256
    ticks = []
    for i in range(60):
        a = math.radians(i * 6 - 90)
        major = i % 5 == 0
        r1, r2 = (136, 166) if major else (150, 162)
        w = 5 if major else 2.2
        if i == 0:  # 真上の目盛り：ない（星がそこにいる）
            continue
        x1, y1 = c + r1 * math.cos(a), c + r1 * math.sin(a)
        x2, y2 = c + r2 * math.cos(a), c + r2 * math.sin(a)
        ticks.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke-width="{w}"/>')
    # 四つの光の星（いちばん上）
    sx, sy, R, r = c, 106, 13, 3.2
    star = []
    for k in range(8):
        a = math.radians(k * 45 - 90)
        rr = R if k % 2 == 0 else r
        star.append(f"{sx + rr * math.cos(a):.2f},{sy + rr * math.sin(a):.2f}")
    # 重なった針（長針は細く長く、短針は太く短く）と、その先の炎
    hands = f'''<path d="M{c} 300 L{c - 9} 286 L{c} 256 L{c + 9} 286 Z"/>
      <path d="M{c} 268 L{c - 19} 238 L{c} 196 L{c + 19} 238 Z"/>
      <path d="M{c} 262 L{c - 7.5} 232 L{c - 4} 212 L{c} 200 L{c + 4} 212 L{c + 7.5} 232 Z"/>
      <path d="M{c} 163 C{c + 21} 180 {c + 20} 197 {c} 207 C{c - 20} 197 {c - 21} 180 {c} 163 Z"/>
      <path d="M{c} 180 C{c + 7.5} 188 {c + 6.5} 196 {c} 201 C{c - 6.5} 196 {c - 7.5} 188 {c} 180 Z" fill="#000"/>
      <circle cx="{c}" cy="{c}" r="15"/>
      <circle cx="{c}" cy="{c}" r="5" fill="#000"/>'''
    sp = ' class="rj-spin"' if spin else ""
    if lock:  # 紋の錠：外の輪だけ回せる。輪の外に「零」の印
        sp = ' class="lk-ring"'
    marker = (f'<g stroke="none"><path d="M{c} 12 l-6 -10 h12 z"/>'
              f'<text x="{c}" y="-5" text-anchor="middle" font-family="\'Shippori Mincho B1\', serif" font-weight="800" font-size="22">零</text></g>') if lock else ""
    hcls = "lk-hands" if lock else "rj-hands"
    vb = "-40 -40 592 592" if lock else "0 0 512 512"
    spr = ' class="rj-spin-r"' if spin else ""
    sz = f' width="{size}" height="{size}"' if size else ""
    return f'''<svg viewBox="{vb}"{sz} xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{uid}-t">
  <title id="{uid}-t">零時会の紋　SOCIETAS HORAE NULLAE ― DUM LUCET, MEMENTO（灯るあいだに、思い出せ）</title>
  <defs><path id="{uid}-ring" d="M {c} {c} m -214 0 a 214 214 0 1 1 428 0 a 214 214 0 1 1 -428 0"/></defs>
  <g fill="currentColor" stroke="currentColor">
    <g{sp} style="transform-origin:256px 256px">
      <text font-family="{font}" font-weight="700" font-size="31" stroke="none" letter-spacing="1"><textPath href="#{uid}-ring" textLength="1335" lengthAdjust="spacing">{TEXT}</textPath></text>{marker}
    </g>
    <circle cx="{c}" cy="{c}" r="185" fill="none" stroke-width="2"/>
    <g fill="none">{"".join(ticks)}</g>
    <polygon points="{" ".join(star)}" stroke="none"/>
    <circle cx="{c}" cy="{c}" r="112" fill="none" stroke-width="22"/>
    <g stroke="none" class="{hcls}" style="transform-origin:256px 256px">{hands}</g>
    <circle cx="{c}" cy="{c}" r="92" fill="none" stroke-width="1.5" stroke-dasharray="1.5 7"/>
  </g>
</svg>'''


if __name__ == "__main__":
    import sys
    open(sys.argv[1] if len(sys.argv) > 1 else "emblem.svg", "w").write(emblem(spin=False))


def mark(size=None):
    """小さい印（favicon・フッター）：輪と、重なった針と炎だけ。"""
    c = 256
    sz = f' width="{size}" height="{size}"' if size else ""
    return f'''<svg viewBox="96 96 320 320"{sz} xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><g fill="currentColor">
  <circle cx="{c}" cy="{c}" r="138" fill="none" stroke="currentColor" stroke-width="36"/>
  <path d="M{c} 300 L{c - 12} 284 L{c} 256 L{c + 12} 284 Z"/><path d="M{c} 268 L{c - 24} 236 L{c} 190 L{c + 24} 236 Z"/>
  <path d="M{c} 150 C{c + 28} 172 {c + 26} 194 {c} 207 C{c - 26} 194 {c - 28} 172 {c} 150 Z"/>
  <circle cx="{c}" cy="{c}" r="18"/></g></svg>'''
