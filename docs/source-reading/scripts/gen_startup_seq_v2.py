# -*- coding: utf-8 -*-
"""生成 01 篇的启动并发时序图：突出「原地待命 → 统一放行 → 三条线各自独立循环」。"""
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images')

W = 1200
PAGE = "#fcfcfb"
BLUE = "#2a78d6"
BLUE_L = "#6da7ec"
BLUE_BG = "#edf4fc"
VIOLET = "#4a3aa7"
VIOLET_L = "#9085e9"
VIOLET_BG = "#f0eef9"
ORANGE = "#eb6834"
ORANGE_BG = "#fdf2ec"
GRAY = "#e1e0d9"
GRAY_D = "#898781"
GRAY_BG = "#f5f4f0"
INK = "#111827"
SUB = "#4b5563"
MUTED = "#6b7280"
MONO = "'SFMono-Regular','JetBrains Mono','Menlo','Consolas',monospace"


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def tw(s, size):
    return sum(size * 1.0 if ord(ch) > 127 else size * 0.58 for ch in s)


def text(x, y, s, size=12.5, color=SUB, anchor="start", weight="400", mono=False, style="normal"):
    fam = f' font-family="{MONO}"' if mono else ''
    st = f' font-style="{style}"' if style != "normal" else ''
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'fill="{color}" font-weight="{weight}"{fam}{st}>{esc(s)}</text>')


def box(x, y, w, h, fill, title, sub=None, tcolor=INK, radius=10, stroke=None, sw=1.2,
        fs_title=14.5, fs_sub=11, shadow=True, dash=None):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ' stroke="rgba(11,11,11,0.08)" stroke-width="1"'
    d = f' stroke-dasharray="{dash}"' if dash else ''
    filt = ' filter="url(#softshadow)"' if shadow else ''
    s = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius}" fill="{fill}"{st}{d}{filt}/>'
    if sub:
        s += text(x + w / 2, y + h / 2 - 4, title, fs_title, tcolor, "middle", "700")
        s += text(x + w / 2, y + h / 2 + 15, sub, fs_sub, tcolor, "middle", "400")
    else:
        s += text(x + w / 2, y + h / 2 + 5, title, fs_title, tcolor, "middle", "700")
    return s


def lifeline(x, y1, y2, color="#c3c2b7", dashed=True, sw=1.8):
    dash = ' stroke-dasharray="5,5"' if dashed else ''
    return f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{sw}"{dash}/>'


def pill_label(cx, cy, label, color, bg=PAGE, border=None, size=11, h=20, mono=False, weight="700"):
    w = tw(label, size) + 16
    st = f' stroke="{border}" stroke-width="1"' if border else ''
    return (f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h / 2:.1f}" '
            f'fill="{bg}"{st}/>' + text(cx, cy + size * 0.36, label, size, color, "middle", weight, mono))


def hline(x1, x2, y, color, label=None, label_cx=None, label_dy=-11, dashed=False, mono=False, sw=2.0):
    dash = ' stroke-dasharray="5,4"' if dashed else ''
    end = x2 - 8 if x2 > x1 else x2 + 8
    s = f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{end:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="{sw}"{dash}/>'
    s += f'<polygon points="{end:.1f},{y - 4.8:.1f} {x2:.1f},{y:.1f} {end:.1f},{y + 4.8:.1f}" fill="{color}"/>'
    if label:
        lx = label_cx if label_cx is not None else (x1 + x2) / 2
        s += pill_label(lx, y + label_dy, label, color, bg=PAGE, size=11, h=19, mono=mono,
                        weight="700" if not dashed else "600")
    return s


def actbar(x, y, h, w, color):
    return f'<rect x="{x - w / 2:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" fill="{color}"/>'


def cross_mark(x, y, r=7, color=GRAY_D):
    return (f'<line x1="{x - r:.1f}" y1="{y - r:.1f}" x2="{x + r:.1f}" y2="{y + r:.1f}" '
            f'stroke="{color}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<line x1="{x + r:.1f}" y1="{y - r:.1f}" x2="{x - r:.1f}" y2="{y + r:.1f}" '
            f'stroke="{color}" stroke-width="2.4" stroke-linecap="round"/>')


def run_card(cx, y, w, h, color, bg, title, line1, line2):
    """并发运行期泳道卡片：顶部色条 + 主标题 + 两行边界说明。"""
    x = cx - w / 2
    s = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="12" '
         f'fill="#ffffff" stroke="{color}" stroke-width="1.6" filter="url(#softshadow)"/>')
    s += f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="44" rx="12" fill="{color}"/>'
    s += f'<rect x="{x:.1f}" y="{y + 30:.1f}" width="{w:.1f}" height="14" fill="{color}"/>'
    s += text(cx, y + 28, title, 14, "#ffffff", "middle", "700")
    s += f'<rect x="{x + 12:.1f}" y="{y + 56:.1f}" width="{w - 24:.1f}" height="28" rx="7" fill="{bg}"/>'
    s += text(cx, y + 74.5, line1, 11.8, color, "middle", "700")
    s += text(cx, y + 109, line2, 11.5, SUB, "middle", "400")
    return s


