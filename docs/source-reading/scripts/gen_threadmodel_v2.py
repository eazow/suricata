# -*- coding: utf-8 -*-
"""生成 02 篇的线程模型拓扑图（v2 优化版）：
- 保留原三段式布局与暖白底配色；
- 修正 autofp 队列叠层右侧箭头压过卡片的细节；
- 在箭头/卡片右上角补充与正文参数表对应的 "flow" / "packetpool" 标识。"""
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images')

W = 1480
PAGE = "#fcfcfb"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
VIOLET = "#4a3aa7"
VIOLET_L = "#8a7fd0"
GRAY = "#e1e0d9"
GRAY_D = "#898781"
INK = "#111827"
SUB = "#4b5563"
MONO = "'SFMono-Regular','JetBrains Mono','Menlo','Consolas',monospace"

parts = []
parts.append(None)  # svg 头，算出 H 后填
parts.append(
    '<defs><filter id="softshadow" x="-30%" y="-30%" width="160%" height="160%">'
    '<feDropShadow dx="0" dy="2.5" stdDeviation="3.5" flood-color="#111827" flood-opacity="0.12"/>'
    '</filter></defs>'
)
parts.append(None)  # 背景，算出 H 后填


def text(x, y, s, size=13, color=SUB, anchor="start", weight="400", mono=False):
    fam = f' font-family="{MONO}"' if mono else ''
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'fill="{color}" font-weight="{weight}"{fam}>{s}</text>')


def box(x, y, w, h, fill, title, sub=None, tcolor=INK, radius=12, stroke=None,
        dashed=False, title_mono=False, shadow=True, fs_title=15.5):
    dash = ' stroke-dasharray="6,4"' if dashed else ''
    st = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ' stroke="rgba(11,11,11,0.08)" stroke-width="1"'
    filt = ' filter="url(#softshadow)"' if shadow else ''
    s = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius}" fill="{fill}"{st}{dash}{filt}/>'
    if sub:
        s += text(x + w / 2, y + h / 2 - 4, title, fs_title, tcolor, "middle", "700", title_mono)
        s += text(x + w / 2, y + h / 2 + 16, sub, 11.5, tcolor, "middle", "400")
    else:
        s += text(x + w / 2, y + h / 2 + 5, title, fs_title, tcolor, "middle", "700", title_mono)
    return s


def tag(x, y, s, fg, bg, anchor="end"):
    w = sum(10.5 if ord(c) > 127 else 6.3 for c in s) + 14
    rx = x - w if anchor == "end" else x
    return (f'<rect x="{rx:.1f}" y="{y - 12:.1f}" width="{w:.1f}" height="18" rx="9" fill="{bg}"/>'
            + text(rx + w / 2, y + 1, s, 10.2, fg, "middle", "700", True))


def stack(x, y, w, h, n=2, d=8, radius=16):
    s = ''
    for i in range(n, 0, -1):
        s += (f'<rect x="{x + d * i}" y="{y + d * i}" width="{w}" height="{h}" rx="{radius}" '
              f'fill="#f3f2ed" stroke="#c3c2b7" stroke-width="1.2" stroke-dasharray="6,4"/>')
    return s


def harrow(x1, y, x2, color=GRAY_D):
    s = f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2 - 7:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="2"/>'
    s += f'<polygon points="{x2 - 7:.1f},{y - 5:.1f} {x2:.1f},{y:.1f} {x2 - 7:.1f},{y + 5:.1f}" fill="{color}"/>'
    return s


parts.append(text(W / 2, 48, "线程模型：TmModule 怎么变成一条正在跑的流水线", 27, INK, "middle", "800"))
parts.append(text(W / 2, 78, "workers / single / autofp 三种排班方式的拓扑差异", 14.5, SUB, "middle"))

