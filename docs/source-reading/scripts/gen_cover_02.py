# -*- coding: utf-8 -*-
"""生成 02 篇（线程模型与 TmModule）的公众号封面图：
- cover-02-900x383.svg（2.35:1 头条封面）
- cover-02-200x200.svg（1:1 方形次图/转发卡片）
沿用 gen_cover.py（00 篇）的深蓝渐变 + 蓝系节点 + 金色发光数据包视觉体系。
"""
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images')

FONT = "-apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif"
MONO = "Menlo, 'SF Mono', Consolas, monospace"

# workers 线程常见四段式槽位（与正文 02 篇 TmModule 节点颜色体系保持一致）
STAGES = [
    ("Receive", "收包", "#6da7ec"),
    ("Decode", "解码", "#3987e5"),
    ("FlowWorker", "流+检测", "#256abf"),
    ("Respond", "响应", "#184f95"),
]

DEFS = """<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#0d1b33"/>
  <stop offset="1" stop-color="#173a6b"/>
</linearGradient>
<radialGradient id="glow">
  <stop offset="0" stop-color="#ffd166" stop-opacity="0.92"/>
  <stop offset="0.55" stop-color="#ffd166" stop-opacity="0.28"/>
  <stop offset="1" stop-color="#ffd166" stop-opacity="0"/>
</radialGradient>
<marker id="arr-blue" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">
  <path d="M 0 1 L 7 4 L 0 7 z" fill="#6da7ec"/>
</marker>
<marker id="arr-soft" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="5.5" markerHeight="5.5" orient="auto">
  <path d="M 0 1 L 7 4 L 0 7 z" fill="#4f83c7"/>
</marker>
</defs>"""


def head(w, h):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">',
        DEFS,
        f'<rect width="{w}" height="{h}" fill="url(#bg)"/>',
    ]


def capsule(x, y, w, h, title, sub, fill, stroke, tcolor="#e6edf7", scolor="#9fc3ff"):
    cx = x + w / 2
    return [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>',
        f'<text x="{cx}" y="{y + 19}" text-anchor="middle" font-family="{MONO}" font-size="11.5" font-weight="700" fill="{tcolor}">{title}</text>',
        f'<text x="{cx}" y="{y + 35}" text-anchor="middle" font-size="10.2" fill="{scolor}">{sub}</text>',
    ]


def pipeline_nodes(xs, y, r, labels=True, packet_at=None):
    s = [f'<line x1="{xs[0]}" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="#6da7ec" stroke-width="2" stroke-opacity="0.55"/>']
    for x, (en, zh, color) in zip(xs, STAGES):
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="#cfe0f7" stroke-width="1.5"/>')
        if labels:
            s.append(f'<text x="{x}" y="{y + r + 16}" text-anchor="middle" font-family="{MONO}" font-size="10.5" font-weight="600" fill="#dce9fa">{en}</text>')
            s.append(f'<text x="{x}" y="{y + r + 31}" text-anchor="middle" font-size="10.2" fill="#8fb1de">{zh}</text>')
    if packet_at is not None:
        px = packet_at
        s.append(f'<circle cx="{px}" cy="{y}" r="{r * 2.1}" fill="url(#glow)"/>')
        s.append(f'<rect x="{px - r * 0.5}" y="{y - r * 0.5}" width="{r}" height="{r}" rx="2.2" fill="#ffd166"/>')
    return s


