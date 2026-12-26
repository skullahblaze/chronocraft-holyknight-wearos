#!/usr/bin/env python3
"""
ChronoCraft: Holy Knight — Wear OS Watch Face Format Asset Generator
Renders 4x-supersampled anti-aliased PNG assets (dials, tintable purple aura layers,
sword-blade analog hands, AOD outlines, complication crests, and 450x450 picker preview).
"""

import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "app", "src", "main", "res", "drawable")
os.makedirs(OUT_DIR, exist_ok=True)

SCALE = 4  # 4x supersampling for crisp edges on Wear OS OLED displays


def load_font(size: int, serif: bool = False):
    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        if serif
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def downsample(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)


def draw_holy_cross(draw: ImageDraw.ImageDraw, cx: float, cy: float, size: float, fill):
    arm = size
    flare = size * 0.34
    waist = size * 0.14
    pts = [
        (cx - flare, cy - arm),
        (cx + flare, cy - arm),
        (cx + waist, cy - waist),
        (cx + arm, cy - flare),
        (cx + arm, cy + flare),
        (cx + waist, cy + waist),
        (cx + flare, cy + arm),
        (cx - flare, cy + arm),
        (cx - waist, cy + waist),
        (cx - arm, cy + flare),
        (cx - arm, cy - flare),
        (cx - waist, cy - waist),
    ]
    draw.polygon(pts, fill=fill)


def make_radial_glow(size: int, center: tuple[float, float], radius: float, color: tuple[int, int, int], max_alpha: int) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    cx, cy = center
    r2 = radius * radius
    for y in range(size):
        dy = y - cy
        dy2 = dy * dy
        if dy2 >= r2:
            continue
        for x in range(size):
            dx = x - cx
            d2 = dx * dx + dy2
            if d2 < r2:
                t = 1.0 - math.sqrt(d2) / radius
                a = int(max_alpha * (t ** 2.1))
                if a > 0:
                    px[x, y] = (color[0], color[1], color[2], a)
    return img


def generate_paladin_dial():
    W = 450 * SCALE
    cx = cy = W / 2
    img = Image.new("RGBA", (W, W), (4, 3, 8, 255))

    # Subtle forged darksteel radial gradient
    small_bg = make_radial_glow(450, (225, 225), 225, (30, 18, 52), 255)
    base = Image.new("RGBA", (450, 450), (5, 4, 10, 255))
    base = Image.alpha_composite(base, small_bg)
    img = base.resize((W, W), Image.Resampling.BILINEAR)
    draw = ImageDraw.Draw(img)

    # 12 Gothic pointed rose-window arches
    arch_color = (192, 132, 252, 46)
    for i in range(12):
        ang = math.radians(i * 30)
        ca, sa = math.cos(ang), math.sin(ang)
        px_u, py_u = -sa, ca
        pts_l, pts_r = [], []
        r0, r1 = 44 * SCALE, 148 * SCALE
        for step in range(21):
            t = step / 20.0
            r = r0 + (r1 - r0) * t
            bulge = math.sin(t * math.pi) * 24 * SCALE
            pts_l.append((cx + ca * r + px_u * bulge, cy + sa * r + py_u * bulge))
            pts_r.append((cx + ca * r - px_u * bulge, cy + sa * r - py_u * bulge))
        draw.line(pts_l, fill=arch_color, width=int(1.2 * SCALE))
        draw.line(pts_r, fill=arch_color, width=int(1.2 * SCALE))

    # Sacred octagram (two rotated squares)
    sq = 60 * SCALE
    for rot_deg in (0, 45):
        rot = math.radians(rot_deg)
        corners = []
        for dx, dy in [(-sq, -sq), (sq, -sq), (sq, sq), (-sq, sq)]:
            rx = dx * math.cos(rot) - dy * math.sin(rot)
            ry = dx * math.sin(rot) + dy * math.cos(rot)
            corners.append((cx + rx, cy + ry))
        draw.polygon(corners, outline=(216, 180, 254, 64), width=int(1.4 * SCALE))

    # Inner sanctum rune ring & outer chapter ring
    for rad, col, w in [
        (84 * SCALE, (168, 85, 247, 85), 1.5 * SCALE),
        (214 * SCALE, (216, 180, 254, 95), 2.0 * SCALE),
        (206 * SCALE, (168, 85, 247, 50), 1.0 * SCALE),
    ]:
        draw.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=col, width=int(w))

    # 60 precision armor ticks
    for i in range(60):
        ang = math.radians(i * 6 - 90)
        is_hour = (i % 5 == 0)
        r_out = 212 * SCALE
        r_in = (196 if is_hour else 204) * SCALE
        col = (243, 232, 255, 235) if is_hour else (192, 132, 252, 110)
        draw.line(
            [(cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in),
             (cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out)],
            fill=col,
            width=int((2.8 if is_hour else 1.2) * SCALE),
        )

    # Cathedral Roman Numerals (XII, III, IX) & Faceted Sword-Pommel Diamond Markers
    roman_font = load_font(22 * SCALE, serif=True)
    roman_map = {0: "XII", 3: "III", 9: "IX"}
    for i in range(12):
        if i == 6:
            continue  # Leave space for bottom sanctum shield complication
        ang = math.radians(i * 30 - 90)
        mr = 176 * SCALE
        mx, my = cx + math.cos(ang) * mr, cy + math.sin(ang) * mr
        if i in roman_map:
            text = roman_map[i]
            draw.text((mx, my), text, font=roman_font, fill=(245, 238, 255, 255), anchor="mm")
        else:
            ca, sa = math.cos(ang), math.sin(ang)
            px_u, py_u = -sa, ca
            d_len = 11 * SCALE
            d_w = 5 * SCALE
            pts = [
                (mx + ca * d_len, my + sa * d_len),
                (mx + px_u * d_w, my + py_u * d_w),
                (mx - ca * d_len, my - sa * d_len),
                (mx - px_u * d_w, my - py_u * d_w),
            ]
            draw.polygon(pts, fill=(233, 213, 255, 240))
            draw.ellipse((mx - 2.4 * SCALE, my - 2.4 * SCALE, mx + 2.4 * SCALE, my + 2.4 * SCALE), fill=(168, 85, 247, 255))

    # Top Holy Knight Cross Crest & Inscription
    draw_holy_cross(draw, cx, 112 * SCALE, 16 * SCALE, (245, 238, 255, 255))
    sub_font = load_font(11 * SCALE, serif=True)
    draw.text((cx, 142 * SCALE), "SANCTUS · PALADIN", font=sub_font, fill=(216, 180, 254, 215), anchor="mm")

    out = downsample(img, 450, 450)
    out.save(os.path.join(OUT_DIR, "bg_paladin_dial.png"))