# ================================================================== 坐标规划
lane_x = {"main": 200, "worker": 600, "mgmt": 1000}

top = 96
header_w, header_h = 276, 58
bottom_of_header = top + header_h

y_p1 = bottom_of_header + 24
p1_h = 62

y_spawn_w = y_p1 + p1_h + 44
y_wait_w = y_spawn_w + 14
wait_h = 56
wait_w = 196
y_spawn_m = y_wait_w + wait_h + 26
y_wait_m = y_spawn_m + 14

y_ready_w = y_wait_m + wait_h + 24
y_ready_m = y_ready_w + 28

y_postinit = y_ready_m + 34
postinit_h = 46

# 放行分界线
y_gate = y_postinit + postinit_h + 34

# 并发运行大框
y_par_box = y_gate + 28
par_box_h = 232
y_card = y_par_box + 48
card_w, card_h = 290, 134

# 停止与退出
y_stop = y_par_box + par_box_h + 46
y_kill_w = y_stop + 34
y_kill_m = y_kill_w + 32

y_end = y_kill_m + 38
end_w, end_h = 310, 50

H = int(y_end + end_h + 28)

# ================================================================== 组装 SVG
defs = (
    '<defs>'
    '<filter id="softshadow" x="-20%" y="-20%" width="140%" height="140%">'
    '<feDropShadow dx="0" dy="2" stdDeviation="3.5" flood-color="#111827" flood-opacity="0.10"/>'
    '</filter>'
    '</defs>'
)

bg_layer = []
fg_layer = []

# 抬头
fg_layer.append(text(W / 2, 42, "启动过程中：谁在什么时候被谁拉起来", 25, INK, "middle", "800"))
fg_layer.append(text(W / 2, 68, "从单线程初始化，到清掉 THV_PAUSE 统一放行，再到三条线各跑各的循环", 13.5, SUB, "middle"))

# 泳道生命线（底层，先画）
bg_layer.append(lifeline(lane_x["main"], bottom_of_header, y_end, "#c3c2b7"))
# 尚未创建阶段：浅灰淡虚线 + 轻量标签
y_unborn_lbl = (bottom_of_header + y_spawn_w) / 2
bg_layer.append(
    f'<line x1="{lane_x["worker"]:.1f}" y1="{bottom_of_header:.1f}" '
    f'x2="{lane_x["worker"]:.1f}" y2="{y_spawn_w:.1f}" '
    f'stroke="#dcdad2" stroke-width="1.4" stroke-dasharray="3,5"/>'
)
bg_layer.append(
    f'<line x1="{lane_x["mgmt"]:.1f}" y1="{bottom_of_header:.1f}" '
    f'x2="{lane_x["mgmt"]:.1f}" y2="{y_spawn_m:.1f}" '
    f'stroke="#dcdad2" stroke-width="1.4" stroke-dasharray="3,5"/>'
)
bg_layer.append(pill_label(lane_x["worker"], y_unborn_lbl, "尚未创建", "#9ca3af", bg=PAGE, size=10.5, h=18, weight="400"))
bg_layer.append(pill_label(lane_x["mgmt"], y_unborn_lbl, "尚未创建", "#9ca3af", bg=PAGE, size=10.5, h=18, weight="400"))
# 创建后：彩色生命线
bg_layer.append(lifeline(lane_x["worker"], y_spawn_w, y_kill_w, BLUE_L))
bg_layer.append(lifeline(lane_x["mgmt"], y_spawn_m, y_kill_m, VIOLET_L))

