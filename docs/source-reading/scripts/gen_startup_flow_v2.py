# -*- coding: utf-8 -*-
"""生成 01 篇的 main() 启动流程图（v2 修正版）：
- 明确标出阶段 1～5，与正文 1～5 节一一对应；
- 横排串行步骤补向右箭头，避免误读为并行；
- 将 RunModeDispatch() 完整收进 SuricataInit() 总框内；
- 修正 YAML / SCLogLoadConfig() 等细节与措辞。"""
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images')

W = 960
PAGE = "#fcfcfb"
GRAY = "#e1e0d9"
GRAY_D = "#898781"
BLUE = "#2a78d6"
BLUE_BG = "#edf4fc"
BLUE_BDR = "#9fc2ec"
VIOLET = "#4a3aa7"
VIOLET_BG = "#f2f0fb"
VIOLET_BDR = "#b8b0e2"
ORANGE = "#eb6834"
ORANGE_BG = "#fdf2ec"
INK = "#111827"
SUB = "#4b5563"
MUTED = "#6b7280"
MONO = "'SFMono-Regular','JetBrains Mono','Menlo','Consolas',monospace"


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def tw(s, size):
    return sum(size * 1.0 if ord(ch) > 127 else size * 0.58 for ch in s)


def text(x, y, s, size=12.5, color=SUB, anchor="start", weight="400", mono=False):
    fam = f' font-family="{MONO}"' if mono else ''
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-size="{size}" '
            f'fill="{color}" font-weight="{weight}"{fam}>{esc(s)}</text>')


def box(x, y, w, h, fill, title, sub=None, tcolor=INK, sub_color=None, radius=11,
        stroke=None, sw=1.2, fs_title=14, fs_sub=11, shadow=True, title_mono=False):
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ' stroke="rgba(11,11,11,0.08)" stroke-width="1"'
    filt = ' filter="url(#softshadow)"' if shadow else ''
    sc = sub_color if sub_color is not None else tcolor
    s = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius}" fill="{fill}"{st}{filt}/>'
    if sub:
        s += text(x + w / 2, y + h / 2 - 4, title, fs_title, tcolor, "middle", "700", title_mono)
        s += text(x + w / 2, y + h / 2 + 15, sub, fs_sub, sc, "middle", "400")
    else:
        s += text(x + w / 2, y + h / 2 + 5, title, fs_title, tcolor, "middle", "700", title_mono)
    return s


def plain_box(x, y, w, h, fill, radius=14, stroke="#cbd5e1", sw=1.3, dashed=False):
    dash = ' stroke-dasharray="6,4"' if dashed else ''
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash}/>'


def badge(x, y, label, color, bg=None, text_color="#ffffff", size=10.5, h=22):
    w = tw(label, size) + 18
    fill = bg if bg else color
    st = f' stroke="{color}" stroke-width="1.2"' if bg else ''
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h / 2:.1f}" fill="{fill}"{st}/>'
            + text(x + w / 2, y + h / 2 + size * 0.36, label, size, text_color, "middle", "700"))


def varrow(x, y1, y2, color=GRAY_D, label=None):
    s = f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2 - 8:.1f}" stroke="{color}" stroke-width="2.2"/>'
    s += f'<polygon points="{x - 5.5:.1f},{y2 - 8:.1f} {x + 5.5:.1f},{y2 - 8:.1f} {x:.1f},{y2:.1f}" fill="{color}"/>'
    if label:
        s += text(x + 12, (y1 + y2) / 2 + 4, label, 10.8, MUTED, "start", "500")
    return s


def harrow(x1, x2, y, color=GRAY_D):
    s = f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2 - 7:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="2.0"/>'
    s += f'<polygon points="{x2 - 7:.1f},{y - 4.8:.1f} {x2:.1f},{y:.1f} {x2 - 7:.1f},{y + 4.8:.1f}" fill="{color}"/>'
    return s


defs = (
    '<defs>'
    '<filter id="softshadow" x="-20%" y="-20%" width="140%" height="140%">'
    '<feDropShadow dx="0" dy="2" stdDeviation="3.5" flood-color="#111827" flood-opacity="0.10"/>'
    '</filter>'
    '</defs>'
)

cx = W / 2
cw = 860
bx = cx - cw / 2
parts = []

# 抬头
parts.append(text(cx, 42, "main() 启动流程", 25, INK, "middle", "800"))
parts.append(text(cx, 66, "五个阶段自上而下依次推进；阶段 1～3 与第 4 阶段放行前仍由主线程主导", 12.8, SUB, "middle"))