def generate_paladin_aura():
    # White-alpha tintable aura layer so WFF tintColor="[CONFIGURATION.aura_theme.0]" recolors the glow dynamically!
    center_glow = make_radial_glow(450, (225, 225), 165, (255, 255, 255), 145)
    ring = Image.new("RGBA", (450, 450), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    d.ellipse((10, 10, 440, 440), outline=(255, 255, 255, 190), width=7)
    d.ellipse((142, 142, 308, 308), outline=(255, 255, 255, 130), width=3)
    draw_holy_cross(d, 225, 112, 20, (255, 255, 255, 185))
    ring = ring.filter(ImageFilter.GaussianBlur(radius=9))
    combined = Image.alpha_composite(center_glow, ring)
    combined.save(os.path.join(OUT_DIR, "bg_paladin_aura.png"))


def generate_templar_dial():
    W = 450 * SCALE
    cx = cy = W / 2
    base = Image.new("RGBA", (450, 450), (5, 4, 10, 255))
    bg_grad = make_radial_glow(450, (225, 195), 220, (34, 16, 62), 255)
    base = Image.alpha_composite(base, bg_grad)
    img = base.resize((W, W), Image.Resampling.BILINEAR)
    draw = ImageDraw.Draw(img)

    # Outer runic 60-tick bezel ring
    for i in range(60):
        ang = math.radians(i * 6 - 90)
        is_major = (i % 5 == 0)
        r_out = 216 * SCALE
        r_in = (200 if is_major else 208) * SCALE
        col = (216, 180, 254, 165) if is_major else (168, 85, 247, 75)
        draw.line(
            [(cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in),
             (cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out)],
            fill=col,
            width=int((2.6 if is_major else 1.2) * SCALE),
        )

    # Top Holy Cross Crest
    draw_holy_cross(draw, cx, 64 * SCALE, 15 * SCALE, (245, 238, 255, 255))

    # Armored Gothic Visor Octagonal Frame around Digital Clock
    visor = [
        (56 * SCALE, 116 * SCALE),
        (82 * SCALE, 96 * SCALE),
        (368 * SCALE, 96 * SCALE),
        (394 * SCALE, 116 * SCALE),
        (394 * SCALE, 224 * SCALE),
        (368 * SCALE, 244 * SCALE),
        (82 * SCALE, 244 * SCALE),
        (56 * SCALE, 224 * SCALE),
    ]
    draw.polygon(visor, fill=(10, 6, 22, 255), outline=(192, 132, 252, 220), width=int(2.4 * SCALE))

    # Inner bevel accent lines on visor
    visor_in = [
        (64 * SCALE, 120 * SCALE),
        (86 * SCALE, 103 * SCALE),
        (364 * SCALE, 103 * SCALE),
        (386 * SCALE, 120 * SCALE),
        (386 * SCALE, 220 * SCALE),
        (364 * SCALE, 237 * SCALE),
        (86 * SCALE, 237 * SCALE),
        (64 * SCALE, 220 * SCALE),
    ]
    draw.polygon(visor_in, outline=(243, 232, 255, 70), width=int(1.0 * SCALE))

    out = downsample(img, 450, 450)
    out.save(os.path.join(OUT_DIR, "bg_templar_dial.png"))


def generate_templar_aura():
    bloom = make_radial_glow(450, (225, 175), 175, (255, 255, 255), 155)
    visor_glow = Image.new("RGBA", (450, 450), (0, 0, 0, 0))
    d = ImageDraw.Draw(visor_glow)
    visor = [(56, 116), (82, 96), (368, 96), (394, 116), (394, 224), (368, 244), (82, 244), (56, 224)]
    d.polygon(visor, outline=(255, 255, 255, 210), width=5)
    draw_holy_cross(d, 225, 64, 18, (255, 255, 255, 200))
    visor_glow = visor_glow.filter(ImageFilter.GaussianBlur(radius=8))
    combined = Image.alpha_composite(bloom, visor_glow)
    combined.save(os.path.join(OUT_DIR, "bg_templar_aura.png"))


def generate_chrono_dial():
    W = 450 * SCALE
    cx = cy = W / 2
    img = Image.new("RGBA", (W, W), (10, 12, 17, 255))
    draw = ImageDraw.Draw(img)

    # Outer tachymeter ring
    draw.ellipse((14 * SCALE, 14 * SCALE, 436 * SCALE, 436 * SCALE), outline=(42, 48, 60, 255), width=22 * SCALE)
    tachy_font = load_font(11 * SCALE, serif=False)
    for val in [500, 400, 300, 240, 200, 170, 150, 130, 120, 110, 100, 90, 80, 70, 65, 60]:
        ang = math.radians((3600 / val) * 6 - 90)
        tx = cx + math.cos(ang) * 204 * SCALE
        ty = cy + math.sin(ang) * 204 * SCALE
        draw.text((tx, ty), str(val), font=tachy_font, fill=(160, 168, 182, 255), anchor="mm")

    # Minute / hour ticks
    for i in range(60):
        ang = math.radians(i * 6 - 90)
        is_major = (i % 5 == 0)
        r_out = 186 * SCALE
        r_in = (168 if is_major else 177) * SCALE
        draw.line(
            [(cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in),
             (cx + math.cos(ang) * r_out, cy + math.sin(ang) * r_out)],
            fill=(242, 245, 250, 255) if is_major else (95, 104, 120, 255),
            width=int((3.2 if is_major else 1.2) * SCALE),
        )

    title_font = load_font(13 * SCALE, serif=False)
    sub_font = load_font(10 * SCALE, serif=False)
    draw.text((cx, 116 * SCALE), "CHRONOCRAFT", font=title_font, fill=(242, 245, 250, 255), anchor="mm")
    draw.text((cx, 134 * SCALE), "AUTOMATIC · 100M", font=sub_font, fill=(140, 148, 162, 255), anchor="mm")

    out = downsample(img, 450, 450)
    out.save(os.path.join(OUT_DIR, "bg_chrono_dial.png"))


def generate_sword_hands():
    # 1. Hour Broadsword (60x170, pivot at (30, 130))
    def make_sword(w, h, px, py, tip_y, blade_w, guard_w, guard_y, aod=False):
        img = Image.new("RGBA", (w * SCALE, h * SCALE), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        cx = px * SCALE
        cy = py * SCALE
        ty = tip_y * SCALE
        gy = guard_y * SCALE
        bw = blade_w * SCALE
        gw = guard_w * SCALE

        # Glow underlay in active mode
        if not aod:
            glow_layer = Image.new("RGBA", (w * SCALE, h * SCALE), (0, 0, 0, 0))
            gd = ImageDraw.Draw(glow_layer)
            blade_pts = [
                (cx - bw, gy),
                (cx - bw * 0.72, ty + (gy - ty) * 0.16),
                (cx, ty),
                (cx + bw * 0.72, ty + (gy - ty) * 0.16),
                (cx + bw, gy),
            ]
            gd.polygon(blade_pts, fill=(168, 85, 247, 175))
            glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=6 * SCALE))
            img = Image.alpha_composite(img, glow_layer)
            d = ImageDraw.Draw(img)

        # Grip & pommel below pivot
        pommel = [
            (cx, (h - 6) * SCALE),
            (cx - 4.5 * SCALE, (h - 14) * SCALE),
            (cx - 2.6 * SCALE, gy),
            (cx + 2.6 * SCALE, gy),
            (cx + 4.5 * SCALE, (h - 14) * SCALE),
        ]
        if aod:
            d.polygon(pommel, outline=(255, 255, 255, 230), width=int(1.6 * SCALE))
        else:
            d.polygon(pommel, fill=(175, 160, 210, 255))

        # Ornate Crossguard (quillons)
        guard = [
            (cx - gw, gy + 2 * SCALE),
            (cx - gw * 0.75, gy - 4 * SCALE),
            (cx + gw * 0.75, gy - 4 * SCALE),
            (cx + gw, gy + 2 * SCALE),
            (cx + gw * 0.45, gy + 5 * SCALE),
            (cx - gw * 0.45, gy + 5 * SCALE),
        ]
        if aod:
            d.polygon(guard, outline=(255, 255, 255, 240), width=int(1.6 * SCALE))
        else:
            d.polygon(guard, fill=(238, 224, 255, 255))

        # Steel Sword Blade (two-tone bevel)
        left_half = [
            (cx - bw, gy - 2 * SCALE),
            (cx - bw * 0.68, ty + (gy - ty) * 0.16),
            (cx, ty),
            (cx, gy - 2 * SCALE),
        ]
        right_half = [
            (cx, gy - 2 * SCALE),
            (cx, ty),
            (cx + bw * 0.68, ty + (gy - ty) * 0.16),
            (cx + bw, gy - 2 * SCALE),
        ]
        if aod:
            blade_outline = [
                (cx - bw, gy - 2 * SCALE),
                (cx - bw * 0.68, ty + (gy - ty) * 0.16),
                (cx, ty),
                (cx + bw * 0.68, ty + (gy - ty) * 0.16),
                (cx + bw, gy - 2 * SCALE),
            ]
            d.polygon(blade_outline, fill=(0, 0, 0, 255), outline=(255, 255, 255, 245), width=int(2.0 * SCALE))
        else:
            d.polygon(left_half, fill=(252, 248, 255, 255))
            d.polygon(right_half, fill=(175, 158, 214, 255))
            # Glowing purple sacred fuller down the center of the blade
            d.line([(cx, gy - 8 * SCALE), (cx, ty + (gy - ty) * 0.22)], fill=(168, 85, 247, 255), width=int(max(2.2, blade_w * 0.38) * SCALE))

        return downsample(img, w, h)

    make_sword(60, 170, 30, 130, tip_y=12, blade_w=6.5, guard_w=17, guard_y=114, aod=False).save(os.path.join(OUT_DIR, "hand_sword_hour.png"))
    make_sword(60, 170, 30, 130, tip_y=12, blade_w=6.5, guard_w=17, guard_y=114, aod=True).save(os.path.join(OUT_DIR, "hand_sword_hour_aod.png"))
    make_sword(48, 220, 24, 180, tip_y=10, blade_w=4.8, guard_w=13, guard_y=164, aod=False).save(os.path.join(OUT_DIR, "hand_sword_minute.png"))
    make_sword(48, 220, 24, 180, tip_y=10, blade_w=4.8, guard_w=13, guard_y=164, aod=True).save(os.path.join(OUT_DIR, "hand_sword_minute_aod.png"))

    # 2. Radiant Cross-Staff Seconds Hand (32x240, pivot at (16, 190)) — white-tintable
    sw, sh = 32 * SCALE, 240 * SCALE
    sec = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sec)
    cx = 16 * SCALE
    sd.line([(cx, 226 * SCALE), (cx, 20 * SCALE)], fill=(255, 255, 255, 240), width=int(2.2 * SCALE))
    # Spearhead tip
    sd.polygon([(cx, 8 * SCALE), (cx - 5.5 * SCALE, 28 * SCALE), (cx, 23 * SCALE), (cx + 5.5 * SCALE, 28 * SCALE)], fill=(255, 255, 255, 255))
    # Cross counterweight bar
    sd.line([(cx - 8 * SCALE, 216 * SCALE), (cx + 8 * SCALE, 216 * SCALE)], fill=(255, 255, 255, 255), width=int(2.8 * SCALE))
    downsample(sec, 32, 240).save(os.path.join(OUT_DIR, "hand_cross_second.png"))

    # 3. Center Amethyst Gem Pinion (28x28) — white-tintable core
    gw = 28 * SCALE
    gem = Image.new("RGBA", (gw, gw), (0, 0, 0, 0))
    gd = ImageDraw.Draw(gem)
    gd.ellipse((4 * SCALE, 4 * SCALE, 24 * SCALE, 24 * SCALE), fill=(245, 238, 255, 255))
    gd.ellipse((8 * SCALE, 8 * SCALE, 20 * SCALE, 20 * SCALE), fill=(255, 255, 255, 255))
    downsample(gem, 28, 28).save(os.path.join(OUT_DIR, "hand_center_gem.png"))