# 并发运行大框（底层，包裹三条卡片）
par_x, par_w = 40, W - 80
bg_layer.append(
    f'<rect x="{par_x}" y="{y_par_box}" width="{par_w}" height="{par_box_h}" rx="16" '
    f'fill="#f6f7f9" stroke="#cbd5e1" stroke-width="1.4" stroke-dasharray="6,5"/>'
)

# 泳道表头
headers = [
    ("main", "主线程", "main() 一路跑下来的那条线", GRAY, INK),
    ("worker", "工作线程组", "Receive → Decode → FlowWorker → …", BLUE, "#ffffff"),
    ("mgmt", "管理线程组", "FlowManager / FlowRecycler / Stats / LogFlush", VIOLET, "#ffffff"),
]
for key, title, sub, fill, tc in headers:
    fg_layer.append(box(lane_x[key] - header_w / 2, top, header_w, header_h, fill, title, sub, tc,
                        fs_title=15, fs_sub=10.5))

# 阶段 1：主线程独自初始化
fg_layer.append(actbar(lane_x["main"], y_p1, p1_h, 30, GRAY_D))
fg_layer.append(text(lane_x["main"] + 28, y_p1 + 23, "PreInit → ParseCommandLine → LoadYamlConfig", 12, SUB, weight="600"))
fg_layer.append(text(lane_x["main"] + 28, y_p1 + 45, "→ SuricataInit() 前 7 步（单线程独自完成）", 12, MUTED))

# 阶段 2：派生线程（带 THV_PAUSE）
fg_layer.append(hline(lane_x["main"] + 15, lane_x["worker"] - 8, y_spawn_w, BLUE,
                      "RunModeDispatch() → TmThreadSpawn()（带 THV_PAUSE）", label_cx=400))
fg_layer.append(hline(lane_x["main"] + 15, lane_x["mgmt"] - 8, y_spawn_m, VIOLET,
                      "FlowManagerThreadSpawn() 等（带 THV_PAUSE）", label_cx=800))

# 工作线程组 & 管理线程组：Init 后原地待命
fg_layer.append(box(lane_x["worker"] - wait_w / 2, y_wait_w, wait_w, wait_h, BLUE_BG,
                    "Init 完成 · 原地待命", "停在 THV_PAUSE，不收包", BLUE,
                    radius=9, stroke=BLUE_L, sw=1.4, fs_title=12.5, fs_sub=10.5, shadow=False, dash="4,3"))
fg_layer.append(box(lane_x["mgmt"] - wait_w / 2, y_wait_m, wait_w, wait_h, VIOLET_BG,
                    "Init 完成 · 原地待命", "停在 THV_PAUSE，不扫表", VIOLET,
                    radius=9, stroke=VIOLET_L, sw=1.4, fs_title=12.5, fs_sub=10.5, shadow=False, dash="4,3"))

# 回传 THV_INIT_DONE
fg_layer.append(hline(lane_x["worker"], lane_x["main"] + 16, y_ready_w, GRAY_D,
                      "THV_INIT_DONE", label_cx=400, dashed=True, mono=True))
fg_layer.append(hline(lane_x["mgmt"], lane_x["main"] + 16, y_ready_m, GRAY_D,
                      "THV_INIT_DONE", label_cx=800, dashed=True, mono=True))

# SuricataPostInit()
fg_layer.append(actbar(lane_x["main"], y_postinit, postinit_h, 30, GRAY_D))
fg_layer.append(text(lane_x["main"] + 28, y_postinit + 20, "SuricataPostInit()：等全部线程 Init 完成", 12.2, INK, weight="700"))
fg_layer.append(text(lane_x["main"] + 28, y_postinit + 38, "随后调用 TmThreadContinueThreads() 统一发令", 11.5, MUTED))