# 入口 main()
y = 86
parts.append(box(cx - 120, y, 240, 50, GRAY, "main()", "src/main.c:20", INK, SUB,
                 radius=25, fs_title=15, fs_sub=10.5, title_mono=True))
y_prev = y + 50
y += 50 + 28
parts.append(varrow(cx, y_prev, y))

# ================================================================== 阶段 1：读懂命令
p1_h = 138
parts.append(plain_box(bx, y, cw, p1_h, BLUE_BG, radius=16, stroke=BLUE_BDR, sw=1.3))
parts.append(badge(bx + 18, y + 14, "阶段 1 · 读懂命令", BLUE))
parts.append(text(bx + 150, y + 30, "单线程解析参数、校验运行模式并加载配置", 12, SUB, weight="600"))

iw = 240
igap = 42
ix0 = cx - (3 * iw + 2 * igap) / 2
iy = y + 48
ih = 56
s1_items = [
    ("SuricataPreInit()", "早期初始化，登记所有运行模式"),
    ("SCParseCommandLine()", "argv → 全局 SCInstance"),
    ("SCLoadYamlConfig()", "加载 suricata.yaml 配置树"),
]
for i, (t, s) in enumerate(s1_items):
    ix = ix0 + i * (iw + igap)
    parts.append(box(ix, iy, iw, ih, BLUE, t, s, "#ffffff", "#e5effb",
                     radius=10, fs_title=12.8, fs_sub=10.5, title_mono=True))
    if i < 2:
        parts.append(harrow(ix + iw + 5, ix + iw + igap - 5, iy + ih / 2, BLUE))

parts.append(text(cx, y + p1_h - 14,
                  "注：期间经 SCFinalizeRunMode() 校验模式，SCStartInternalRunMode() 处理 --list-* 等提前退出模式",
                  10.8, MUTED, "middle"))

y_prev = y + p1_h
y += p1_h + 28
parts.append(varrow(cx, y_prev, y))

# ================================================================== SuricataInit() 总框（阶段 2 + 阶段 3）
init_x, init_w = bx, cw
p2_top = y + 50
init_steps = [
    ("1.", "GlobalsInitPreConfig()", "时间子系统、阈值配置、协议名表", False),
    ("2.", "读取 YAML 配置项", "调用 SCLogLoadConfig() 配置日志系统", False),
    ("3.", "RunModeInitializeThreadSettings()", "确定线程数与 CPU 亲和性", False),
    ("4.", "ParseInterfacesList()", "解析要监听的网卡或 pcap 列表", False),
    ("5.", "PostConfLoadedSetup()", "含 RegisterAllModules() 注册模块表", True),
    ("6.", "SCDropMainThreadCaps()", "按运行模式降权，只留抓包所需能力", True),
    ("7.", "PostConfLoadedDetectSetup()", "含 LoadSignatures() 编译加载规则", True),
]
step_h = 26
p2_h = 42 + len(init_steps) * step_h + 14
p3_h = 132
init_h = 50 + p2_h + 28 + p3_h + 18

parts.append(plain_box(init_x, y, init_w, init_h, "#f8f9fa", radius=18, stroke="#94a3b8", sw=1.4, dashed=True))
parts.append(text(init_x + 22, y + 31, "SuricataInit()", 15.5, INK, weight="800", mono=True))
parts.append(text(init_x + 160, y + 30, "src/suricata.c:3046  ·  包含「阶段 2 备料」与「阶段 3 搭产线」", 12, MUTED, weight="500"))

# 阶段 2 子框
p2_x, p2_w = init_x + 20, init_w - 40
parts.append(plain_box(p2_x, p2_top, p2_w, p2_h, "#ffffff", radius=13, stroke="#cbd5e1", sw=1.2))
parts.append(badge(p2_x + 16, p2_top + 12, "阶段 2 · 备料", "#475569"))
parts.append(text(p2_x + 124, p2_top + 28, "单线程按序初始化各子系统（标蓝三步后续篇章会展开）", 11.8, MUTED))

sy = p2_top + 42
for num, fn, desc, hi in init_steps:
    if hi:
        parts.append(f'<rect x="{p2_x + 16:.1f}" y="{sy - 1:.1f}" width="{p2_w - 32:.1f}" height="{step_h - 3:.1f}" rx="6" fill="{BLUE_BG}"/>')
    parts.append(text(p2_x + 26, sy + 16, num, 11.5, BLUE if hi else MUTED, weight="700", mono=True))
    parts.append(text(p2_x + 50, sy + 16, fn, 11.8, BLUE if hi else INK, weight="700", mono=True))
    parts.append(text(p2_x + 332, sy + 16, "—  " + desc, 11.5, SUB))
    sy += step_h