def wide():
    W, H = 900, 383
    s = head(W, H)

    # 左侧：标题区
    s.append('<text x="56" y="88" font-size="16" font-weight="600" fill="#6da7ec" letter-spacing="2">SURICATA 源码阅读 · 02</text>')
    s.append('<text x="54" y="156" font-size="46" font-weight="800" fill="#ffffff">一条流水线</text>')
    s.append('<text x="54" y="218" font-size="46" font-weight="800" fill="#ffffff">是怎么跑起来的</text>')
    s.append('<text x="56" y="266" font-size="19" fill="#a9c4ea">线程模型与 TmModule 机制</text>')
    s.append('<text x="56" y="330" font-size="14" fill="#6f8db8">基于 Suricata 8.0.7 · workers / autofp / TmSlot</text>')

    # 右侧：上卡（装配链） + 下卡（多核 workers 流水线）
    cx, cw = 468, 390

    # 1) 上方卡片：TmModule -> TmSlot -> ThreadVars
    s.append(f'<rect x="{cx}" y="40" width="{cw}" height="86" rx="10" fill="#0a1426" stroke="#2a4a7a" stroke-width="1.2"/>')
    s.append(f'<text x="{cx + 16}" y="59" font-family="{MONO}" font-size="10.8" fill="#6f8db8">// 注册 → 装配 → 启动</text>')

    s += capsule(484, 69, 102, 44, "TmModule", "岗位说明书", "#10213d", "#3b6aa8")
    s.append('<line x1="588" y1="91" x2="611" y2="91" stroke="#6da7ec" stroke-width="1.5" marker-end="url(#arr-blue)"/>')
    s += capsule(614, 69, 92, 44, "TmSlot", "上岗单链", "#122a4d", "#4b84cf")
    s.append('<line x1="708" y1="91" x2="731" y2="91" stroke="#6da7ec" stroke-width="1.5" marker-end="url(#arr-blue)"/>')
    s += capsule(734, 69, 108, 44, "ThreadVars", "线程上下文", "#0f2a2b", "#7ee2a8", tcolor="#7ee2a8", scolor="#a7f0c4")

    # 连接线：ThreadVars -> 下方工作线程卡片
    s.append('<line x1="788" y1="126" x2="788" y2="151" stroke="#6da7ec" stroke-width="1.6" stroke-dasharray="3.5 3" marker-end="url(#arr-blue)"/>')
    s.append(f'<text x="777" y="144" text-anchor="end" font-family="{MONO}" font-size="10.8" fill="#6da7ec">TmThreadSpawn()</text>')

    # 2) 下方叠层卡片（示意多核并行 workers）
    s.append(f'<rect x="{cx + 12}" y="166" width="{cw}" height="184" rx="10" fill="#081224" stroke="#223e68" stroke-width="1" stroke-opacity="0.7" fill-opacity="0.62"/>')
    s.append(f'<rect x="{cx + 6}" y="160" width="{cw}" height="184" rx="10" fill="#091325" stroke="#274674" stroke-width="1.1" stroke-opacity="0.85" fill-opacity="0.82"/>')
    s.append(f'<rect x="{cx}" y="154" width="{cw}" height="184" rx="10" fill="#0a1426" stroke="#2f568e" stroke-width="1.3"/>')

    # 顶栏
    s.append('<circle cx="486" cy="175" r="3.8" fill="#7ee2a8"/>')
    s.append(f'<text x="497" y="179" font-family="{MONO}" font-size="11.2" fill="#e6edf7">W#01 · TmThreadsSlotPktAcqLoop()</text>')
    s.append('<rect x="786" y="164" width="56" height="21" rx="5" fill="#163159" stroke="#3b6aa8" stroke-width="0.9"/>')
    s.append(f'<text x="814" y="178" text-anchor="middle" font-family="{MONO}" font-size="10.2" font-weight="600" fill="#9fc3ff">workers</text>')
    s.append(f'<line x1="{cx}" y1="196" x2="{cx + cw}" y2="196" stroke="#1b3154" stroke-width="1"/>')

    # 四节点流水线
    xs = [522, 616, 710, 804]
    s += pipeline_nodes(xs, 232, 14, labels=True, packet_at=(xs[1] + xs[2]) / 2)

    # 底部虚线回环箭头：Respond -> Receive
    s.append(
        '<path d="M 804 287 L 804 307 Q 804 313 798 313 L 528 313 Q 522 313 522 307 L 522 290" '
        'fill="none" stroke="#4f83c7" stroke-width="1.35" stroke-dasharray="4 3.5" marker-end="url(#arr-soft)"/>'
    )
    # 遮罩 pill + 回环标签
    s.append('<rect x="546" y="303" width="234" height="20" rx="10" fill="#0d1c34" stroke="#223e68" stroke-width="0.9"/>')
    s.append(f'<text x="663" y="316.5" text-anchor="middle" font-family="{MONO}" font-size="10" fill="#9fc3ff">while (1) · TmqhOutputPacketpool()</text>')

    s.append('</svg>')
    return W, H, ''.join(s)


def square():
    W = H = 200
    s = head(W, H)
    s.append('<text x="100" y="42" text-anchor="middle" font-size="12" font-weight="600" fill="#6da7ec" letter-spacing="1.5">源码阅读 · 02</text>')
    s.append('<text x="100" y="88" text-anchor="middle" font-size="31" font-weight="800" fill="#ffffff">线程模型</text>')
    s.append('<text x="100" y="120" text-anchor="middle" font-size="15.5" font-weight="600" fill="#a9c4ea">TmModule 流水线</text>')
    xs = [40, 80, 120, 160]
    s += pipeline_nodes(xs, 154, 8, labels=False, packet_at=100)
    s.append(
        '<path d="M 160 166 L 160 176 Q 160 181 155 181 L 45 181 Q 40 181 40 176 L 40 168" '
        'fill="none" stroke="#4f83c7" stroke-width="1.2" stroke-dasharray="3 3" stroke-opacity="0.85" marker-end="url(#arr-soft)"/>'
    )
    s.append('</svg>')
    return W, H, ''.join(s)


if __name__ == '__main__':
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, fn in [('cover-02-900x383.svg', wide), ('cover-02-200x200.svg', square)]:
        w, h, svg = fn()
        out = os.path.join(OUT_DIR, name)
        with open(out, 'w', encoding='utf-8') as f:
            f.write(svg)
        print(name, w, h, f"{len(svg.encode('utf-8'))} bytes")