def generate_frames_and_icons():
    # 1. Circular Complication Crest Ring (88x88) — border-only white-tintable so dark backing stays obsidian
    W = 88 * SCALE
    ring = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(ring)
    d.ellipse((3 * SCALE, 3 * SCALE, 85 * SCALE, 85 * SCALE), outline=(255, 255, 255, 230), width=int(2.4 * SCALE))
    d.ellipse((8 * SCALE, 8 * SCALE, 80 * SCALE, 80 * SCALE), outline=(255, 255, 255, 85), width=int(1.0 * SCALE))
    downsample(ring, 88, 88).save(os.path.join(OUT_DIR, "comp_crest_ring.png"))

    # 2. Heraldic Heater Shield Frame (80x80) — border-only white-tintable
    SW = 80 * SCALE
    shield = Image.new("RGBA", (SW, SW), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shield)
    pts = [
        (12 * SCALE, 8 * SCALE),
        (68 * SCALE, 8 * SCALE),
        (68 * SCALE, 44 * SCALE),
        (60 * SCALE, 62 * SCALE),
        (40 * SCALE, 74 * SCALE),
        (20 * SCALE, 62 * SCALE),
        (12 * SCALE, 44 * SCALE),
    ]
    sd.polygon(pts, outline=(255, 255, 255, 240), width=int(2.6 * SCALE))
    downsample(shield, 80, 80).save(os.path.join(OUT_DIR, "shield_date_frame.png"))

    # 3. Launcher Icon (192x192)
    IW = 192 * SCALE
    icon = Image.new("RGBA", (IW, IW), (12, 7, 24, 255))
    ig = make_radial_glow(192, (96, 96), 88, (168, 85, 247), 160).resize((IW, IW), Image.Resampling.BILINEAR)
    icon = Image.alpha_composite(icon, ig)
    idraw = ImageDraw.Draw(icon)
    idraw.ellipse((14 * SCALE, 14 * SCALE, 178 * SCALE, 178 * SCALE), outline=(216, 180, 254, 230), width=int(4 * SCALE))
    draw_holy_cross(idraw, 96 * SCALE, 96 * SCALE, 50 * SCALE, (245, 238, 255, 255))
    downsample(icon, 192, 192).save(os.path.join(OUT_DIR, "ic_launcher.png"))