# ---- Section A: TmModule -> TmSlot -> ThreadVars
ay = 116
parts.append(text(60, ay, "① 一份说明书，发给工人后变成上岗单", 15, INK, weight="700"))
row_y = ay + 20
bw, bh = 196, 64
x1 = 60
parts.append(box(x1, row_y, bw, bh, GRAY, "TmModule", "岗位说明书（全局唯一）", INK, title_mono=True))
x2 = x1 + bw + 178
parts.append(harrow(x1 + bw, row_y + bh / 2, x2))
parts.append(text((x1 + bw + x2) / 2, row_y + bh / 2 - 10, "TmSlotSetFuncAppend()", 11.2, SUB, "middle", mono=True))
parts.append(box(x2, row_y, bw, bh, BLUE, "TmSlot", "某工人的上岗单", "#ffffff", title_mono=True))
x3 = x2 + bw + 178
parts.append(harrow(x2 + bw, row_y + bh / 2, x3))
parts.append(text((x2 + bw + x3) / 2, row_y + bh / 2 - 10, "挂到 tm_slots 链表", 11.2, SUB, "middle"))
parts.append(box(x3, row_y, bw, bh, VIOLET, "ThreadVars", "一个工人的档案卡", "#ffffff", title_mono=True))
parts.append(text(x3 + bw + 26, row_y + bh / 2 + 5, "一个 ThreadVars 可挂一串 TmSlot（slot_next 链）", 12.5, SUB))

divider_y = row_y + bh + 34
parts.append(f'<line x1="40" y1="{divider_y}" x2="{W - 40}" y2="{divider_y}" stroke="#e1e0d9" stroke-width="1.5"/>')

# ---- Section B: workers
by = divider_y + 38
parts.append(text(60, by, "② workers（single 是它在「1 线程 / 1 网卡」下的特例）", 15, INK, weight="700"))

lane_y = by + 24
thread_w, thread_h = 910, 114
tx = 60
parts.append(stack(tx, lane_y, thread_w, thread_h))
parts.append(box(tx, lane_y, thread_w, thread_h, PAGE, "", "", stroke="#c3c2b7", dashed=True, radius=16, shadow=False))
parts.append(text(tx + 18, lane_y + 23, "每个线程一个 ThreadVars，驱动方式 pktacqloop", 12.2, SUB))
parts.append(tag(tx + thread_w - 16, lane_y + 20, 'in / out: "packetpool"', "#1d4ed8", "#e8f0fc"))
parts.append(text(tx + thread_w + 46, lane_y + thread_h / 2 + 2, "× N 个线程", 22, INK, weight="800"))
parts.append(text(tx + thread_w + 46, lane_y + thread_h / 2 + 28, "W#01 … W#N，每个都一模一样", 12.5, SUB))

slot_w, slot_h = 178, 56
slot_y = lane_y + 39
slots = [("ReceiveAFP", BLUE), ("DecodeAFP", BLUE), ("FlowWorker", ORANGE), ("RespondReject", ORANGE)]
sx = tx + 30
for i, (name, color) in enumerate(slots):
    parts.append(box(sx, slot_y, slot_w, slot_h, color, name, None, "#ffffff", radius=10, title_mono=True, fs_title=14.5))
    if i != len(slots) - 1:
        parts.append(harrow(sx + slot_w, slot_y + slot_h / 2, sx + slot_w + 30))
    sx += slot_w + 30

parts.append(text(tx + thread_w / 2, lane_y + thread_h + 44, "输入输出都是 packetpool，包全程不离开当前线程", 12, SUB, "middle"))

# ---- Section C: autofp
cy = lane_y + thread_h + 84
parts.append(text(60, cy, "③ autofp：两组线程，中间用 pickup 队列接力", 15, INK, weight="700"))

lane2_y = cy + 24
g1_w, group_h = 416, 114
gx1 = 60
parts.append(stack(gx1, lane2_y, g1_w, group_h))
parts.append(box(gx1, lane2_y, g1_w, group_h, PAGE, "", "", stroke="#c3c2b7", dashed=True, radius=16, shadow=False))
parts.append(text(gx1 + 18, lane2_y + 23, "抓包线程 RX#01 … RX#M · pktacqloop", 12.2, SUB))
parts.append(tag(gx1 + g1_w - 14, lane2_y + 20, 'in: "packetpool"', "#1d4ed8", "#e8f0fc"))
parts.append(text(gx1 + g1_w / 2, lane2_y + group_h + 44, "× M（由 af-packet 的 threads 配置决定）", 12, SUB, "middle"))