# 阶段 2 → 阶段 3
p3_top = p2_top + p2_h + 28
parts.append(varrow(cx, p2_top + p2_h, p3_top, VIOLET))

# 阶段 3 子框：RunModeDispatch()
p3_x, p3_w = init_x + 20, init_w - 40
parts.append(plain_box(p3_x, p3_top, p3_w, p3_h, VIOLET_BG, radius=13, stroke=VIOLET_BDR, sw=1.3))
parts.append(badge(p3_x + 16, p3_top + 12, "阶段 3 · 搭产线", VIOLET))
parts.append(text(p3_x + 142, p3_top + 28, "8. RunModeDispatch()（src/runmodes.c:409）— 组装流水线并派生线程", 12, VIOLET, weight="700"))

riw = 228
rigap = 36
rix0 = cx - (3 * riw + 2 * rigap) / 2
riy = p3_top + 46
rih = 56
rd_items = [
    ("mode->RunModeFunc()", "串起 TmModule，创建工作线程"),
    ("FlowManagerThreadSpawn() 等", "拉起管理、统计、刷盘线程"),
    ("TmThreadsSealThreads()", "封口：之后禁止再建新线程"),
]
for i, (t, s) in enumerate(rd_items):
    ix = rix0 + i * (riw + rigap)
    parts.append(box(ix, riy, riw, rih, VIOLET, t, s, "#ffffff", "#e5e1f7",
                     radius=10, fs_title=11.6, fs_sub=10.3, title_mono=True))
    if i < 2:
        parts.append(harrow(ix + riw + 4, ix + riw + rigap - 4, riy + rih / 2, VIOLET))

parts.append(text(cx, p3_top + p3_h - 12,
                  "注：新线程创建时都带 THV_PAUSE 标志，做完各自 Init 后原地待命，不会提前收包",
                  10.8, VIOLET, "middle", "500"))

y_prev = y + init_h
y += init_h + 30
parts.append(varrow(cx, y_prev, y))

# ================================================================== 阶段 4：放行
p4_h = 84
parts.append(plain_box(bx, y, cw, p4_h, BLUE_BG, radius=14, stroke=BLUE_BDR, sw=1.3))
parts.append(badge(bx + 18, y + 12, "阶段 4 · 放行", BLUE))
parts.append(text(bx + 130, y + 28, "单线程 → 多线程并发运行的分界线（src/suricata.c:3145）", 11.8, BLUE, weight="600"))
parts.append(box(bx + 18, y + 40, cw - 36, 34, BLUE,
                 "SuricataPostInit()：等全部线程 THV_INIT_DONE  →  TmThreadContinueThreads() 统一放行",
                 None, "#ffffff", radius=8, fs_title=12.2, shadow=False))

y_prev = y + p4_h
y += p4_h + 28
parts.append(varrow(cx, y_prev, y, ORANGE))

# ================================================================== 阶段 5：值守与收工
p5_h = 160
parts.append(plain_box(bx, y, cw, p5_h, ORANGE_BG, radius=14, stroke="#f3bfa8", sw=1.3))
parts.append(badge(bx + 18, y + 12, "阶段 5 · 值守与收工", ORANGE))
parts.append(text(bx + 168, y + 28, "主线程不再碰数据包，专职响应信号与健康检查（src/suricata.c:2956）", 11.8, "#b44a1e", weight="600"))

parts.append(box(cx - 230, y + 42, 460, 46, ORANGE,
                 "SuricataMainLoop()", "每 10ms 检查线程存活、SIGHUP 轮转日志、SIGUSR2 热重载规则",
                 "#ffffff", "#fde9df", radius=9, fs_title=13.5, fs_sub=10.5, shadow=False, title_mono=True))
parts.append(varrow(cx, y + 88, y + 108, GRAY_D, "收到 SIGINT / SIGTERM"))
parts.append(box(cx - 230, y + 108, 460, 40, GRAY,
                 "SuricataShutdown() → GlobalsDestroy()", "设 THV_KILL 等线程退出，释放全局资源",
                 INK, SUB, radius=9, fs_title=12.2, fs_sub=10.2, shadow=False, title_mono=True))

H = int(y + p5_h + 26)

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
    f'style="background:{PAGE}" font-family="-apple-system, \'Segoe UI\', \'PingFang SC\', \'Microsoft YaHei\', sans-serif">'
    + defs
    + f'<rect x="0" y="0" width="{W}" height="{H}" fill="{PAGE}"/>'
    + ''.join(parts)
    + '</svg>'
)

out_path = os.path.join(OUT_DIR, 'suricata-startup-flow-v2.svg')
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(svg)
print("H=", H)
