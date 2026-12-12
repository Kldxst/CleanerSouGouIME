#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Long-form CleanerSouGouIME poster: more detail, no filler."""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import make_poster as p  # reuse palette/font/rounded-card helpers
from PIL import Image, ImageDraw

W, H = 1400, 7600
p.W, p.H = W, H
M = 72
OUT = HERE.parent / "docs" / "promo-long.png"


def f(size: int, bold: bool = False):
    return p.font(p.FONT_CN_BOLD if bold else p.FONT_CN, size)


def fl(size: int):
    return p.font(p.FONT_LATIN, size)


def draw_wrapped(d, x, y, text, font, fill, width, line_h=None, max_lines=None):
    lines = p.wrap(d, text, font, width)
    if max_lines:
        lines = lines[:max_lines]
    lh = line_h or int(font.size * 1.55)
    for line in lines:
        d.text((x, y), line, font=font, fill=fill)
        y += lh
    return y


def section(img, y, label, title, sub=None):
    p.section_label(img, y, label)
    d = ImageDraw.Draw(img)
    d.text((M, y + 48), title, font=f(48, True), fill=p.WHITE)
    if sub:
        draw_wrapped(d, M, y + 112, sub, f(23), p.MUTED, W - M * 2, 34)
    return y + (196 if sub else 130)


def bullet_card(img, box, heading, rows, accent, title_fill=None):
    p.shadow_card(img, box, radius=24, fill=(15, 28, 43), outline=(32, 52, 74))
    d = ImageDraw.Draw(img)
    x1, y1, x2, y2 = box
    d.rounded_rectangle([x1, y1, x1 + 7, y2], radius=4, fill=accent)
    d.text((x1 + 28, y1 + 22), heading, font=f(27, True), fill=title_fill or p.WHITE)
    yy = y1 + 72
    for mark, text in rows:
        d.text((x1 + 28, yy + 1), mark, font=f(22, True), fill=accent)
        yy = draw_wrapped(d, x1 + 56, yy, text, f(19), (195, 211, 228), x2 - x1 - 86, 29, 3) + 8
    return yy


def feature_card_detail(img, box, num, title, desc, accent):
    p.shadow_card(img, box, radius=22, fill=(15, 28, 43), outline=(32, 52, 74))
    d = ImageDraw.Draw(img)
    x1, y1, x2, y2 = box
    d.rounded_rectangle([x1, y1, x1 + 6, y2], radius=4, fill=accent)
    d.rounded_rectangle([x1 + 28, y1 + 26, x1 + 84, y1 + 82], radius=16, fill=(20, 42, 48), outline=(35, 82, 74), width=1)
    d.text((x1 + 56, y1 + 54), num, font=fl(24), fill=accent, anchor="mm")
    d.text((x1 + 104, y1 + 26), title, font=f(27, True), fill=p.WHITE)
    draw_wrapped(d, x1 + 104, y1 + 70, desc, f(18), p.MUTED, x2 - x1 - 134, 27, 5)


