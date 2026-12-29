# -*- coding: utf-8 -*-
"""Suricata 8.0.7 分层架构全景图生成器（v2 修正版）。
布局：顶部总览抬头 | 左：控制平面 | 中：数据平面（Worker 全栈流水线） | 右：后台管理与跨线程共享状态 | 底：基础设施层。
所有函数名、模块名、文件名均对照 Suricata v8.0.7 源码核实。"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'images', 'suricata-architecture-v2.svg')

W = 1920
FONT_SANS = "-apple-system, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', 'Segoe UI', sans-serif"
FONT_MONO = "'JetBrains Mono', 'SFMono-Regular', 'SF Mono', 'Menlo', 'Consolas', monospace"

# ------------------------------------------------------------------ 语义化高对比度配色体系 (WCAG >= 4.5)
PAGE_BG = "#F4F3EE"       # 暖米灰画布底色，护眼且凸显白卡层次
SURFACE = "#FFFFFF"       # 纯白卡片表面
INK = "#111827"           # 主标题深炭黑
SUB = "#374151"           # 正文深灰
MUTED = "#6B7280"         # 辅助注释中灰
LINE = "#E5E7EB"          # 卡片内部分割线

# 语义色：(主色/边框色, 深文字色, 浅底色, 徽章/强调浅底)
PAL = {
    "src":    ("#475569", "#334155", "#F8FAFC", "#E2E8F0"),  # 流量源：石板灰
    "cap":    ("#2563EB", "#1D4ED8", "#EFF6FF", "#DBEAFE"),  # 采集层：钴蓝
    "dec":    ("#D97706", "#B45309", "#FFFBEB", "#FEF3C7"),  # 解码层：琥珀橙
    "flow":   ("#0D9488", "#0F766E", "#F0FDFA", "#CCFBF1"),  # 流与重组：青碧色
    "stream": ("#0891B2", "#0E7490", "#ECFEFF", "#CFFAFE"),  # TCP 重组：深青色
    "app":    ("#CA8A04", "#A16207", "#FEFCE8", "#FEF08A"),  # 应用层：暖金棕
    "det":    ("#DB2777", "#BE185D", "#FDF2F8", "#FCE7F3"),  # 规则检测：玫红
    "out":    ("#16A34A", "#15803D", "#F0FDF4", "#DCFCE7"),  # 事件输出：翠绿
    "ips":    ("#DC2626", "#B91C1C", "#FEF2F2", "#FEE2E2"),  # IPS 裁决：赤红
    "ctl":    ("#4F46E5", "#4338CA", "#EEF2FF", "#E0E7FF"),  # 控制平面：靛紫
    "mgmt":   ("#7C3AED", "#6D28D9", "#F5F3FF", "#EDE9FE"),  # 后台管理：紫罗兰
    "base":   ("#1E293B", "#F8FAFC", "#334155", "#475569"),  # 基础设施：深岩石蓝
}


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def tw(s, size):
    """估算文本像素宽度：中文字符按 1.0 倍字号，ASCII 按 0.58 倍字号。"""
    return sum(size * 1.0 if ord(ch) > 127 else size * 0.58 for ch in s)


o = []


def rect(x, y, w, h, fill, stroke="none", sw=1, r=12, dash=None, shadow=False):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    f = ' filter="url(#sh)"' if shadow else ''
    o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" '
             f'stroke="{stroke}" stroke-width="{sw}"{d}{f}/>')


def text(x, y, s, size=13, color=SUB, anchor="start", weight=400, mono=False, spacing=None):
    fam = f' font-family="{FONT_MONO}"' if mono else ''
    ls = f' letter-spacing="{spacing}"' if spacing else ''
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" '
             f'font-weight="{weight}"{fam}{ls}>{esc(s)}</text>')


def line(x1, y1, x2, y2, color=LINE, sw=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{sw}"{d}/>')


def arrow(x1, y1, x2, y2, key="src", sw=2.2, dash=None):
    col = PAL[key][0]
    d = f' stroke-dasharray="{dash}"' if dash else ''
    o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{sw}"{d} '
             f'marker-end="url(#ah_{key})"/>')


def path_arrow(dstr, key="src", sw=2.0, dash=None, start_marker=False):
    col = PAL[key][0]
    d = f' stroke-dasharray="{dash}"' if dash else ''
    sm = f' marker-start="url(#ah_{key})"' if start_marker else ''
    o.append(f'<path d="{dstr}" fill="none" stroke="{col}" stroke-width="{sw}"{d}{sm} marker-end="url(#ah_{key})"/>')


def pill(x, y, label, key, size=11, h=24, mono=True, filled=False):
    main_c, txt_c, bg_c, bdr_c = PAL[key]
    w = tw(label, size) + 20
    if filled:
        rect(x, y, w, h, main_c, r=h / 2)
        text(x + w / 2, y + h / 2 + size * 0.36, label, size, "#FFFFFF", "middle", 700, mono)
    else:
        rect(x, y, w, h, bg_c, stroke=bdr_c, sw=1.2, r=h / 2)
        text(x + w / 2, y + h / 2 + size * 0.36, label, size, txt_c, "middle", 700, mono)
    return w


def pills_flow(x, y, labels, key, gap=7, size=10.5, h=23, max_x=None, highlight_first=False):
    cx = x
    for i, lb in enumerate(labels):
        w = tw(lb, size) + 20
        if max_x and cx + w > max_x:
            cx, y = x, y + h + 6
        pill(cx, y, lb, key, size, h, mono=True, filled=(highlight_first and i == 0))
        cx += w + gap
    return y + h


def step_badge(x, y, num_str, key, size=30):
    main_c = PAL[key][0]
    rect(x, y, size, size, main_c, r=8)
    text(x + size / 2, y + size * 0.68, num_str, 13, "#FFFFFF", "middle", 800, True)


# ================================================================== 顶部抬头区 (Header)
M = 32
rect(0, 0, W, 98, "#FFFFFF", stroke="#E5E7EB", sw=1, r=0)
rect(M, 20, 48, 48, "#0F172A", r=12, shadow=True)
text(M + 24, 53, "S", 26, "#38BDF8", "middle", 800, True)

text(M + 64, 44, "Suricata 威胁检测引擎 · 架构全景图", 26, INK, weight=800)
pill(M + 492, 23, "v8.0.7 · 源码级核实", "cap", 11, 24, mono=True, filled=False)
text(M + 64, 71, "遵循数据包生命周期：左侧「控制平面」完成初始化与规则编译，中间「数据平面」在单 Worker 线程内串行跑完七道核心工序，右侧「管理平面」异步维护跨线程共享状态。", 13, SUB)

# 图例卡 (右上角)
LEG_W, LEG_H = 500, 56
LEG_X, LEG_Y = W - M - LEG_W, 21
rect(LEG_X, LEG_Y, LEG_W, LEG_H, "#F8FAFC", stroke="#E2E8F0", sw=1, r=10)
text(LEG_X + 16, LEG_Y + 22, "连线语义图例", 11, MUTED, weight=700)
legs = [
    ("数据平面包流转 (零拷贝)", "cap", None, LEG_X + 16, LEG_Y + 41),
    ("控制/规则注入", "ctl", "6,4", LEG_X + 206, LEG_Y + 41),
    ("后台状态巡检与共享访问", "mgmt", "3,3", LEG_X + 336, LEG_Y + 41),
]
for lb, k, dsh, lx, ly in legs:
    line(lx, ly - 4, lx + 26, ly - 4, PAL[k][0], 2.2, dsh)
    text(lx + 32, ly, lb, 11.5, SUB, weight=600)

# ================================================================== 三栏布局几何参数
TOP = 116
LX, LW = M, 316                       # 左栏：控制平面
GAP_COL = 24
CX = LX + LW + GAP_COL                # 中栏：数据平面 (x = 372)
RW = 316
RX = W - M - RW                       # 右栏：后台管理与共享状态 (x = 1572)
CW = RX - GAP_COL - CX                # 中栏宽度 (w = 1176)
STRIP = 176                           # 数据平面左侧阶段铭牌宽


def section_banner(x, y, w, cn_title, en_tag, subtitle, key):
    main_c, txt_c, bg_c, bdr_c = PAL[key]
    rect(x, y, w, 34, bg_c, stroke=bdr_c, sw=1.2, r=9)
    rect(x + 10, y + 9, 4, 16, main_c, r=2)
    text(x + 22, y + 22, cn_title, 13.5, INK, weight=800)
    text(x + 22 + tw(cn_title, 13.5) + 10, y + 22, en_tag, 11, txt_c, weight=700, mono=True)
    if subtitle:
        text(x + w - 14, y + 22, subtitle, 11.5, SUB, "end", 500)


# ================================================================== 中栏：数据平面 · DATA PLANE
DP_BG_IDX = len(o)
section_banner(CX, TOP, CW, "数据平面", "DATA PLANE · WORKER PIPELINE",
               "workers 模式下：以下全部阶段在同一个 Worker 线程内串行执行（每线程独立绑核，× N 线程）", "cap")

BX = CX + STRIP + 18                  # 层右侧内容区起点
BW = CW - STRIP - 34                  # 层右侧内容区宽度
STAGE_GAP = 24


def data_layer(y, h, num, title, en, files, key):
    main_c, txt_c, bg_c, bdr_c = PAL[key]
    rect(CX, y, CW, h, SURFACE, stroke=bdr_c, sw=1.4, r=14, shadow=True)
    rect(CX, y, STRIP, h, bg_c, r=14)
    rect(CX + STRIP - 14, y, 14, h, bg_c, r=0)
    line(CX + STRIP, y + 1, CX + STRIP, y + h - 1, bdr_c, 1.2)
    rect(CX, y + 14, 4, h - 28, main_c, r=2)
    step_badge(CX + 16, y + 16, num, key, 30)
    text(CX + 54, y + 36, title, 16, INK, weight=800)
    text(CX + 16, y + 64, en, 10.5, txt_c, weight=800, mono=True)
    for i, fh in enumerate(files):
        text(CX + 16, y + 84 + i * 16, fh, 10.5, MUTED, mono=True)


# ---- L0: 流量接入源 (Traffic Source)
y = TOP + 44
h = 64
rect(CX, y, CW, h, "#F8FAFC", stroke="#CBD5E1", sw=1.2, r=14, shadow=True)
text(CX + 18, y + 27, "外部流量源", 15, INK, weight=800)
text(CX + 18, y + 46, "TRAFFIC INGRESS", 10, PAL["src"][1], weight=700, mono=True)
srcs = [
    ("网卡 NIC · RSS 多队列 / 旁路镜像", "IDS / NSM", "cap"),
    ("内核 Netfilter 队列 / 双网卡 Inline", "IPS 阻断", "ips"),
    ("离线 PCAP 抓包文件回放", "Replay", "src"),
]
sx = BX
w_src = (BW - 28) / 3
for lb, tag, k in srcs:
    rect(sx, y + 12, w_src, 40, SURFACE, stroke="#CBD5E1", sw=1, r=9)
    text(sx + 14, y + 37, lb, 12.5, INK, weight=600)
    tw_tag = tw(tag, 10) + 18
    pill(sx + w_src - tw_tag - 10, y + 21, tag, k, 10, 22, mono=True, filled=True)
    sx += w_src + 14

arrow(CX + CW / 2, y + h + 2, CX + CW / 2, y + h + STAGE_GAP - 2, "cap", 2.4)
text(CX + CW / 2 + 12, y + h + 16, "原始网络帧 (Raw Frame)", 11, PAL["cap"][1], weight=600)

# ---- L1: 包采集层 (Receive / Capture)
y += h + STAGE_GAP
h = 134
L1_Y = y
data_layer(y, h, "01", "包采集层", "PACKET CAPTURE", ["source-*.c", "tmqh-packetpool.c"], "cap")
text(BX, y + 26, "成对 TmModule 协作：Receive* 从网卡环形缓冲区（如 AF_PACKET mmap）取帧，封装进本线程预分配的 Packet 结构向下游传递", 12.5, SUB)
cap_mods = ["AF_PACKET (TPACKET_V3)", "AF_XDP", "DPDK", "Netmap", "PF_RING", "libpcap", "pcap-file", "NFQ", "IPFW", "WinDivert", "ERF/DAG"]
pills_flow(BX, y + 40, cap_mods, "cap", gap=6, size=10.5, h=23, max_x=BX + BW, highlight_first=True)

half_w = (BW - 14) / 2
for idx, (fn, desc) in enumerate([
    ("TmThreadsSlotPktAcqLoop()", "tm-threads.c · 采集主循环，驱动槽位链"),
    ("PacketPoolGetPacket()", "线程私有包池预分配，热路径零 malloc"),
]):
    bx_i = BX + idx * (half_w + 14)
    rect(bx_i, y + 88, half_w, 34, PAL["cap"][2], stroke=PAL["cap"][3], sw=1.2, r=8)
    text(bx_i + 12, y + 110, fn, 11.5, PAL["cap"][1], weight=700, mono=True)
    text(bx_i + half_w - 12, y + 110, desc, 11, SUB, "end")

arrow(CX + CW / 2, y + h + 2, CX + CW / 2, y + h + STAGE_GAP - 2, "dec", 2.4)
text(CX + CW / 2 + 12, y + h + 16, "Packet *p（仅传递指针，零内存拷贝）", 11, PAL["dec"][1], weight=600, mono=True)

# ---- L2: 解码与分片重组 (Decode & Defrag)
y += h + STAGE_GAP
h = 122
L2_Y = y
data_layer(y, h, "02", "解码与分片重组", "DECODE & DEFRAG", ["decode-*.c", "defrag*.c", "flow-hash.c"], "dec")

steps = ["Ethernet", "VLAN / QinQ", "IPv4 / IPv6", "TCP / UDP / ICMP / SCTP", "FlowSetupPacket()"]
dx = BX
for i, st in enumerate(steps):
    w_p = pill(dx, y + 14, st, "dec", 11.5, 26, mono=True, filled=(i == 0))
    dx += w_p
    if i < len(steps) - 1:
        arrow(dx + 3, y + 27, dx + 19, y + 27, "dec", 1.8)
        dx += 23
text(dx + 10, y + 32, "逐层剥头校验、记录指针偏移、计算五元组哈希", 12, SUB, weight=500)

# 下排左：隧道解封装回灌；下排右：IP 分片重组
tun_w = BW - 336 - 14
rect(BX, y + 54, tun_w, 54, PAL["dec"][2], stroke=PAL["dec"][3], sw=1.2, r=9)
text(BX + 12, y + 75, "隧道解封装回灌", 12, INK, weight=700)
pills_flow(BX + 108, y + 59, ["GRE", "VXLAN", "Geneve", "MPLS", "Teredo", "IP-in-IP"], "dec", gap=5, size=10, h=21)
text(BX + 12, y + 98, "剥离外层隧道头后生成伪包 (Tunnel Pseudo Packet)，递归调 Decode 剥内层协议", 11, SUB)

def_x = BX + tun_w + 14
rect(def_x, y + 54, 336, 54, PAL["dec"][2], stroke=PAL["dec"][3], sw=1.2, r=9)
text(def_x + 12, y + 75, "Defrag() · IP 分片重组引擎", 12, PAL["dec"][1], weight=700, mono=True)
text(def_x + 12, y + 98, "按分片池缓存 IPv4/IPv6 分片，收齐后拼成完整包再往下送", 11, SUB)

arrow(CX + CW / 2, y + h + 2, CX + CW / 2, y + h + STAGE_GAP - 2, "flow", 2.4)
text(CX + CW / 2 + 12, y + h + 16, "协议头就绪的 Packet *p", 11, PAL["flow"][1], weight=600, mono=True)

# ---- L3: FlowWorker 核心引擎 (5 个子工位)
y += h + STAGE_GAP
h = 366
FW_Y, FW_H = y, h
rect(CX, y, CW, h, SURFACE, stroke=PAL["flow"][3], sw=1.5, r=14, shadow=True)
rect(CX, y, CW, 44, PAL["flow"][2], r=14)
rect(CX, y + 30, CW, 14, PAL["flow"][2], r=0)
line(CX, y + 44, CX + CW, y + 44, PAL["flow"][3], 1.2)
step_badge(CX + 16, y + 7, "03", "flow", 30)
text(CX + 54, y + 28, "FlowWorker 核心流水线", 16, INK, weight=800)
text(CX + 236, y + 28, "flow-worker.c · FlowWorker()", 11.5, PAL["flow"][1], weight=700, mono=True)
text(CX + CW - 16, y + 28, "引擎心脏：单包在同一个 Worker 线程内依次穿过以下 5 个子阶段", 12, SUB, "end", 500)

# FlowWorker 内部预留 y + 44 .. y + 102 为双轨跨平面走廊
BUS_Y1 = y + 60   # 上轨：左栏规则 de_ctx 注入 -> 3.4 Detect
BUS_Y2 = y + 84   # 下轨：右栏共享状态 <-> 3.1 Flow & 3.4 Detect

subs = [
    ("Flow", "流表追踪", "flow", "FlowHandlePacket()", "flow.c · flow-hash.c", [
        "按五元组哈希查全局流表",
        "命中则绑定，未命中则新建 Flow",
        "哈希桶细粒度锁 (FlowBucket)",
        "维护连接方向、超时策略与统计",
    ]),
    ("Stream", "TCP 流重组", "stream", "StreamTcp()", "stream-tcp*.c", [
        "跟踪 TCP 三次握手/挥手/RST 状态",
        "处理乱序、重传、gap 与重叠绕过",
        "按序号拼成连续字节流 StreamSlice",
        "攒够数据后回调上层应用解析器",
    ]),
    ("AppLayer", "应用层解析", "app", "AppLayerHandleTCPData()", "app-layer*.c · rust/htp/ · rust/src/", [
        "协议识别：端口映射 + 内容 Probing",
        "调度协议解析器 (如 Rust libhtp)",
        "将字节流还原为结构化事务 (Tx)",
        "解析出 URI / Host / 证书 / 文件流",
    ]),
    ("Detect", "规则检测引擎", "det", "Detect()", "detect*.c", [
        "按协议/端口/方向匹配规则组 SGH",
        "MPM 多模式匹配一次性预筛候选规则",
        "逐条执行 SigMatch 完整条件验证",
        "命中告警写入 p->alerts 队列",
    ]),
    ("Output", "日志与事件输出", "out", "OutputLoggerLog()", "output*.c", [
        "按序调用 Packet / Tx / File Logger",
        "将告警与事务元数据格式化为 JSON",
        "在当前 Worker 线程内同步组装事件",
        "写入输出缓冲或外部流式通道",
    ]),
]

n_sub = len(subs)
sub_gap = 20
FX = CX + 18
FWD = CW - 36
sub_w = (FWD - (n_sub - 1) * sub_gap) / n_sub
sy = y + 102
sh = 216
sub_centers = []

for i, (name, cn, k, fn, files, pts) in enumerate(subs):
    sx = FX + i * (sub_w + sub_gap)
    sub_centers.append(sx + sub_w / 2)
    main_c, txt_c, bg_c, bdr_c = PAL[k]
    rect(sx, sy, sub_w, sh, SURFACE, stroke=bdr_c, sw=1.4, r=12, shadow=True)
    rect(sx, sy, sub_w, 46, bg_c, r=12)
    rect(sx, sy + 34, sub_w, 12, bg_c, r=0)
    line(sx, sy + 46, sx + sub_w, sy + 46, bdr_c, 1)
    text(sx + 12, sy + 19, f"3.{i + 1}", 10.5, txt_c, weight=800, mono=True)
    text(sx + 12, sy + 38, name, 15, INK, weight=800)
    text(sx + sub_w - 12, sy + 38, cn, 12, txt_c, "end", 700)
    text(sx + 12, sy + 66, fn, 11, txt_c, weight=700, mono=True)
    file_size = 9.5 if len(files) > 26 else 10
    text(sx + 12, sy + 83, files, file_size, MUTED, mono=True)
    line(sx + 12, sy + 94, sx + sub_w - 12, sy + 94, LINE, 1)
    for j, pt in enumerate(pts):
        py_pt = sy + 114 + j * 24
        o.append(f'<circle cx="{sx + 16:.1f}" cy="{py_pt - 4:.1f}" r="2.8" fill="{main_c}"/>')
        text(sx + 25, py_pt, pt, 11.2, SUB)
    if i < n_sub - 1:
        arrow(sx + sub_w + 2, sy + sh / 2, sx + sub_w + sub_gap - 2, sy + sh / 2, k, 2.2)

# FlowWorker 底部：UDP 旁路虚线 + 检测说明
uy = sy + sh + 24
ux1, ux2 = sub_centers[0], sub_centers[2]
path_arrow(f"M {ux1:.1f} {sy + sh:.1f} L {ux1:.1f} {uy:.1f} L {ux2:.1f} {uy:.1f} L {ux2:.1f} {sy + sh + 2:.1f}",
           "app", 1.8, "5,4")
udp_lbl = "UDP 无连接旁路：跳过 TCP 重组，直达 AppLayerHandleUdp()"
udp_w = tw(udp_lbl, 10.5) + 24
rect((ux1 + ux2) / 2 - udp_w / 2, uy - 12, udp_w, 22, PAL["app"][2], stroke=PAL["app"][3], sw=1, r=11)
text((ux1 + ux2) / 2, uy + 3, udp_lbl, 10.5, PAL["app"][1], "middle", 700)

note_x = sub_centers[3] - sub_w / 2
rect(note_x, uy - 12, sub_w * 2 + sub_gap, 22, "#F8FAFC", stroke="#E2E8F0", sw=1, r=11)
text(note_x + (sub_w * 2 + sub_gap) / 2, uy + 3,
     "注：每个包均进 Detect()；HTTP/DNS 等事务型日志在 Tx 完成时由 Output 写出", 10.5, SUB, "middle", 500)

arrow(CX + CW / 2, y + h + 2, CX + CW / 2, y + h + STAGE_GAP - 2, "ips", 2.4)
text(CX + CW / 2 + 12, y + h + 16, "完成检测与日志记录的 Packet *p", 11, PAL["ips"][1], weight=600, mono=True)

# ---- L4: 裁决、输出落地与包池归还 (Verdict, Egress & Recycle)
y += h + STAGE_GAP
h = 148
L4_Y = y
data_layer(y, h, "04", "裁决与出口", "VERDICT & EGRESS", ["respond-reject.c", "output-json*.c", "tmqh-packetpool.c"], "ips")

w3 = (BW - 28) / 3
# 4A: IPS 内联裁决
b4a = BX
rect(b4a, y + 14, w3, h - 28, PAL["ips"][2], stroke=PAL["ips"][3], sw=1.2, r=10)
text(b4a + 14, y + 36, "IPS 内联裁决 (Inline Verdict)", 13, INK, weight=800)
text(b4a + 14, y + 56, "命中 drop/reject → PacketDrop() 标记阻断", 11.2, SUB)
pills_flow(b4a + 14, y + 68, ["NFQ Verdict", "AF_PACKET Copy", "Reject RST/ICMP"], "ips", gap=5, size=10, h=22, max_x=b4a + w3 - 10)

# 4B: EVE JSON 统一事件落地
b4b = BX + w3 + 14
rect(b4b, y + 14, w3, h - 28, PAL["out"][2], stroke=PAL["out"][3], sw=1.2, r=10)
text(b4b + 14, y + 36, "NSM / IDS 事件落地 (EVE JSON)", 13, INK, weight=800)
text(b4b + 14, y + 56, "统一输出 alert · http · dns · tls · flow · files", 11.2, SUB)
pills_flow(b4b + 14, y + 68, ["eve.json", "fast.log", "pcap-log", "Redis / Syslog"], "out", gap=5, size=10, h=22, max_x=b4b + w3 - 10)

# 4C: 资源释放与包池闭环
b4c = BX + (w3 + 14) * 2
rect(b4c, y + 14, w3, h - 28, PAL["cap"][2], stroke=PAL["cap"][3], sw=1.2, r=10)
text(b4c + 14, y + 36, "零拷贝帧释放与包池归还", 13, INK, weight=800)
text(b4c + 14, y + 56, "流水线末端由 TmqhOutputPacketpool() 统一收尾", 10.8, SUB)
rect(b4c + 14, y + 72, w3 - 28, 46, SURFACE, stroke=PAL["cap"][3], sw=1, r=8)
text(b4c + 24, y + 92, "TmqhOutputPacketpool()", 11.5, PAL["cap"][1], weight=700, mono=True)
text(b4c + 24, y + 110, "回调 p->ReleasePacket(p) 归还网卡帧槽位，并回收 Packet 入池", 9.6, SUB)

DP_BOTTOM = y + h
# 插入数据平面外框背景
rect(CX - 10, TOP - 8, CW + 20, DP_BOTTOM - TOP + 18, "#F8FAFC", stroke="#CBD5E1", sw=1.2, r=18, dash="6,4")
o.insert(DP_BG_IDX, o.pop())


# ================================================================== 左栏：控制平面 · CONTROL PLANE
def side_panel(x, y, w, h, title, en, key):
    main_c, txt_c, bg_c, bdr_c = PAL[key]
    rect(x, y, w, h, SURFACE, stroke=bdr_c, sw=1.4, r=14, shadow=True)
    rect(x, y, w, 42, bg_c, r=14)
    rect(x, y + 28, w, 14, bg_c, r=0)
    line(x, y + 42, x + w, y + 42, bdr_c, 1)
    text(x + 16, y + 27, title, 15, INK, weight=800)
    text(x + w - 16, y + 27, en, 10.5, txt_c, "end", 700, True)


section_banner(LX, TOP, LW, "控制平面", "CONTROL PLANE", "", "ctl")

# C1: 启动与生命周期编排
py = TOP + 44
c1_h = 338
side_panel(LX, py, LW, c1_h, "启动与生命周期编排", "main.c · suricata.c", "ctl")
boot_steps = [
    ("SuricataPreInit()", "初始化全局上下文，注册全量 RunModes"),
    ("SCParseCommandLine()", "解析 CLI 参数至全局单例 SCInstance"),
    ("SCLoadYamlConfig()", "读取 suricata.yaml 构建 SCConfNode 树"),
    ("SuricataInit()", "注册模块、降权、加载规则、派生线程(暂停态)"),
    ("SuricataPostInit()", "屏障等待全线程 Init 完成，清除暂停统一放行"),
    ("SuricataMainLoop()", "主线程退居值守：响应信号、热重载与关停"),
]
for i, (fn, d) in enumerate(boot_steps):
    by = py + 56 + i * 46
    o.append(f'<circle cx="{LX + 26}" cy="{by + 9}" r="9.5" fill="{PAL["ctl"][2]}" stroke="{PAL["ctl"][0]}" stroke-width="1.5"/>')
    text(LX + 26, by + 13, str(i + 1), 10.5, PAL["ctl"][1], "middle", 800, True)
    if i < len(boot_steps) - 1:
        line(LX + 26, by + 19, LX + 26, by + 45, PAL["ctl"][3], 1.6)
    text(LX + 44, by + 12, fn, 12, PAL["ctl"][1], weight=700, mono=True)
    text(LX + 44, by + 30, d, 11.2, SUB)

# C2: 规则编译与热更新
py += c1_h + 18
RUL_Y = py
c2_h = 294
side_panel(LX, py, LW, c2_h, "规则编译与热更新", "detect-engine*.c", "det")
rl_steps = [
    ("*.rules 规则库文件", "管理员配置的威胁检测规则文本"),
    ("SigLoadSignatures()", "词法/语法解析为 Signature 与 SigMatch 链"),
    ("SigGroupBuild()", "按协议/端口/方向构建规则组 SGH + 编译 MPM"),
    ("DetectEngineCtx (de_ctx)", "只读共享上下文，所有 Worker 无锁并发读取"),
]
for i, (fn, d) in enumerate(rl_steps):
    by = py + 54 + i * 52
    is_last = (i == len(rl_steps) - 1)
    rect(LX + 16, by, LW - 32, 42, PAL["det"][3] if is_last else PAL["det"][2],
         stroke=PAL["det"][0] if is_last else PAL["det"][3], sw=1.4 if is_last else 1, r=8)
    text(LX + 28, by + 18, fn, 11.5, PAL["det"][1], weight=700, mono=True)
    text(LX + 28, by + 34, d, 10.8, SUB)
    if not is_last:
        arrow(LX + LW - 38, by + 42, LX + LW - 38, by + 51, "det", 1.5)
text(LX + 16, py + 276, "DetectEngineReload()：新建 de_ctx 后逐线程切换", 10.8, MUTED, weight=500)

# C3: 运维控制通道
py += c2_h + 18
c3_h = DP_BOTTOM - py
side_panel(LX, py, LW, c3_h, "运维控制与信号通道", "unix-manager.c", "ctl")
text(LX + 16, py + 64, "suricatasc ⇄ Unix Domain Socket", 12.5, INK, weight=700, mono=True)
pills_flow(LX + 16, py + 76, ["reload-rules", "iface-stat", "dump-counters", "pcap-file", "memcap-show", "ruleset-stats"],
           "ctl", gap=6, size=10.5, h=23, max_x=LX + LW - 14)
rect(LX + 16, py + 142, LW - 32, c3_h - 156, "#F8FAFC", stroke="#E2E8F0", sw=1, r=8)
text(LX + 26, py + 164, "系统信号热控制：", 11.5, INK, weight=700)
text(LX + 26, py + 184, "• SIGUSR2 → 触发 DetectEngineReload() 热更新规则", 11, SUB)
text(LX + 26, py + 202, "• SIGHUP  → 触发 OutputNotifyFileRotation() 轮转日志", 11, SUB)
text(LX + 26, py + 220, "• SIGTERM / SIGINT → 标记 SURICATA_STOP 优雅停机", 11, SUB)


# ================================================================== 右栏：后台管理与共享状态
section_banner(RX, TOP, RW, "管理与状态", "MANAGEMENT & SHARED STATE", "", "mgmt")

# R1: 后台管理线程
py = TOP + 44
r1_h = 338
side_panel(RX, py, RW, r1_h, "后台管理线程", "TMM_* 非包处理线程", "mgmt")
mg_threads = [
    ("FlowManager", "周期扫描流表哈希桶，超时 Flow 移出并送回收队列"),
    ("FlowRecycler", "消费回收队列，输出 flow 结束日志并归还内存池"),
    ("BypassedFlowManager", "维护 eBPF / XDP / 网卡硬件卸载的 Bypass 流"),
    ("StatsLogger", "周期汇总各线程本地计数器，写出 stats 事件"),
    ("DetectLoader", "多线程并发解析与编译大规模规则集"),
    ("UnixManager", "监听 Unix Socket，异步执行 suricatasc 运维命令"),
]
for i, (t, d) in enumerate(mg_threads):
    by = py + 54 + i * 45
    rect(RX + 16, by, RW - 32, 38, PAL["mgmt"][2], stroke=PAL["mgmt"][3], sw=1, r=8)
    text(RX + 26, by + 16, t, 11.5, PAL["mgmt"][1], weight=700, mono=True)
    text(RX + 26, by + 32, d, 10.5, SUB)

# R2: 跨线程共享状态 (与中间 FlowWorker 水平对齐)
py += r1_h + 18
SH_Y = py
r2_h = 294
side_panel(RX, py, RW, r2_h, "跨线程共享状态", "GLOBAL SHARED STATE", "flow")
shared_items = [
    ("Flow 全局哈希表", "flow-hash.c", "按哈希桶细粒度加锁，Worker 查改、FlowManager 淘汰"),
    ("DetectEngineCtx", "detect-engine.c", "只读规则组 SGH 与 MPM 自动机，热更新逐线程切换"),
    ("Host / IPPair 表", "host.c · ippair.c", "主机与 IP 对级跨流状态：xbits、阈值限速、IP 信誉"),
    ("Datasets 动态集合", "datasets.c", "供规则实时匹配或动态写入的大规模 IOC 哈希表"),
]
for i, (t, f_, d) in enumerate(shared_items):
    by = py + 54 + i * 56
    rect(RX + 16, by, RW - 32, 46, PAL["flow"][2], stroke=PAL["flow"][3], sw=1.2, r=8)
    text(RX + 26, by + 18, t, 12, INK, weight=700)
    text(RX + RW - 26, by + 18, f_, 10, PAL["flow"][1], "end", 600, mono=True)
    text(RX + 26, by + 36, d, 10.5, SUB)

# R1 -> R2 垂直维护箭头 (管理线程巡检共享状态)
arrow(RX + RW / 2, TOP + 44 + r1_h + 2, RX + RW / 2, SH_Y - 2, "mgmt", 2.0, "3,3")

# R3: 运行模式与线程拓扑
py += r2_h + 18
r3_h = DP_BOTTOM - py
side_panel(RX, py, RW, r3_h, "运行模式与线程拓扑", "runmode-*.c", "cap")
runmodes = [
    ("workers", "生产推荐：单线程跑完整条流水线", "[Receive → Decode → FlowWorker → Verdict] × N", True),
    ("autofp", "采集与检测分离，按流哈希入队分发", "[Receive → Decode] ⇒ 队列 ⇒ [FlowWorker] × N", False),
    ("single", "单 Worker 线程，用于调试与离线分析", "[Receive → Decode → FlowWorker → Verdict] × 1", False),
]
for i, (m_name, desc, topo, hi) in enumerate(runmodes):
    by = py + 54 + i * 62
    rect(RX + 16, by, RW - 32, 54, PAL["cap"][2] if hi else "#F8FAFC",
         stroke=PAL["cap"][3] if hi else "#E2E8F0", sw=1.2 if hi else 1, r=8)
    w_m = pill(RX + 22, by + 7, m_name, "cap", 10.5, 21, mono=True, filled=hi)
    text(RX + 22 + w_m + 7, by + 21, desc, 10.5, INK if hi else SUB, weight=600 if hi else 400)
    text(RX + 22, by + 43, topo, 9.6, PAL["cap"][1] if hi else MUTED, weight=600, mono=True)


# ================================================================== 跨栏交互连线（双轨走廊 + 白桥避让）
# 1. 左栏 C1 (SuricataInit/PostInit) -> 数据平面 L1 (派生 Worker 线程并同步放行)
c1_out_y = TOP + 44 + 215
path_arrow(f"M {LX + LW:.1f} {c1_out_y:.1f} L {CX - 2:.1f} {c1_out_y:.1f}", "ctl", 2.0, "6,4")

# 2. 右栏 R2 (跨线程共享状态) <-> 下轨 BUS_Y2 -> 3.1 Flow 主入口 & 3.4 Detect 分支（先画下轨，方便上轨白桥避让）
sh_flow_y = SH_Y + 54 + 23
flow_cx = sub_centers[0]
det_in_right = sub_centers[3] + 34
path_arrow(f"M {RX:.1f} {sh_flow_y:.1f} L {CX + CW + 14:.1f} {sh_flow_y:.1f} "
           f"L {CX + CW + 14:.1f} {BUS_Y2:.1f} L {flow_cx:.1f} {BUS_Y2:.1f} L {flow_cx:.1f} {sy - 2:.1f}",
           "mgmt", 2.0, "3,3", start_marker=True)
# 在 det_in_right 处引出分支箭头接入 3.4 Detect（Host/IPPair/Datasets 访问）
o.append(f'<circle cx="{det_in_right:.1f}" cy="{BUS_Y2:.1f}" r="3.4" fill="{PAL["mgmt"][0]}"/>')
path_arrow(f"M {det_in_right:.1f} {BUS_Y2:.1f} L {det_in_right:.1f} {sy - 2:.1f}", "mgmt", 2.0, "3,3")
lbl_sh = "读写 Flow 哈希表 / Host / Datasets"
w_lsh = tw(lbl_sh, 10.2) + 20
sh_lbl_cx = sub_centers[4] - 28
rect(sh_lbl_cx - w_lsh / 2, BUS_Y2 - 11, w_lsh, 21, SURFACE, stroke=PAL["mgmt"][3], sw=1.2, r=10.5)
text(sh_lbl_cx, BUS_Y2 + 3.5, lbl_sh, 10.2, PAL["mgmt"][1], "middle", 700)

# 3. 左栏 C2 (DetectEngineCtx) -> 上轨 BUS_Y1 -> 3.4 Detect 左侧接入点（竖线段跨 BUS_Y2 加白桥避免粘连）
c2_ctx_y = RUL_Y + 54 + 3 * 52 + 21
det_in_left = sub_centers[3] - 28
# 白桥避让段
line(det_in_left, BUS_Y2 - 7, det_in_left, BUS_Y2 + 7, SURFACE, 6.0)
path_arrow(f"M {LX + LW:.1f} {c2_ctx_y:.1f} L {CX - 18:.1f} {c2_ctx_y:.1f} "
           f"L {CX - 18:.1f} {BUS_Y1:.1f} L {det_in_left:.1f} {BUS_Y1:.1f} L {det_in_left:.1f} {sy - 2:.1f}",
           "ctl", 2.0, "6,4")
lbl_ctl = "注入只读 DetectEngineCtx（热更新逐线程切换）"
w_lctl = tw(lbl_ctl, 10.2) + 22
rect(sub_centers[1] - w_lctl / 2, BUS_Y1 - 11, w_lctl, 21, SURFACE, stroke=PAL["ctl"][3], sw=1.2, r=10.5)
text(sub_centers[1], BUS_Y1 + 3.5, lbl_ctl, 10.2, PAL["ctl"][1], "middle", 700)


# ================================================================== 底栏：基础设施层 · FOUNDATION LAYER
by = DP_BOTTOM + 28
bh = 104
rect(M, by, W - 2 * M, bh, PAL["base"][0], r=16, shadow=True)
text(M + 24, by + 38, "基础设施层", 17, "#FFFFFF", weight=800)
text(M + 24, by + 58, "FOUNDATION", 11, "#38BDF8", weight=800, mono=True)
text(M + 24, by + 78, "支撑全引擎的高性能底座", 11, "#94A3B8")

base_cards = [
    ("线程与槽位框架", "tm-threads.c · tm-modules.c", "ThreadVars + TmSlot 串联流水线工位"),
    ("预分配内存池与 Memcap", "util-pool*.c · util-mem.c", "Packet/Flow 预分配池，严控内存上限"),
    ("多模式匹配引擎 (MPM)", "util-mpm-hs.c · util-mpm-ac*.c", "Hyperscan / Aho-Corasick 硬件加速预筛"),
    ("Rust 安全协议解析库", "rust/htp/ · rust/src/", "libhtp(HTTP/1) 及 HTTP/2、DNS、QUIC、SMB"),
    ("配置树与规则解析基础设施", "conf.c · conf-yaml-loader.c", "YAML 解析为 SCConfNode 树供全模块查询"),
    ("可编程扩展与内核卸载", "util-ebpf.c · util-lua*.c", "eBPF/XDP 流量旁路卸载 + Lua 5.4 脚本扩展"),
]
bx_base = M + 206
bw_base = (W - 2 * M - 206 - 20 - 5 * 12) / 6
for title_b, files_b, desc_b in base_cards:
    rect(bx_base, by + 13, bw_base, bh - 26, PAL["base"][2], stroke=PAL["base"][3], sw=1, r=10)
    text(bx_base + 14, by + 36, title_b, 13, "#FFFFFF", weight=700)
    text(bx_base + 14, by + 55, files_b, 10, "#38BDF8", weight=600, mono=True)
    text(bx_base + 14, by + 75, desc_b, 10.6, "#CBD5E1")
    bx_base += bw_base + 12

H = by + bh + 36
text(M, by + bh + 22, "Suricata 源码阅读系列 · 架构全景图 v2（函数入口、文件名与线程模型均对照 Suricata v8.0.7 源码核实）", 11.5, MUTED, weight=500)
text(W - M, by + bh + 22, "Data Plane (Workers Mode) · Control Plane · Management Plane · Foundation", 11, MUTED, "end", 600, mono=True)


# ================================================================== 组装 SVG 输出
def marker_def(mid, col):
    return (f'<marker id="{mid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" '
            f'orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="{col}"/></marker>')


defs = (
    '<defs>'
    '<filter id="sh" x="-8%" y="-8%" width="116%" height="124%">'
    '<feDropShadow dx="0" dy="2" stdDeviation="3.5" flood-color="#0F172A" flood-opacity="0.06"/>'
    '</filter>'
    + "".join(marker_def(f"ah_{k}", v[0]) for k, v in PAL.items())
    + '</defs>'
)

svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
    f'style="background:{PAGE_BG}" font-family="{FONT_SANS}">'
    + defs
    + f'<rect width="{W}" height="{H}" fill="{PAGE_BG}"/>'
    + "".join(o)
    + '</svg>'
)

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(svg)
print(f"wrote {OUT} ({W}x{H})")
