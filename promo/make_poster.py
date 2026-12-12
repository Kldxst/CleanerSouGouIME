#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the CleanerSouGouIME promotional long image."""

from __future__ import annotations

import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src" / "assets"
OUT = ROOT / "docs" / "promo-long.png"

W = 1400
H = 4300
M = 72

# Palette
BG_TOP = (7, 15, 24)
BG_BOTTOM = (11, 26, 39)
CARD = (16, 28, 44)
CARD_2 = (19, 34, 52)
BORDER = (35, 54, 78)
WHITE = (244, 248, 252)
MUTED = (158, 174, 196)
GREEN = (66, 230, 149)
CYAN = (66, 196, 255)
ORANGE = (255, 178, 84)
RED = (255, 107, 107)
DARK = (7, 15, 24)

FONT_LATIN = r"C:\Windows\Fonts\bahnschrift.ttf"
FONT_CN_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_CN = r"C:\Windows\Fonts\msyh.ttc"

def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size=size, index=0)

def text_len(draw: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont) -> float:
    return draw.textlength(text, font=f)

def wrap(draw: ImageDraw.ImageDraw, text: str, f: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines: list[str] = []
    for raw in text.split("\n"):
        cur = ""
        for ch in raw:
            if draw.textlength(cur + ch, font=f) <= max_w:
                cur += ch
            else:
                if cur:
                    lines.append(cur)
                cur = ch
        lines.append(cur)
    return lines

def gradient_bg() -> Image.Image:
    img = Image.new("RGB", (W, H), BG_TOP)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        # ease-out blend
        t = 1 - (1 - t) ** 1.7
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        d.line([(0, y), (W, y)], fill=(r, g, b))
    return img

def add_glow(img: Image.Image, center: tuple[int, int], radius: int, color: tuple[int, int, int], alpha: int = 70):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(
        [center[0] - radius, center[1] - radius, center[0] + radius, center[1] + radius],
        fill=(*color, alpha),
    )
    layer = layer.filter(ImageFilter.GaussianBlur(radius // 3))
    img.alpha_composite(layer) if img.mode == "RGBA" else img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))

def add_grid(img: Image.Image):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    step = 46
    for x in range(0, W, step):
        d.line([(x, 0), (x, H)], fill=(120, 170, 210, 8), width=1)
    for y in range(0, H, step):
        d.line([(0, y), (W, y)], fill=(120, 170, 210, 8), width=1)
    img.alpha_composite(layer)

def add_noise(img: Image.Image, alpha: int = 7):
    import random
    random.seed(7)
    noise = Image.new("RGBA", (W // 2, H // 2))
    px = noise.load()
    for y in range(H // 2):
        for x in range(W // 2):
            v = random.randint(0, 255)
            px[x, y] = (v, v, v, alpha)
    noise = noise.resize((W, H), Image.Resampling.BILINEAR)
    img.alpha_composite(noise)

def shadow_card(base: Image.Image, box, radius=28, fill=CARD, outline=BORDER, shadow_alpha=110):
    x1, y1, x2, y2 = box
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([x1 + 10, y1 + 14, x2 + 10, y2 + 14], radius=radius, fill=(0, 0, 0, shadow_alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    base.alpha_composite(sh)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)

def pill(base: Image.Image, xy, text: str, f, fg=GREEN, bg=(18, 40, 38), outline=(28, 92, 70), pad_x=18, pad_y=9):
    d = ImageDraw.Draw(base)
    tw = d.textlength(text, font=f)
    box = [xy[0], xy[1], xy[0] + tw + pad_x * 2, xy[1] + f.size + pad_y * 2]
    d.rounded_rectangle(box, radius=(box[3] - box[1]) // 2, fill=bg, outline=outline, width=1)
    d.text((box[0] + pad_x, box[1] + pad_y - 1), text, font=f, fill=fg)
    return box

def draw_text(draw, xy, text, f, fill=WHITE, anchor="la", spacing=0):
    draw.multiline_text(xy, text, font=f, fill=fill, anchor=anchor, spacing=spacing)

def gradient_text(base: Image.Image, xy, text: str, f, c1=GREEN, c2=CYAN):
    d = ImageDraw.Draw(base)
    bbox = d.textbbox((0, 0), text, font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    mask = Image.new("L", (tw + 8, th + 8), 0)
    md = ImageDraw.Draw(mask)
    md.text((4 - bbox[0], 4 - bbox[1]), text, font=f, fill=255)
    grad = Image.new("RGB", (tw + 8, th + 8))
    gd = ImageDraw.Draw(grad)
    for x in range(tw + 8):
        t = x / max(1, tw + 7)
        col = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
        gd.line([(x, 0), (x, th + 8)], fill=col)
    base.paste(grad, (xy[0] - 4, xy[1] - 4), mask)

def section_label(base, y, text):
    d = ImageDraw.Draw(base)
    pill(base, (M, y), text, font(FONT_LATIN, 18), fg=CYAN, bg=(14, 30, 45), outline=(30, 67, 92), pad_x=14, pad_y=7)

def feature_card(base, box, num, title, desc, accent=GREEN):
    shadow_card(base, box)
    d = ImageDraw.Draw(base)
    x1, y1, x2, y2 = box
    d.rounded_rectangle([x1, y1, x1 + 7, y2], radius=4, fill=accent)
    # number badge
    d.rounded_rectangle([x1 + 32, y1 + 30, x1 + 92, y1 + 90], radius=18, fill=(20, 42, 48), outline=(35, 82, 74), width=1)
    d.text((x1 + 62, y1 + 60), num, font=font(FONT_LATIN, 28), fill=accent, anchor="mm")
    d.text((x1 + 118, y1 + 28), title, font=font(FONT_CN_BOLD, 32), fill=WHITE)
    lines = wrap(d, desc, font(FONT_CN, 22), x2 - x1 - 150)
    yy = y1 + 78
    for line in lines[:4]:
        d.text((x1 + 118, yy), line, font=font(FONT_CN, 22), fill=MUTED)
        yy += 34

def main():
    img = gradient_bg().convert("RGBA")
    add_grid(img)
    add_glow(img, (120, 160), 340, GREEN, 60)
    add_glow(img, (1300, 520), 420, CYAN, 55)
    add_glow(img, (700, 3000), 500, (40, 90, 140), 40)
    add_noise(img)

    d = ImageDraw.Draw(img)

    # ---------------- header ----------------
    icon = Image.open(ASSETS / "app.png").convert("RGBA").resize((112, 112), Image.Resampling.LANCZOS)
    img.alpha_composite(icon, (M, 64))

    pill(img, (M + 136, 66), "OPEN SOURCE  ·  AGPL-3.0", font(FONT_LATIN, 18), fg=GREEN, bg=(16, 39, 34), outline=(30, 92, 72), pad_x=16, pad_y=8)
    d = ImageDraw.Draw(img)
    d.text((M + 136, 112), "全网最强搜狗输入法", font=font(FONT_CN_BOLD, 24), fill=(200, 255, 228))

    d.text((M, 196), "CleanerSouGouIME", font=font(FONT_LATIN, 96), fill=WHITE)
    d.text((M, 300), "搜狗输入法 · 纯净安装器", font=font(FONT_CN_BOLD, 42), fill=(196, 214, 232))

    gradient_text(img, (M, 374), "全网最强搜狗输入法", font(FONT_CN_BOLD, 90), (66, 230, 149), (82, 196, 255))
    d = ImageDraw.Draw(img)
    d.text((M, 490), "可选组件 · 默认纯净 · 保留词库与原生设置 · 阻止扩展自动下载", font=font(FONT_CN, 26), fill=MUTED)

    # stats
    stats = [("9", "个可选组件", "9 个 .scpf 组件按需安装"), ("0", "广告/推广默认", "账号、皮肤盒子、推广入口默认移除"), ("1", "键强制卸载", "残留 IME / TSF / 注册表一并清理")]
    sx = M
    for i, (num, label, sub) in enumerate(stats):
        w = 390
        box = [sx, 570, sx + w, 704]
        shadow_card(img, box, radius=22, fill=(15, 29, 44), outline=(30, 54, 76))
        d = ImageDraw.Draw(img)
        d.text((sx + 28, 588), num, font=font(FONT_LATIN, 54), fill=GREEN if i == 0 else (CYAN if i == 1 else ORANGE))
        d.text((sx + 112, 596), label, font=font(FONT_CN_BOLD, 24), fill=WHITE)
        d.text((sx + 28, 658), sub, font=font(FONT_CN, 18), fill=MUTED)
        sx += w + 22

    # ---------------- features ----------------
    y = 790
    section_label(img, y, "WHY IT WINS")
    d = ImageDraw.Draw(img)
    d.text((M, y + 48), "不是换皮，是把安装权还给你", font=font(FONT_CN_BOLD, 50), fill=WHITE)
    d.text((M, y + 112), "官方安装器没有组件选择；CleanerSouGouIME 让你决定装什么、留什么。", font=font(FONT_CN, 24), fill=MUTED)

    y = 960
    cards = [
        ("01", "组件可选", "9 个 .scpf 组件按需安装，默认全部不装；只保留你真正需要的功能。", GREEN),
        ("02", "核心保留", "词库、补全、联想、智能人名、原生设置、修复器、默认输入法向导。", CYAN),
        ("03", "默认纯净", "账号、广告、推广、皮肤盒子入口、自动更新、搜索候选、遥测默认移除。", ORANGE),
        ("04", "阻止回流", "删除 SogouComMgr / ComponentConfig / 组件缓存，并加防火墙出站拦截。", GREEN),
        ("05", "卸载干净", "takeown/icacls、TSF/IME、键盘布局、注册表、锁定文件重启删除。", CYAN),
        ("06", "智能安装", "已安装直接精简；未安装自动下载官方包；也支持本地选择并校验。", ORANGE),
    ]
    cw = (W - M * 2 - 28) // 2
    ch = 196
    for i, (num, title, desc, accent) in enumerate(cards):
        col = i % 2
        row = i // 2
        x = M + col * (cw + 28)
        yy = y + row * (ch + 24)
        feature_card(img, [x, yy, x + cw, yy + ch], num, title, desc, accent)

    # ---------------- comparison ----------------
    y = 1665
    section_label(img, y, "BEFORE  /  AFTER")
    d = ImageDraw.Draw(img)
    d.text((M, y + 48), "官方安装器 vs CleanerSouGouIME", font=font(FONT_CN_BOLD, 46), fill=WHITE)
    d.text((M, y + 108), "同样的输入法，不同的安装结果。", font=font(FONT_CN, 24), fill=MUTED)

    col_w = (W - M * 2 - 28) // 2
    top = y + 170
    bottom = top + 460
    # official
    shadow_card(img, [M, top, M + col_w, bottom], radius=26, fill=(27, 22, 28), outline=(71, 47, 52))
    # cleaner
    shadow_card(img, [M + col_w + 28, top, W - M, bottom], radius=26, fill=(14, 33, 34), outline=(30, 85, 66))

    d = ImageDraw.Draw(img)
    d.text((M + 32, top + 28), "官方安装器", font=font(FONT_CN_BOLD, 32), fill=(230, 210, 214))
    d.text((M + col_w + 60, top + 28), "CleanerSouGouIME", font=font(FONT_LATIN, 30), fill=WHITE)

    official = [
        "9 个组件全部安装",
        "服务 + 开机自启 + 9 条防火墙",
        "广告 / 推广 / 皮肤盒子 / 应用盒子",
        "自动更新 / 扩展自动下载",
        "账号 / 云输入 / 搜索候选 / 遥测",
    ]
    cleaner = [
        "9 个组件按需选择",
        "默认移除服务 / 防火墙 / 推广",
        "保留词库 / 补全 / 原生设置",
        "阻止扩展自动下载 + 联网拦截",
        "一键强制卸载 / AGPL 开源",
    ]
    yy = top + 92
    for line in official:
        d.text((M + 32, yy), "×", font=font(FONT_LATIN, 28), fill=RED)
        for l in wrap(d, line, font(FONT_CN, 21), col_w - 92)[:2]:
            d.text((M + 72, yy), l, font=font(FONT_CN, 21), fill=(214, 190, 194))
            yy += 31
        yy += 14
    yy = top + 92
    for line in cleaner:
        d.text((M + col_w + 60, yy), "√", font=font(FONT_CN_BOLD, 24), fill=GREEN)
        for l in wrap(d, line, font(FONT_CN, 21), col_w - 120)[:2]:
            d.text((M + col_w + 100, yy), l, font=font(FONT_CN, 21), fill=(190, 235, 214))
            yy += 31
        yy += 14

    # ---------------- UI mock section ----------------
    y = 2320
    section_label(img, y, "WHAT YOU GET")
    d = ImageDraw.Draw(img)
    d.text((M, y + 48), "看得见的效果", font=font(FONT_CN_BOLD, 48), fill=WHITE)
    d.text((M, y + 108), "组件选择、原生设置、纯净开关，全部按你的选择来。", font=font(FONT_CN, 24), fill=MUTED)

    # left mock: components
    lx, ly = M, y + 166
    lw, lh = 610, 520
    shadow_card(img, [lx, ly, lx + lw, ly + lh], radius=24, fill=(12, 25, 39), outline=(32, 55, 78))
    d = ImageDraw.Draw(img)
    d.text((lx + 28, ly + 24), "可选组件（默认不安装）", font=font(FONT_CN_BOLD, 24), fill=WHITE)
    d.text((lx + 28, ly + 60), "自己决定装什么", font=font(FONT_CN, 18), fill=MUTED)
    rows = [("手写输入", "HandInput", False), ("图片表情", "PicFace", False), ("PDF / 商业中心", "biz_center", False), ("游戏中心", "game_center", False), ("桌面宠物", "isgpet", False), ("系统美化", "systembeautify", False)]
    ry = ly + 104
    for label, tag, checked in rows:
        d.rounded_rectangle([lx + 28, ry, lx + lw - 28, ry + 54], radius=12, fill=(16, 32, 48), outline=(28, 48, 68), width=1)
        d.rounded_rectangle([lx + 44, ry + 16, lx + 66, ry + 38], radius=5, outline=(70, 96, 120), width=2)
        if checked:
            d.line([(lx + 48, ry + 27), (lx + 55, ry + 34), (lx + 63, ry + 21)], fill=GREEN, width=3)
        d.text((lx + 82, ry + 12), label, font=font(FONT_CN, 19), fill=(220, 230, 242))
        d.text((lx + lw - 150, ry + 16), tag, font=font(FONT_LATIN, 16), fill=(92, 118, 142))
        ry += 64

    # right mock: settings
    rx, ry2 = M + 638, y + 166
    rw, rh = W - M - rx, 520
    shadow_card(img, [rx, ry2, rx + rw, ry2 + rh], radius=24, fill=(238, 242, 247), outline=(200, 210, 222))
    d = ImageDraw.Draw(img)
    # sidebar
    d.rounded_rectangle([rx, ry2, rx + 160, ry2 + rh], radius=24, fill=(230, 235, 243))
    d.text((rx + 20, ry2 + 26), "搜狗输入法", font=font(FONT_CN_BOLD, 18), fill=(50, 60, 75))
    nav = ["输入", "外观", "快捷键", "跨设备", "专业模式", "推荐管理"]
    ny = ry2 + 78
    for i, n in enumerate(nav):
        if i == 0:
            d.rounded_rectangle([rx + 14, ny - 6, rx + 146, ny + 30], radius=8, fill=(255, 255, 255))
        d.text((rx + 28, ny), n, font=font(FONT_CN, 17), fill=(90, 100, 115) if i else (40, 50, 65))
        ny += 46
    # main
    d.text((rx + 188, ry2 + 30), "默认状态", font=font(FONT_CN, 18), fill=(130, 140, 155))
    d.rounded_rectangle([rx + 188, ry2 + 66, rx + rw - 22, ry2 + 180], radius=14, fill=(255, 255, 255))
    for i, t in enumerate(["你好", "Hello", "简体", "繁體"]):
        bx = rx + 190 + i * 98
        d.rounded_rectangle([bx, ry2 + 86, bx + 88, ry2 + 142], radius=10, fill=(92, 156, 255))
        d.text((bx + 44, ry2 + 114), t, font=font(FONT_CN_BOLD, 18), fill=WHITE, anchor="mm")
    d.text((rx + 188, ry2 + 204), "拼音设置", font=font(FONT_CN_BOLD, 20), fill=(55, 65, 80))
    d.text((rx + 188, ry2 + 242), "拼音纠错", font=font(FONT_CN, 19), fill=(70, 80, 95))
    d.text((rx + 188, ry2 + 274), "拼音输错时自动纠正，如 lign => ling", font=font(FONT_CN, 15), fill=(140, 150, 165))
    d.text((rx + 188, ry2 + 326), "模糊音设置", font=font(FONT_CN, 19), fill=(70, 80, 95))
    d.rounded_rectangle([rx + 188, ry2 + 360, rx + rw - 22, ry2 + 388], radius=7, fill=(245, 247, 250), outline=(225, 230, 238))

    # ---------------- steps ----------------
    y = 3010
    section_label(img, y, "QUICK START")
    d = ImageDraw.Draw(img)
    d.text((M, y + 48), "三步开始", font=font(FONT_CN_BOLD, 48), fill=WHITE)
    steps = [
        ("01", "下载", "Release 下载 lite；或本地构建 full。"),
        ("02", "选择", "自动检测已安装 / 自动下载官方包 / 勾选组件"),
        ("03", "重启", "开始菜单 → 纯净设置，随时开关各项功能"),
    ]
    sx = M
    for i, (n, t, s) in enumerate(steps):
        box = [sx, y + 130, sx + 400, y + 300]
        shadow_card(img, box, radius=22, fill=(15, 29, 44), outline=(30, 54, 76))
        d = ImageDraw.Draw(img)
        d.text((sx + 26, y + 148), n, font=font(FONT_LATIN, 42), fill=GREEN)
        d.text((sx + 92, y + 154), t, font=font(FONT_CN_BOLD, 26), fill=WHITE)
        for j, line in enumerate(wrap(d, s, font(FONT_CN, 18), 340)[:3]):
            d.text((sx + 92, y + 198 + j * 28), line, font=font(FONT_CN, 18), fill=MUTED)
        sx += 424

    # ---------------- footer ----------------
    fy = 3400
    shadow_card(img, [M, fy, W - M, fy + 560], radius=28, fill=(10, 25, 35), outline=(30, 80, 66))
    d = ImageDraw.Draw(img)
    d.text((M + 44, fy + 40), "CleanerSouGouIME", font=font(FONT_LATIN, 44), fill=WHITE)
    d.text((M + 44, fy + 100), "全网最强搜狗输入法", font=font(FONT_CN_BOLD, 32), fill=GREEN)
    d.text((M + 44, fy + 154), "github.com/Kldxst/CleanerSouGouIME", font=font(FONT_LATIN, 26), fill=CYAN)
    d.text((M + 44, fy + 204), "AGPL-3.0-or-later  ·  非官方项目  ·  不包含搜狗安装包", font=font(FONT_CN, 18), fill=MUTED)
    d.text((M + 44, fy + 246), "Star the repo  ·  Release  ·  Issues  ·  PRs welcome", font=font(FONT_LATIN, 18), fill=(130, 160, 185))

    # QR
    try:
        import qrcode
        qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=2)
        qr.add_data("https://github.com/Kldxst/CleanerSouGouIME")
        qr.make(fit=True)
        qimg = qr.make_image(fill_color=(7, 15, 24), back_color=(255, 255, 255)).convert("RGB")
        qimg = qimg.resize((250, 250), Image.Resampling.NEAREST)
        img.paste(qimg, (W - M - 290, fy + 48))
        d = ImageDraw.Draw(img)
        d.text((W - M - 290, fy + 306), "扫码进 GitHub", font=font(FONT_CN, 17), fill=MUTED)
    except Exception:
        pass

    d.text((M + 44, fy + 330), "适合人群：讨厌广告/推广/捆绑、但不想牺牲词库和输入体验的搜狗用户。", font=font(FONT_CN, 20), fill=(175, 195, 212))
    d.text((M + 44, fy + 386), "不修改核心 IME 二进制；不破坏系统输入法；可随时卸载。", font=font(FONT_CN, 18), fill=(140, 165, 185))
    d.text((M + 44, fy + 440), "License: AGPL-3.0-or-later  ·  Wrapper only, no Sogou binaries included.", font=font(FONT_LATIN, 16), fill=(110, 135, 160))
    d.text((M + 44, fy + 480), "Made for the community. Use at your own risk.", font=font(FONT_LATIN, 16), fill=(110, 135, 160))

    # crop based on footer
    final_h = fy + 600
    img = img.crop((0, 0, W, final_h))
    img = img.convert("RGB")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"saved {OUT} ({img.width}x{img.height})")

if __name__ == "__main__":
    main()