def main():
    img = p.gradient_bg().convert("RGBA")
    p.add_grid(img)
    p.add_glow(img, (120, 180), 360, p.GREEN, 58)
    p.add_glow(img, (1300, 600), 440, p.CYAN, 48)
    p.add_glow(img, (700, 3900), 560, (40, 90, 140), 34)
    p.add_noise(img)
    d = ImageDraw.Draw(img)

    # header
    icon = Image.open(p.ASSETS / "app.png").convert("RGBA").resize((112, 112), Image.Resampling.LANCZOS)
    img.alpha_composite(icon, (M, 64))
    p.pill(img, (M + 136, 66), "OPEN SOURCE  ·  AGPL-3.0", fl(18), fg=p.GREEN, bg=(16, 39, 34), outline=(30, 92, 72), pad_x=16, pad_y=8)
    d = ImageDraw.Draw(img)
    d.text((M + 136, 112), "全网最强搜狗输入法", font=f(24, True), fill=(200, 255, 228))
    d.text((M, 196), "CleanerSouGouIME", font=fl(96), fill=p.WHITE)
    d.text((M, 300), "搜狗输入法 · 纯净安装器", font=f(42, True), fill=(196, 214, 232))
    p.gradient_text(img, (M, 374), "全网最强搜狗输入法", f(90, True), p.GREEN, p.CYAN)
    d = ImageDraw.Draw(img)
    d.text((M, 490), "可选组件 · 默认纯净 · 保留词库与原生设置 · 阻止扩展自动下载", font=f(26), fill=p.MUTED)

    stats = [
        ("9", "个 .scpf 组件包", "全部可选，默认不安装"),
        ("8", "组功能模块", "手写 / 表情 / PDF / 游戏 / 宠物等"),
        ("1", "个强制卸载器", "IME / TSF / 注册表 / 锁定文件"),
    ]
    sx = M
    for i, (num, label, sub) in enumerate(stats):
        p.shadow_card(img, [sx, 570, sx + 390, 704], radius=22, fill=(15, 29, 44), outline=(30, 54, 76))
        d = ImageDraw.Draw(img)
        d.text((sx + 26, 588), num, font=fl(54), fill=[p.GREEN, p.CYAN, p.ORANGE][i])
        d.text((sx + 104, 596), label, font=f(23, True), fill=p.WHITE)
        d.text((sx + 28, 658), sub, font=f(17), fill=p.MUTED)
        sx += 412

    # overview
    y = 780
    y = section(img, y, "OVERVIEW", "一个可选择的搜狗输入法安装器",
                "CleanerSouGouIME 是官方搜狗输入法安装包的外层安装器：调用官方安装器完成 IME/TSF 注册，再按用户勾选清理可选组件、推广与后台集成。")
    d = ImageDraw.Draw(img)
    body1 = "项目不修改搜狗输入法核心二进制，也不伪造签名。安装器负责选择与清理，官方安装器负责把输入法正确注册到 Windows；两者分开，升级/回退时边界清楚。"
    body2 = "仓库以 AGPL-3.0-or-later 开源。仓库不包含、不分发任何搜狗二进制；full 版本仅在本地把官方安装包作为资源嵌入，lite 版本运行时自动下载或让用户选择本地安装包。"
    yy = y
    yy = draw_wrapped(d, M, yy, body1, f(21), (190, 207, 223), W - M * 2, 33)
    yy = draw_wrapped(d, M, yy + 8, body2, f(21), (190, 207, 223), W - M * 2, 33)

    facts = [
        ("官方安装器", "负责 IME / TSF 注册、写入系统组件与输入法目录"),
        ("外层 wrapper", "负责组件选择、文件清理、注册表默认值、网络策略"),
        ("AGPL-3.0", "脚本、NSIS 代码与文档开源；搜狗文件不在许可范围"),
    ]
    fy = yy + 34
    for i, (t, s) in enumerate(facts):
        x = M + i * 420
        p.shadow_card(img, [x, fy, x + 396, fy + 130], radius=18, fill=(14, 30, 44), outline=(30, 54, 76))
        d = ImageDraw.Draw(img)
        d.text((x + 22, fy + 20), t, font=f(21, True), fill=[p.GREEN, p.CYAN, p.ORANGE][i])
        draw_wrapped(d, x + 22, fy + 56, s, f(17), p.MUTED, 350, 25, 2)

    # problems
    y = fy + 160
    y = section(img, y, "PROBLEM", "官方安装器默认装了什么",
                "官方搜狗输入法 16.11 的安装脚本没有组件选择页；它把所有组件和后台集成一次性落盘。")
    problems = [
        ("01", "9 个 .scpf 组件包全部安装", "安装脚本只有一个 Section，全部交给 SogouComMgr.exe -installdoall 处理。"),
        ("02", "没有组件选择", "手写、图片表情、Flash、智能工具、PDF/商业中心、游戏中心、桌面宠物、系统美化全部落盘。"),
        ("03", "后台集成一并写入", "服务、开机自启、9 条防火墙规则、IE 提升策略、桌面/开始菜单推广快捷方式。"),
        ("04", "默认开启推广与联网", "账号、云输入、搜索候选、广告、新闻、遥测、皮肤盒子入口默认存在。"),
        ("05", "手动删目录会留下故障", "删 SGMyInput 设置打不开；删 Components/SogouComMgr 卸载器失效；SogouComMgr/SGTool 还可能把扩展下回来。"),
    ]
    py = y
    for num, title, desc in problems:
        p.shadow_card(img, [M, py, W - M, py + 78], radius=16, fill=(28, 21, 27), outline=(70, 45, 51))
        d = ImageDraw.Draw(img)
        d.text((M + 24, py + 20), num, font=fl(22), fill=p.RED)
        d.text((M + 74, py + 14), title, font=f(21, True), fill=(240, 219, 222))
        draw_wrapped(d, M + 520, py + 16, desc, f(17), (200, 180, 186), W - M - 560, 24, 2)
        py += 88

    # what it does
    y = py + 50
    y = section(img, y, "WHAT IT DOES", "具体做了什么",
                "安装、保留、清理、阻止回流和卸载分别处理，每一步都由独立逻辑完成。")
    cards = [
        ("01", "调用官方安装器", "静默运行官方安装程序完成 IME/TSF 注册；预写 HKLM\\Software\\SogouInput 安装路径，避免 /D= 在含空格路径下解析失败。", p.GREEN),
        ("02", "识别已有安装", "检查 Resource.dll、SGMyInput.exe、SogouExe.exe；完整安装直接进入精简，不重复下载或覆盖安装。", p.CYAN),
        ("03", "组件按需选择", "8 组 / 9 个 .scpf 包默认全部不装；手写、图片表情、Flash、智能工具、PDF/商业中心、游戏中心、桌面宠物、系统美化可独立勾选。", p.ORANGE),
        ("04", "保留核心体验", "保留输入法核心、TSF、词库、补全、联想、智能人名、SGMyInput 原生设置、SGTool、SGWizard、修复器、默认输入法向导；SogouSvc / SogouImeBroker / ImeGuard 保活项保留。", p.GREEN),
        ("05", "清理推广与后台", "删除账号、广告、推广、皮肤盒子入口、截图/颜文字/智能助手/云/更新/搜索/遥测、非必要后台项、防火墙、IE 策略、ARM 冗余文件。", p.CYAN),
        ("06", "阻止扩展回流", "删除 SogouComMgr、ComponentConfig、SuggList、组件缓存和 %TEMP%\\*.scpf；对 SGTool/SogouExe/SogouComMgr 等加防火墙出站拦截。", p.ORANGE),
    ]
    cw = (W - M * 2 - 28) // 2
    for i, (num, title, desc, accent) in enumerate(cards):
        x = M + (i % 2) * (cw + 28)
        yy = y + (i // 2) * 254
        feature_card_detail(img, [x, yy, x + cw, yy + 230], num, title, desc, accent)

    # components/defaults
    y = y + 3 * 254 + 20
    y = section(img, y, "COMPONENTS", "组件与默认策略",
                "默认预设只保留输入法核心与词库；其他组件全部按需，安装器不替用户做“全装”决定。")
    col_w = (W - M * 2 - 28) // 2
    top = y + 10
    bullet_card(img, [M, top, M + col_w, top + 390], "默认保留", [
        ("√", "输入法核心 / TSF 文本服务"),
        ("√", "SogouSvc / SogouImeBroker / ImeGuard 保活"),
        ("√", "词库、补全、联想、智能人名"),
        ("√", "原生设置 SGMyInput.exe + helper DLL"),
        ("√", "SGTool / SGWizard / 修复器 / Install64"),
        ("√", "默认输入法设置向导"),
        ("√", "开机自启开关（在“纯净设置”中，不在安装器里）"),
    ], p.GREEN)
    bullet_card(img, [M + col_w + 28, top, W - M, top + 390], "默认移除 / 默认不安装", [
        ("×", "账号 / 云输入 / 搜索候选"),
        ("×", "广告 / 新闻 / 推广 / 皮肤盒子入口"),
        ("×", "自动更新 / 遥测 / 崩溃上报"),
        ("×", "非必要的防火墙例外 / IE 提升策略 / ARM 冗余"),
        ("×", "8 组可选组件：手写、表情、Flash、智能工具、PDF/商业中心、游戏中心、桌面宠物、系统美化"),
    ], p.RED)
    # options strip
    oy = top + 410
    p.shadow_card(img, [M, oy, W - M, oy + 92], radius=18, fill=(13, 29, 40), outline=(30, 60, 70))
    d = ImageDraw.Draw(img)
    d.text((M + 24, oy + 18), "安装器选项", font=f(20, True), fill=p.WHITE)
    d.text((M + 180, oy + 18), "阻止扩展自动下载（默认开）  ·  阻止搜狗联网（默认开）  ·  删除原生设置 UI（默认关）", font=f(18), fill=p.MUTED)

    # UI mock
    y = oy + 150
    y = section(img, y, "UI", "组件选择与原生设置",
                "安装时勾选组件；安装后仍可从开始菜单打开原生设置或 CleanerSouGouIME 纯净设置。")
    lx, ly = M, y
    lw, lh = 610, 500
    p.shadow_card(img, [lx, ly, lx + lw, ly + lh], radius=24, fill=(12, 25, 39), outline=(32, 55, 78))
    d = ImageDraw.Draw(img)
    d.text((lx + 26, ly + 22), "可选组件（默认不安装）", font=f(23, True), fill=p.WHITE)
    d.text((lx + 26, ly + 58), "8 组 / 9 个 .scpf 包", font=f(17), fill=p.MUTED)
    rows = [("手写输入", "HandInput"), ("图片表情", "PicFace"), ("Flash 皮肤引擎", "SogouFlash"), ("智能工具 / 汪仔", "IChat"),
            ("PDF / 商业中心", "BizCenter"), ("游戏中心", "GameCenter"), ("桌面宠物", "Pet"), ("系统美化", "Beautify")]
    ry = ly + 96
    for label, tag in rows:
        d.rounded_rectangle([lx + 26, ry, lx + lw - 26, ry + 42], radius=9, fill=(16, 32, 48), outline=(28, 48, 68), width=1)
        d.rounded_rectangle([lx + 40, ry + 12, lx + 58, ry + 30], radius=4, outline=(70, 96, 120), width=2)
        d.text((lx + 72, ry + 8), label, font=f(17), fill=(220, 230, 242))
        d.text((lx + lw - 134, ry + 10), tag, font=fl(14), fill=(92, 118, 142))
        ry += 48

    rx, ry2 = M + 638, ly
    rw, rh = W - M - rx, 500
    p.shadow_card(img, [rx, ry2, rx + rw, ry2 + rh], radius=24, fill=(238, 242, 247), outline=(200, 210, 222))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([rx, ry2, rx + 160, ry2 + rh], radius=24, fill=(230, 235, 243))
    d.text((rx + 20, ry2 + 24), "搜狗输入法", font=f(18, True), fill=(50, 60, 75))
    nav = ["输入", "外观", "快捷键", "跨设备", "专业模式", "推荐管理"]
    ny = ry2 + 76
    for i, n in enumerate(nav):
        if i == 0:
            d.rounded_rectangle([rx + 14, ny - 6, rx + 146, ny + 30], radius=8, fill=(255, 255, 255))
        d.text((rx + 28, ny), n, font=f(17), fill=(90, 100, 115) if i else (40, 50, 65))
        ny += 44
    d.text((rx + 186, ry2 + 26), "默认状态", font=f(17), fill=(130, 140, 155))
    d.rounded_rectangle([rx + 186, ry2 + 62, rx + rw - 20, ry2 + 172], radius=14, fill=(255, 255, 255))
    for i, t in enumerate(["你好", "Hello", "简体", "繁體"]):
        bx = rx + 188 + i * 98
        d.rounded_rectangle([bx, ry2 + 82, bx + 88, ry2 + 138], radius=10, fill=(92, 156, 255))
        d.text((bx + 44, ry2 + 110), t, font=f(18, True), fill=p.WHITE, anchor="mm")
    d.text((rx + 186, ry2 + 196), "拼音设置", font=f(20, True), fill=(55, 65, 80))
    d.text((rx + 186, ry2 + 234), "拼音纠错", font=f(19), fill=(70, 80, 95))
    d.text((rx + 186, ry2 + 264), "拼音输错时自动纠正，如 lign => ling", font=f(14), fill=(140, 150, 165))
    d.text((rx + 186, ry2 + 316), "模糊音设置", font=f(19), fill=(70, 80, 95))
    d.rounded_rectangle([rx + 186, ry2 + 350, rx + rw - 20, ry2 + 378], radius=7, fill=(245, 247, 250), outline=(225, 230, 238))
    d.text((rx + 186, ry2 + 408), "原生设置保留，推广入口另行清理。", font=f(14), fill=(110, 125, 145))

    # install flow
    y = ly + lh + 60
    y = section(img, y, "INSTALL", "安装流程", "lite 与 full 使用同一套安装/精简逻辑，区别只在官方安装包来源。")
    steps = [
        ("01", "准备安装包", "lite：自动下载官方包，或选择本地包并校验；full：内嵌官方包，直接使用。"),
        ("02", "检测与安装", "已安装完整则跳过官方安装；未安装或不完整则调用官方安装器完成注册。"),
        ("03", "选择组件", "在组件页勾选需要的模块；默认预设不装可选组件，保留核心与词库。"),
        ("04", "安装后设置", "重启一次；开始菜单打开“纯净设置”，开关开机自启、搜索、云输入、广告与遥测。"),
    ]
    for i, (num, title, desc) in enumerate(steps):
        x = M + (i % 2) * (cw + 28)
        yy = y + (i // 2) * 174
        p.shadow_card(img, [x, yy, x + cw, yy + 150], radius=18, fill=(15, 29, 44), outline=(30, 54, 76))
        d = ImageDraw.Draw(img)
        d.text((x + 22, yy + 18), num, font=fl(26), fill=p.GREEN)
        d.text((x + 70, yy + 16), title, font=f(21, True), fill=p.WHITE)
        draw_wrapped(d, x + 70, yy + 54, desc, f(17), p.MUTED, cw - 100, 25, 3)

    # technical / limits
    y = y + 2 * 174 + 25
    y = section(img, y, "TECHNICAL", "实现方式与边界", "把能做的和不能做的写清楚，避免安装后才发现预期不一致。")
    tech_rows = [
        ("√", "NSIS 安装器 + PowerShell cleaner；官方安装器负责 IME/TSF 注册。"),
        ("√", "保留 SogouSvc / SogouImeBroker / ImeGuard / SogouPyPreloader 保活链路，服务不删除。"),
        ("√", "不修改 SGMyInput.exe / Resource.dll 内部资源；可选“删除原生 UI”只删整个 SGMyInput，改用自带设置。"),
        ("√", "卸载器：takeown/icacls 接管权限，清理 TSF/IME/键盘布局/注册表，锁定文件写 PendingFileRenameOperations。"),
    ]
    limit_rows = [
        ("!", "主要针对搜狗 16.11.0.6387；其他版本未验证。"),
        ("!", "需要管理员权限；Windows 10/11。"),
        ("!", "部分 64 位 DLL 被注入到其他进程，必须重启删除。"),
        ("!", "full 含官方安装包，仅本地自用；Release 只发 lite。"),
        ("!", "搜狗文件、商标、安装包不在 AGPL 许可范围。"),
    ]
    bullet_card(img, [M, y, M + col_w, y + 360], "实现方式", tech_rows, p.CYAN)
    bullet_card(img, [M + col_w + 28, y, W - M, y + 360], "限制与边界", limit_rows, p.ORANGE)

    # FAQ
    y = y + 410
    y = section(img, y, "FAQ", "常见问题", "安装、设置、扩展、卸载四类问题。")
    faqs = [
        ("会删词库 / 补全吗？", "不会。默认保留词库、补全、联想、智能人名；只删可选组件和推广模块。"),
        ("设置打不开怎么办？", "默认保留 SGMyInput.exe 及 helper DLL；若勾选“删除原生 UI”，开始菜单改用 CleanerSouGouIME 纯净设置。"),
        ("扩展又下回来？", "确认“阻止扩展组件自动下载 / 阻止联网”保持勾选；已删除 SogouComMgr 和缓存后重启。"),
        ("能彻底卸载吗？", "用自带卸载器，清理 TSF/IME/键盘布局/注册表；被占用的文件会在重启时删除。"),
    ]
    for i, (q, a) in enumerate(faqs):
        x = M + (i % 2) * (cw + 28)
        yy = y + (i // 2) * 184
        p.shadow_card(img, [x, yy, x + cw, yy + 158], radius=18, fill=(15, 29, 44), outline=(30, 54, 76))
        d = ImageDraw.Draw(img)
        d.text((x + 22, yy + 18), "Q", font=fl(26), fill=p.CYAN)
        d.text((x + 56, yy + 18), q, font=f(20, True), fill=p.WHITE)
        draw_wrapped(d, x + 56, yy + 56, a, f(17), p.MUTED, cw - 82, 25, 3)

    # contribution / footer
    fy = y + 2 * 184 + 30
    p.shadow_card(img, [M, fy, W - M, fy + 590], radius=28, fill=(10, 25, 35), outline=(30, 80, 66))
    d = ImageDraw.Draw(img)
    d.text((M + 42, fy + 34), "参与贡献", font=f(36, True), fill=p.WHITE)
    d.text((M + 42, fy + 88), "欢迎提交 PR 和问题反馈。", font=f(26, True), fill=p.GREEN)
    body = [
        "Issue 请附：Windows 版本、搜狗版本、安装日志 CleanerSouGouIME.log、卸载日志 %TEMP%\\CleanerSouGouIME-uninstall.log、复现步骤。",
        "PR 请保持改动聚焦：一个 PR 只处理一个问题，说明复现方式与验证结果。",
        "请勿上传搜狗安装包、DLL、皮肤或其他闭源二进制；仓库只接受本项目代码与文档。",
    ]
    yy = fy + 134
    for line in body:
        yy = draw_wrapped(d, M + 42, yy, line, f(17), (175, 195, 212), 820, 25, 2) + 4
    d.text((M + 42, fy + 300), "github.com/Kldxst/CleanerSouGouIME", font=fl(24), fill=p.CYAN)
    d.text((M + 42, fy + 344), "AGPL-3.0-or-later  ·  非官方项目  ·  不包含搜狗安装包", font=f(16), fill=p.MUTED)
    d.text((M + 42, fy + 380), "文档：README.md / docs/DESIGN.md / docs/MODULES.md", font=f(15), fill=(120, 145, 165))

    try:
        import qrcode
        qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=2)
        qr.add_data("https://github.com/Kldxst/CleanerSouGouIME")
        qr.make(fit=True)
        qimg = qr.make_image(fill_color=(7, 15, 24), back_color=(255, 255, 255)).convert("RGB")
        qimg = qimg.resize((250, 250), Image.Resampling.NEAREST)
        img.paste(qimg, (W - M - 290, fy + 34))
        d = ImageDraw.Draw(img)
        d.text((W - M - 290, fy + 294), "扫码进 GitHub", font=f(16), fill=p.MUTED)
    except Exception:
        pass

    d.text((M + 42, fy + 470), "使用前请阅读 README 的版本、兼容性与卸载说明。", font=f(17), fill=(150, 175, 195))
    d.text((M + 42, fy + 510), "License: AGPL-3.0-or-later. Sogou binaries and trademarks belong to their owners.", font=fl(14), fill=(105, 130, 155))

    final_h = fy + 630
    img = img.crop((0, 0, W, final_h)).convert("RGB")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"saved {OUT} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
