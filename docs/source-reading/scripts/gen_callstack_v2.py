# -*- coding: utf-8 -*-
"""生成 02 篇的调用栈对比图（v2 优化版）：
- pktacqloop 与 varslot 两种驱动方式在 TmThreadsSlotVarRun() 会合；
- 左列 FlowWorker()/RespondRejectFunc() 标明「仅 workers」，避免与 autofp 混淆；
- 中间通道改为水平胶囊标签，可读性更强。
所有函数名与行号均对照 suricata-8.0.7 源码核实。"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'suricata-callstack-v2.svg')

W = 1560
PAGE = "#fcfcfb"
INK, SUB, MUTED = "#111827", "#4b5563", "#6b7280"
MONO = "'SFMono-Regular','JetBrains Mono','Menlo','Consolas',monospace"
STYLE = {  # 填充色, 边框色, 函数名颜色
    "main":     ("#e1e0d9", "#c3c2b7", INK),
    "cap":      ("#e3eefb", "#6da7ec", "#184f95"),
    "disp":     ("#ecebf7", "#8a7fd0", "#4a3aa7"),
    "merge":    ("#fff1e8", "#eb6834", "#c24e1f"),
    "mod":      ("#ffffff", "#f3b394", "#c24e1f"),
    "mod_wk":   ("#fffaf7", "#e8a888", "#c24e1f"),
    "queue":    ("#ecebf7", "#8a7fd0", "#4a3aa7"),
}
INDENT, ROW_GAP = 32, 10

parts = []


def text(x, y, s, size, color, anchor="start", weight="400", mono=False):
    fam = f' font-family="{MONO}"' if mono else ''
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{color}"{fam}>{s}</text>')


def arrow_head(x, y, direction, color):
    if direction == "right":
        pts = f"{x - 8:.1f},{y - 5:.1f} {x:.1f},{y:.1f} {x - 8:.1f},{y + 5:.1f}"
    else:
        pts = f"{x + 8:.1f},{y - 5:.1f} {x:.1f},{y:.1f} {x + 8:.1f},{y + 5:.1f}"
    return f'<polygon points="{pts}" fill="{color}"/>'


def column(x0, width, y0, rows):
    """画一列调用栈。rows: (level, name, loc, desc, style, badge_txt)。"""
    boxes = []
    y = y0
    for level, name, loc, desc, style, badge_txt in rows:
        x = x0 + level * INDENT
        w = width - level * INDENT
        h = 52 if desc else 38
        fill, stroke, ncolor = STYLE[style]
        sw = 2 if style == "merge" else 1.2
        dash = ' stroke-dasharray="5,3"' if style == "mod_wk" else ''
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="9" '
                     f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
        ny = y + (21 if desc else 24)
        parts.append(text(x + 14, ny, name, 13.5, ncolor, weight="700", mono=True))
        if badge_txt:
            bw = 74
            bx = x + w - 12 - bw
            if loc:
                bx = x + 230
            parts.append(f'<rect x="{bx:.1f}" y="{ny - 13:.1f}" width="{bw}" height="18" rx="9" fill="#fde3d3"/>')
            parts.append(text(bx + bw / 2, ny - 0.5, badge_txt, 10, "#b44a1e", "middle", "700"))
        if loc:
            parts.append(text(x + w - 12, ny, loc, 10.8, MUTED, "end", mono=True))
        if desc:
            parts.append(text(x + 14, y + 41, desc, 11.4, SUB))
        boxes.append((x, y, w, h, level))
        y += h + ROW_GAP
    # 父子缩进连线
    for i, (x, y, w, h, level) in enumerate(boxes):
        if level == 0:
            continue
        for j in range(i - 1, -1, -1):
            px, py, pw, ph, plevel = boxes[j]
            if plevel == level - 1:
                lx = px + 14
                parts.append(f'<path d="M {lx:.1f} {py + ph:.1f} L {lx:.1f} {y + h / 2:.1f} L {x:.1f} {y + h / 2:.1f}" '
                             f'fill="none" stroke="#c3c2b7" stroke-width="1.5"/>')
                break
    return boxes


parts.append(text(W / 2, 48, "一个包在线程里的调用栈", 26, INK, "middle", "800"))
parts.append(text(W / 2, 76, "两种驱动方式最后都汇到同一个 for 循环：同一个包，在同一个线程的调用栈上走完整条工位链", 13.8, SUB, "middle"))

LX, RX, CW = 64, 848, 648
HEAD_Y = 118
parts.append(text(LX, HEAD_Y, "pktacqloop", 17, INK, weight="800", mono=True))
parts.append(text(LX + 118, HEAD_Y, "workers 线程 / autofp 抓包线程", 13, SUB))
parts.append(text(RX, HEAD_Y, "varslot", 17, INK, weight="800", mono=True))
parts.append(text(RX + 86, HEAD_Y, "autofp 处理线程", 13, SUB))

left_rows = [
    (0, "TmThreadsSlotPktAcqLoop()", "tm-threads.c:310", "线程主函数：初始化各 slot → 等放行 → 调用链头的 PktAcqLoop", "main", None),
    (1, "ReceiveAFPLoop()", "source-af-packet.c:1300", "链头 ReceiveAFP 的抓包循环，开头先记下 ptv-&gt;slot = s-&gt;slot_next", "cap", None),
    (2, "AFPReadFromRing()", "source-af-packet.c:887", "从环形缓冲区取一帧，装进 Packet", "cap", None),
    (3, "TmThreadsSlotProcessPkt()", "tm-threads.h:195", "把包交给 ptv-&gt;slot，也就是链上剩下的工位", "disp", None),
    (4, "TmThreadsSlotVarRun()", "tm-threads.c:133", "for 循环，顺着 slot_next 逐个调用 SlotFunc", "merge", None),
    (5, "DecodeAFP()", "source-af-packet.c:2771", "", "mod", None),
    (5, "FlowWorker()", "flow-worker.c:559", "", "mod_wk", "仅 workers"),
    (5, "RespondRejectFunc()", "respond-reject.c:65", "", "mod_wk", "仅 workers"),
    (4, "tv-&gt;tmqh_out(tv, p)", "", "workers：还回包池　autofp：按流哈希塞进 pickup 队列", "queue", None),
]
lb = column(LX, CW, HEAD_Y + 22, left_rows)

merge_y = lb[4][1]
right_rows = [
    (0, "TmThreadsSlotVar()", "tm-threads.c:410", "线程主函数：初始化各 slot → 等放行 → while 循环取包", "main", None),
    (1, "tv-&gt;tmqh_in(tv)", "tmqh-flow.c:98", "TmqhInputFlow：从自己那条 pickup 队列取一个包", "queue", None),
    (1, "TmThreadsSlotVarRun()", "tm-threads.c:133", "同一个函数：顺着 slot_next 逐个调用 SlotFunc", "merge", None),
    (2, "FlowWorker()", "flow-worker.c:559", "", "mod", None),
    (2, "RespondRejectFunc()", "respond-reject.c:65", "", "mod", None),
    (1, "tv-&gt;tmqh_out(tv, p)", "tmqh-packetpool.c:305", "TmqhOutputPacketpool：还回包池", "queue", None),
]
right_y0 = merge_y - (52 + ROW_GAP) * 2
rb = column(RX, CW, right_y0, right_rows)

# 会合处高亮带 + 中间胶囊标签
band_y = merge_y - 8
parts.insert(0, f'<rect x="{LX - 26}" y="{band_y:.1f}" width="{RX + CW - LX + 52}" height="68" rx="12" fill="#fde3d3" opacity="0.55"/>')
mid_x = (LX + CW + RX) / 2
parts.append(f'<rect x="{mid_x - 36:.1f}" y="{merge_y + 13:.1f}" width="72" height="24" rx="12" fill="#eb6834"/>')
parts.append(text(mid_x, merge_y + 29, "两路汇合", 11, "#ffffff", "middle", "700"))

# 左列循环箭头：tmqh_out → 回到 AFPReadFromRing
qx, qy, qw, qh, _ = lb[8]
ax, ay, aw, ah, _ = lb[2]
loop_x = LX - 24
parts.append(f'<path d="M {qx:.1f} {qy + qh / 2:.1f} L {loop_x:.1f} {qy + qh / 2:.1f} '
             f'L {loop_x:.1f} {ay + ah / 2:.1f} L {ax - 2:.1f} {ay + ah / 2:.1f}" '
             f'fill="none" stroke="{MUTED}" stroke-width="1.6" stroke-dasharray="5,4"/>')
parts.append(arrow_head(ax, ay + ah / 2, "right", MUTED))
parts.append(f'<text x="{loop_x - 8:.1f}" y="{(qy + ay) / 2:.1f}" text-anchor="middle" font-size="11.5" '
             f'fill="{MUTED}" transform="rotate(-90 {loop_x - 8:.1f} {(qy + ay) / 2:.1f})">抓下一个包</text>')

# 右列循环箭头：tmqh_out → 回到 tmqh_in
ox, oy, ow, oh, _ = rb[5]
ix, iy, iw, ih, _ = rb[1]
rloop_x = RX + CW + 24
parts.append(f'<path d="M {ox + ow:.1f} {oy + oh / 2:.1f} L {rloop_x:.1f} {oy + oh / 2:.1f} '
             f'L {rloop_x:.1f} {iy + ih / 2:.1f} L {ix + iw + 2:.1f} {iy + ih / 2:.1f}" '
             f'fill="none" stroke="{MUTED}" stroke-width="1.6" stroke-dasharray="5,4"/>')
parts.append(arrow_head(ix + iw, iy + ih / 2, "left", MUTED))
parts.append(f'<text x="{rloop_x + 8:.1f}" y="{(oy + iy) / 2:.1f}" text-anchor="middle" font-size="11.5" '
             f'fill="{MUTED}" transform="rotate(90 {rloop_x + 8:.1f} {(oy + iy) / 2:.1f})">取下一个包</text>')

# autofp 跨列传递箭头（水平两行白底胶囊标签）
cross_y1 = qy + qh / 2
cross_y2 = iy + ih / 2
parts.append(f'<path d="M {qx + qw:.1f} {cross_y1:.1f} L {mid_x:.1f} {cross_y1:.1f} '
             f'L {mid_x:.1f} {cross_y2:.1f} L {ix - 2:.1f} {cross_y2:.1f}" '
             f'fill="none" stroke="#8a7fd0" stroke-width="2.0" stroke-dasharray="6,4"/>')
parts.append(arrow_head(ix, cross_y2, "right", "#8a7fd0"))
lbl_y = cross_y1 - 46
parts.append(f'<rect x="{mid_x - 62:.1f}" y="{lbl_y:.1f}" width="124" height="38" rx="9" '
             f'fill="#ffffff" stroke="#b8b0e2" stroke-width="1.2"/>')
parts.append(text(mid_x, lbl_y + 15.5, "autofp 经 pickup", 10.5, "#4a3aa7", "middle", "700"))
parts.append(text(mid_x, lbl_y + 30.5, "按 flow_hash 分发", 10.2, MUTED, "middle", "500"))

bottom = max(qy + qh, oy + oh) + 38
parts.append(text(LX, bottom, "注：虚线边框的 FlowWorker() / RespondRejectFunc() 仅在 workers 模式下位于左列；autofp 抓包线程跑到 DecodeAFP() 即交队列。省略了错误处理与隧道伪包处理。", 11.6, MUTED))

H = int(bottom + 28)
head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'style="background:{PAGE}" font-family="-apple-system, \'Segoe UI\', \'PingFang SC\', \'Microsoft YaHei\', sans-serif">'
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="{PAGE}"/>')

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(head + ''.join(parts) + '</svg>')
print(f"wrote {OUT} ({W}x{H})")