s2y = lane2_y + 39
s2x = gx1 + 22
for i, (name, color) in enumerate([("ReceiveAFP", BLUE), ("DecodeAFP", BLUE)]):
    parts.append(box(s2x, s2y, 172, slot_h, color, name, None, "#ffffff", radius=10, title_mono=True, fs_title=14))
    if i == 0:
        parts.append(harrow(s2x + 172, s2y + slot_h / 2, s2x + 172 + 28))
    s2x += 172 + 28

# queue stack (留出右侧 16px 叠层，箭头长度扩大以完整容纳 out: "flow" / in: "flow")
qx = gx1 + g1_w + 112
qw, qh = 204, 114
parts.append(harrow(gx1 + g1_w + 16, lane2_y + group_h / 2, qx, VIOLET))
parts.append(text((gx1 + g1_w + 16 + qx) / 2, lane2_y + group_h / 2 - 12, 'out: "flow"', 11.2, VIOLET, "middle", "700", True))
for i in (2, 1):
    parts.append(f'<rect x="{qx + 8 * i}" y="{lane2_y + 8 * i}" width="{qw}" height="{qh}" rx="12" '
                 f'fill="{VIOLET_L}" stroke="#ffffff" stroke-width="1.5"/>')
parts.append(box(qx, lane2_y, qw, qh, VIOLET, "pickup1 … pickupN", "每个处理线程一条队列", "#ffffff", title_mono=True, fs_title=14))
parts.append(text(qx + qw / 2 + 8, lane2_y + qh + 44, "按 flow_hash % N 选队列，同一条流永远进同一条", 12, SUB, "middle"))

# second group
gx2 = qx + qw + 16 + 96
g2_w = 390
parts.append(harrow(qx + qw + 16, lane2_y + group_h / 2, gx2, VIOLET))
parts.append(text((qx + qw + 16 + gx2) / 2, lane2_y + group_h / 2 - 12, 'in: "flow"', 11.2, VIOLET, "middle", "700", True))
parts.append(stack(gx2, lane2_y, g2_w, group_h))
parts.append(box(gx2, lane2_y, g2_w, group_h, PAGE, "", "", stroke="#c3c2b7", dashed=True, radius=16, shadow=False))
parts.append(text(gx2 + 18, lane2_y + 23, "处理线程 W#01 … W#N · varslot", 12.2, SUB))
parts.append(tag(gx2 + g2_w - 14, lane2_y + 20, 'out: "packetpool"', "#c24e1f", "#fff1e8"))
parts.append(text(gx2 + g2_w / 2, lane2_y + group_h + 44, "× N（默认按 CPU 核数算）", 12, SUB, "middle"))

s3y = lane2_y + 39
s3x = gx2 + 22
for i, (name, color) in enumerate([("FlowWorker", ORANGE), ("RespondReject", ORANGE)]):
    parts.append(box(s3x, s3y, 160, slot_h, color, name, None, "#ffffff", radius=10, title_mono=True, fs_title=14))
    if i == 0:
        parts.append(harrow(s3x + 160, s3y + slot_h / 2, s3x + 160 + 26))
    s3x += 160 + 26

H = int(lane2_y + group_h + 74)
parts[0] = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'style="background:{PAGE}" font-family="-apple-system, \'Segoe UI\', \'PingFang SC\', \'Microsoft YaHei\', sans-serif">')
parts[2] = f'<rect x="0" y="0" width="{W}" height="{H}" fill="{PAGE}"/>'
parts.append('</svg>')

out_path = os.path.join(OUT_DIR, 'suricata-thread-model-v2.svg')
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(''.join(parts))
print(f"wrote {out_path} ({W}x{H}), gx2_end={gx2 + g2_w + 16}")