# 放行分界线（单线程 → 多线程并发）
fg_layer.append(
    f'<line x1="60" y1="{y_gate}" x2="{W - 60}" y2="{y_gate}" '
    f'stroke="{ORANGE}" stroke-width="2" stroke-dasharray="8,5"/>'
)
fg_layer.append(pill_label(W / 2, y_gate,
                           "放行分界线 · TmThreadContinueThreads() 清掉 THV_PAUSE，三条线同时进入并发运行",
                           ORANGE, bg=ORANGE_BG, border=ORANGE, size=11.5, h=24))

# 并发运行区标题
fg_layer.append(text(W / 2, y_par_box + 29,
                     "并发运行期：三条线各跑各的循环，热路径互不阻塞", 13.5, INK, "middle", "800"))

# 三个并行循环卡片
fg_layer.append(run_card(
    lane_x["main"], y_card, card_w, card_h, ORANGE, ORANGE_BG,
    "↻  SuricataMainLoop()",
    "每 10ms 轮询信号与线程存活",
    "不碰数据包，也不催促工作线程"
))
fg_layer.append(run_card(
    lane_x["worker"], y_card, card_w, card_h, BLUE, BLUE_BG,
    "↻  抓包 → 解码 → 检测 → 输出",
    "W#01 … W#N 各自独立跑完整流水线",
    "不等主线程发令，不等管理线程扫表"
))
fg_layer.append(run_card(
    lane_x["mgmt"], y_card, card_w, card_h, VIOLET, VIOLET_BG,
    "↻  Flow 清理 / 统计 / 刷盘",
    "按各自定时周期在后台巡检",
    "不阻塞工作线程的收包热路径"
))

# 并发边界注释
fg_layer.append(text(
    W / 2, y_par_box + par_box_h - 19,
    "注：「互不等待」指各自独立循环、不互相卡住热路径；仅在访问共享 Flow 表（按桶短锁）或收到主线程标志（SIGUSR2 / THV_KILL）时才发生交互",
    11.2, MUTED, "middle", "400"
))

# 退出阶段
fg_layer.append(hline(lane_x["main"] - 70, lane_x["main"] - 8, y_stop, GRAY_D))
fg_layer.append(text(lane_x["main"] - 80, y_stop + 4, "SIGINT / SIGTERM", 11.5, SUB, "end", "600", mono=True))

fg_layer.append(hline(lane_x["main"] + 8, lane_x["worker"] - 10, y_kill_w, GRAY_D,
                      "TmThreadKillThreads() · 设 THV_KILL", label_cx=400, dashed=True))
fg_layer.append(hline(lane_x["main"] + 8, lane_x["mgmt"] - 10, y_kill_m, GRAY_D,
                      "设 THV_KILL", label_cx=800, dashed=True))

# 线程退出标记
fg_layer.append(cross_mark(lane_x["worker"], y_kill_w))
fg_layer.append(cross_mark(lane_x["mgmt"], y_kill_m))
fg_layer.append(text(lane_x["worker"] + 16, y_kill_w + 4, "各自收尾退出", 11, MUTED))
fg_layer.append(text(lane_x["mgmt"] + 16, y_kill_m + 4, "各自收尾退出", 11, MUTED))

# 主线程收尾
fg_layer.append(box(lane_x["main"] - end_w / 2, y_end, end_w, end_h, GRAY,
                    "SuricataShutdown() → GlobalsDestroy()", None, INK, fs_title=12.5))

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
    f'style="background:{PAGE}" font-family="-apple-system, \'Segoe UI\', \'PingFang SC\', \'Microsoft YaHei\', sans-serif">'
    + defs
    + f'<rect x="0" y="0" width="{W}" height="{H}" fill="{PAGE}"/>'
    + ''.join(bg_layer)
    + ''.join(fg_layer)
    + '</svg>'
)

out_path = os.path.join(OUT_DIR, 'suricata-startup-sequence-v2.svg')
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(svg)
print("H=", H)