def tint_image(img: Image.Image, rgb: tuple[int, int, int]) -> Image.Image:
    r, g, b, a = img.split()
    tr = Image.new("L", img.size, rgb[0])
    tg = Image.new("L", img.size, rgb[1])
    tb = Image.new("L", img.size, rgb[2])
    return Image.merge("RGBA", (tr, tg, tb, a))


def paste_rotated_hand(canvas: Image.Image, hand: Image.Image, pivot_x: float, pivot_y: float, angle_deg_cw: float):
    pad = 450
    layer = Image.new("RGBA", (pad, pad), (0, 0, 0, 0))
    ox = int(225 - pivot_x)
    oy = int(225 - pivot_y)
    layer.alpha_composite(hand, (ox, oy))
    rotated = layer.rotate(-angle_deg_cw, resample=Image.Resampling.BICUBIC, center=(225, 225))
    canvas.alpha_composite(rotated)


def generate_preview():
    # Composite a realistic 10:10:36 preview of Paladin Relic with purple glow for the Wear OS picker
    dial = Image.open(os.path.join(OUT_DIR, "bg_paladin_dial.png")).convert("RGBA")
    aura = tint_image(Image.open(os.path.join(OUT_DIR, "bg_paladin_aura.png")).convert("RGBA"), (168, 85, 247))
    ring = tint_image(Image.open(os.path.join(OUT_DIR, "comp_crest_ring.png")).convert("RGBA"), (168, 85, 247))
    shield = tint_image(Image.open(os.path.join(OUT_DIR, "shield_date_frame.png")).convert("RGBA"), (168, 85, 247))
    h_hand = Image.open(os.path.join(OUT_DIR, "hand_sword_hour.png")).convert("RGBA")
    m_hand = Image.open(os.path.join(OUT_DIR, "hand_sword_minute.png")).convert("RGBA")
    s_hand = tint_image(Image.open(os.path.join(OUT_DIR, "hand_cross_second.png")).convert("RGBA"), (192, 132, 252))
    gem = tint_image(Image.open(os.path.join(OUT_DIR, "hand_center_gem.png")).convert("RGBA"), (168, 85, 247))

    canvas = Image.alpha_composite(dial, aura)

    # Dark obsidian backings behind complications so numerals have crisp contrast
    back = Image.new("RGBA", (450, 450), (0, 0, 0, 0))
    bd = ImageDraw.Draw(back)
    bd.ellipse((78, 246, 162, 330), fill=(9, 6, 18, 220))
    bd.ellipse((288, 246, 372, 330), fill=(9, 6, 18, 220))
    shield_bg = [(197, 318), (253, 318), (253, 354), (245, 372), (225, 384), (205, 372), (197, 354)]
    bd.polygon(shield_bg, fill=(9, 6, 18, 225))
    canvas = Image.alpha_composite(canvas, back)

    canvas.alpha_composite(ring, (76, 244))
    canvas.alpha_composite(shield, (185, 310))
    canvas.alpha_composite(ring, (286, 244))

    d = ImageDraw.Draw(canvas)
    f_val = load_font(16, serif=False)
    f_lbl = load_font(10, serif=False)
    d.text((120, 284), "7.5k", font=f_val, fill=(245, 238, 255, 255), anchor="mm")
    d.text((120, 303), "STEPS", font=f_lbl, fill=(192, 132, 252, 235), anchor="mm")
    d.text((225, 336), "SAT", font=f_lbl, fill=(192, 132, 252, 245), anchor="mm")
    d.text((225, 358), "26", font=load_font(20, serif=True), fill=(245, 238, 255, 255), anchor="mm")
    d.text((330, 284), "84%", font=f_val, fill=(245, 238, 255, 255), anchor="mm")
    d.text((330, 303), "BAT", font=f_lbl, fill=(192, 132, 252, 235), anchor="mm")

    # 10:10:36 horological showcase angle
    paste_rotated_hand(canvas, h_hand, 30, 130, 305.0)
    paste_rotated_hand(canvas, m_hand, 24, 180, 60.0)
    paste_rotated_hand(canvas, s_hand, 16, 190, 216.0)
    canvas.alpha_composite(gem, (211, 211))

    # 4x anti-aliased circular mask for razor-smooth Wear OS picker thumbnail
    hi_mask = Image.new("L", (450 * SCALE, 450 * SCALE), 0)
    ImageDraw.Draw(hi_mask).ellipse((2 * SCALE, 2 * SCALE, 448 * SCALE, 448 * SCALE), fill=255)
    mask = hi_mask.resize((450, 450), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (450, 450), (0, 0, 0, 0))
    out.paste(canvas, (0, 0), mask)
    out.save(os.path.join(OUT_DIR, "preview.png"))


if __name__ == "__main__":
    generate_paladin_dial()
    generate_paladin_aura()
    generate_templar_dial()
    generate_templar_aura()
    generate_chrono_dial()
    generate_sword_hands()
    generate_frames_and_icons()
    generate_preview()
    print("Generated all Wear OS drawables in", os.path.abspath(OUT_DIR))
