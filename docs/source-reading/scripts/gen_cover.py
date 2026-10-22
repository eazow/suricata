# -*- coding: utf-8 -*-
"""生成 00 篇的封面图：900x383(公众号头图)和 200x200(方形缩略图)。"""
import os
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images')

FONT = "-apple-system, 'PingFang SC', 'Microsoft YaHei', sans-serif"
MONO = "Menlo, 'SF Mono', Consolas, monospace"
# 与 suricata-pipeline.svg 相同的蓝色梯度，对应 捕获 → 输出 七道工位
STAGES = [("捕获", "#6da7ec"), ("解码", "#5598e7"), ("Flow", "#3987e5"),
          ("Stream", "#2a78d6"), ("应用层", "#256abf"), ("检测", "#1c5cab"),
          ("输出", "#184f95")]
DEFS = """<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0d1b33"/><stop offset="1" stop-color="#173a6b"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#ffd166" stop-opacity="0.9"/><stop offset="1" stop-color="#ffd166" stop-opacity="0"/></radialGradient>
</defs>"""


def head(w, h):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">',
            DEFS, f'<rect width="{w}" height="{h}" fill="url(#bg)"/>']


def pipeline(xs, y, r, labels=True, packet_at=None, font=12):
    s = [f'<line x1="{xs[0]}" y1="{y}" x2="{xs[-1]}" y2="{y}" stroke="#6da7ec" stroke-width="2" stroke-opacity="0.5"/>']
    for x, (name, color) in zip(xs, STAGES):
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" stroke="#cfe0f7" stroke-width="1.5"/>')
        if labels:
            s.append(f'<text x="{x}" y="{y + r + 18}" text-anchor="middle" font-size="{font}" fill="#a9c4ea">{name}</text>')
    if packet_at is not None:
        px = packet_at
        s.append(f'<circle cx="{px}" cy="{y}" r="{r * 2.2}" fill="url(#glow)"/>')
        s.append(f'<rect x="{px - r * 0.55}" y="{y - r * 0.55}" width="{r * 1.1}" height="{r * 1.1}" rx="2" fill="#ffd166"/>')
    return s


def wide():
    W, H = 900, 383
    s = head(W, H)
    # 左侧：标题区
    s.append(f'<text x="56" y="92" font-size="16" font-weight="600" fill="#6da7ec" letter-spacing="2">SURICATA 源码阅读 · 00</text>')
    s.append(f'<text x="54" y="160" font-size="48" font-weight="800" fill="#ffffff">一个数据包</text>')
    s.append(f'<text x="54" y="222" font-size="48" font-weight="800" fill="#ffffff">如何穿过 Suricata</text>')
    s.append(f'<text x="56" y="266" font-size="19" fill="#a9c4ea">从一行 curl，到一行 EVE JSON</text>')
    s.append(f'<text x="56" y="330" font-size="14" fill="#6f8db8">基于 Suricata 8.0.7 · 十篇走完一个包的全程</text>')
    # 右侧：curl → 七道工位 → JSON
    x0, x1 = 530, 862
    s.append(f'<rect x="{x0}" y="44" width="{x1 - x0}" height="46" rx="8" fill="#0a1426" stroke="#2a4a7a"/>')
    s.append(f'<text x="{x0 + 16}" y="73" font-family="{MONO}" font-size="15" fill="#7ee2a8">$ <tspan fill="#e6edf7">curl http://example.com/</tspan></text>')
    xs = [x0 + 22 + i * (x1 - x0 - 44) / 6 for i in range(7)]
    s.append(f'<path d="M {xs[0]} 90 L {xs[0]} 168" stroke="#6da7ec" stroke-width="2" stroke-dasharray="4 4" fill="none"/>')
    s += pipeline(xs, 182, 12, packet_at=(xs[2] + xs[3]) / 2)
    s.append(f'<path d="M {xs[-1]} 194 L {xs[-1]} 250" stroke="#6da7ec" stroke-width="2" stroke-dasharray="4 4" fill="none"/>')
    s.append(f'<rect x="{x0}" y="250" width="{x1 - x0}" height="92" rx="8" fill="#0a1426" stroke="#2a4a7a"/>')
    lines = ['{ <tspan fill="#9fc3ff">"event_type"</tspan>: <tspan fill="#ffd166">"http"</tspan>,',
             '  <tspan fill="#9fc3ff">"hostname"</tspan>: <tspan fill="#ffd166">"example.com"</tspan>,',
             '  <tspan fill="#9fc3ff">"status"</tspan>: <tspan fill="#7ee2a8">200</tspan>, ... }']
    for i, ln in enumerate(lines):
        s.append(f'<text x="{x0 + 16}" y="{280 + i * 22}" font-family="{MONO}" font-size="14" fill="#e6edf7" xml:space="preserve">{ln}</text>')
    s.append('</svg>')
    return W, H, ''.join(s)


def square():
    W = H = 200
    s = head(W, H)
    s.append(f'<text x="100" y="44" text-anchor="middle" font-size="12" font-weight="600" fill="#6da7ec" letter-spacing="1.5">源码阅读 · 00</text>')
    s.append(f'<text x="100" y="92" text-anchor="middle" font-size="32" font-weight="800" fill="#ffffff">Suricata</text>')
    s.append(f'<text x="100" y="124" text-anchor="middle" font-size="18" font-weight="600" fill="#a9c4ea">一个包的旅程</text>')
    xs = [28 + i * 24 for i in range(7)]
    s += pipeline(xs, 160, 7, labels=False, packet_at=(xs[2] + xs[3]) / 2)
    s.append('</svg>')
    return W, H, ''.join(s)


if __name__ == '__main__':
    for name, fn in [('cover-00-900x383.svg', wide), ('cover-00-200x200.svg', square)]:
        w, h, svg = fn()
        with open(os.path.join(OUT_DIR, name), 'w', encoding='utf-8') as f:
            f.write(svg)
        print(name, w, h)
