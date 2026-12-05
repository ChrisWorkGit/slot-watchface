#!/usr/bin/env python3
"""
Asset generator for the Casino Watch Face (Wear OS 5+ WFF v2).

Generates:
- High-resolution static casino slot cabinet & curved 4-reel drums (cabinet_bg.png, 450x450)
- Static idle overlay thumbnail with transparent reels & upright pull lever (slot_idle.png)
- 4 distinct staggered 4-reel slot spin + pull-lever WebP animations (spin_*.webp)
- Minimalist tintable HUD icons (icon_steps.png, icon_battery.png, icon_bolt.png)
- Watch face picker preview (preview.png, 450x450)
- Adaptive & legacy Android launcher icons (mipmap-*)
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF_BOLD_PATH = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

RES_DIR = Path(__file__).resolve().parent.parent / "watchface" / "src" / "main" / "res"
OUT_DIR = RES_DIR / "drawable"

# Shared Watchface Canvas Geometry (450x450) — MUST match watchface.xml exactly
CANVAS = 450
CX = 225
CY = 225

# Outer 4-reel cabinet bezel
CAB_X0, CAB_Y0 = 42, 148
CAB_X1, CAB_Y1 = 382, 302

# 4 Reel interior windows (width=72, height=138, y=156..294)
REEL_Y0, REEL_Y1 = 156, 294
REEL_H = REEL_Y1 - REEL_Y0  # 138
REEL_W = 72
REEL_XS = [50, 129, 223, 302]  # H1, H2, M1, M2

# Pull lever track center X (right side of cabinet)
LEVER_CX = 407
LEVER_Y_TOP = 166
LEVER_Y_MID = 225
LEVER_Y_BOT = 284

# Animated PartAnimatedImage bounding box in watchface.xml:
# x=42, y=146, width=386, height=160  -> covers (42..428, 146..306)
ANIM_BOX_X = 42
ANIM_BOX_Y = 146
ANIM_BOX_W = 386
ANIM_BOX_H = 160

# WebP pixel dimensions: exact 1:1 native resolution (386x160) -> zero rescaling blur & ~37 MB total RAM (limit 100 MB)
ANIM_W = 386
ANIM_H = 160
ANIM_FRAMES = 34
FRAME_DURATION_MS = 62  # ~16.1 FPS -> ~2.1s silky casino spin

# 4 varied spin animations (different symbol orders & payline highlight accents)
SPIN_VARIANTS = [
    (
        "spin_jackpot_gold",
        [
            ["seven", "cherry", "steps", "diamond", "digit_1", "bell", "battery", "clover"],
            ["diamond", "seven", "battery", "star", "digit_0", "cherry", "steps", "bell"],
            ["clover", "steps", "seven", "cherry", "digit_5", "diamond", "battery", "star"],
            ["battery", "bell", "star", "seven", "digit_9", "clover", "cherry", "steps"],
        ],
        (255, 222, 120),
    ),
    (
        "spin_lucky_seven",
        [
            ["cherry", "seven", "diamond", "steps", "digit_2", "star", "battery", "bell"],
            ["seven", "bell", "steps", "clover", "digit_3", "diamond", "cherry", "battery"],
            ["star", "battery", "diamond", "seven", "digit_4", "steps", "bell", "clover"],
            ["seven", "cherry", "clover", "battery", "digit_7", "star", "steps", "diamond"],
        ],
        (255, 110, 126),
    ),
    (
        "spin_diamond_rush",
        [
            ["diamond", "steps", "star", "seven", "digit_0", "cherry", "battery", "clover"],
            ["clover", "diamond", "battery", "bell", "digit_8", "steps", "seven", "star"],
            ["steps", "bell", "diamond", "cherry", "digit_2", "battery", "clover", "seven"],
            ["diamond", "star", "steps", "battery", "digit_6", "seven", "bell", "cherry"],
        ],
        (110, 232, 255),
    ),
    (
        "spin_cherry_blitz",
        [
            ["bell", "cherry", "battery", "clover", "digit_1", "seven", "steps", "diamond"],
            ["steps", "cherry", "diamond", "seven", "digit_9", "star", "battery", "bell"],
            ["battery", "cherry", "star", "steps", "digit_3", "clover", "diamond", "seven"],
            ["cherry", "steps", "bell", "diamond", "digit_0", "battery", "seven", "star"],
        ],
        (92, 238, 178),
    ),
]


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def draw_star_poly(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r_outer: float,
    r_inner: float,
    points: int = 5,
    fill=(255, 215, 80, 255),
    outline=None,
    width: int = 1,
) -> None:
    verts = []
    for i in range(points * 2):
        ang = math.radians(-90.0 + i * (180.0 / points))
        r = r_outer if i % 2 == 0 else r_inner
        verts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(verts, fill=fill)
    if outline is not None:
        draw.line(verts + [verts[0]], fill=outline, width=width, joint="curve")


def render_symbol_tile(name: str, size: int = 96) -> Image.Image:
    """Render a crisp, vibrant, custom vector casino/telemetry symbol on a transparent square."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = cy = size / 2.0
    s = size / 100.0

    if name == "cherry":
        # Curved green stems
        d.line(
            [(cx - 18 * s, cy + 8 * s), (cx - 6 * s, cy - 18 * s), (cx + 4 * s, cy - 34 * s)],
            fill=(56, 176, 86, 255),
            width=max(2, int(4.5 * s)),
        )
        d.line(
            [(cx + 18 * s, cy + 14 * s), (cx + 14 * s, cy - 12 * s), (cx + 4 * s, cy - 34 * s)],
            fill=(44, 152, 72, 255),
            width=max(2, int(4.5 * s)),
        )
        # Leaf
        leaf = [
            (cx + 4 * s, cy - 33 * s),
            (cx + 24 * s, cy - 38 * s),
            (cx + 32 * s, cy - 26 * s),
            (cx + 14 * s, cy - 21 * s),
        ]
        d.polygon(leaf, fill=(46, 198, 98, 255), outline=(22, 118, 56, 255))
        # Left & right glossy crimson cherries
        for (bx, by, br) in [(cx - 17 * s, cy + 17 * s, 18 * s), (cx + 17 * s, cy + 21 * s, 18 * s)]:
            d.ellipse([bx - br, by - br, bx + br, by + br], fill=(196, 18, 36, 255))
            ir = br * 0.80
            d.ellipse([bx - ir - 1 * s, by - ir - 1 * s, bx + ir - 1 * s, by + ir - 1 * s], fill=(232, 32, 52, 255))
            # Specular shine
            d.ellipse(
                [bx - br * 0.55, by - br * 0.58, bx - br * 0.12, by - br * 0.18],
                fill=(255, 210, 215, 235),
            )

    elif name == "seven":
        font = load_font(FONT_SERIF_BOLD_PATH, int(82 * s))
        # Golden metallic drop outline + vibrant crimson core
        for dx, dy in [(-3, -3), (3, -3), (-3, 3), (3, 3), (0, -3), (0, 3), (-3, 0), (3, 0)]:
            d.text((cx + dx * s * 0.9, cy + dy * s * 0.9), "7", font=font, fill=(248, 206, 98, 255), anchor="mm")
        d.text((cx, cy), "7", font=font, fill=(224, 24, 42, 255), anchor="mm")
        # Inner bright highlight offset
        font_in = load_font(FONT_SERIF_BOLD_PATH, int(74 * s))
        d.text((cx - 1 * s, cy - 1 * s), "7", font=font_in, fill=(255, 68, 82, 160), anchor="mm")

    elif name == "diamond":
        # Brilliant-cut cyan-white diamond
        top_l = (cx - 22 * s, cy - 26 * s)
        top_r = (cx + 22 * s, cy - 26 * s)
        mid_l = (cx - 36 * s, cy - 6 * s)
        mid_r = (cx + 36 * s, cy - 6 * s)
        bot = (cx, cy + 36 * s)
        in_l = (cx - 14 * s, cy - 6 * s)
        in_r = (cx + 14 * s, cy - 6 * s)
        # Main silhouette
        d.polygon([top_l, top_r, mid_r, bot, mid_l], fill=(38, 196, 242, 255))
        # Facets
        d.polygon([top_l, top_r, in_r, in_l], fill=(185, 244, 255, 255))
        d.polygon([top_l, in_l, mid_l], fill=(96, 224, 255, 255))
        d.polygon([top_r, mid_r, in_r], fill=(24, 152, 212, 255))
        d.polygon([in_l, in_r, bot], fill=(128, 232, 255, 255))
        d.polygon([mid_l, in_l, bot], fill=(30, 168, 222, 255))
        d.polygon([in_r, mid_r, bot], fill=(16, 122, 182, 255))
        # Crisp white facet edges
        edge_col = (232, 252, 255, 220)
        lw = max(1, int(2 * s))
        d.line([top_l, top_r, mid_r, bot, mid_l, top_l], fill=edge_col, width=lw)
        d.line([mid_l, mid_r], fill=edge_col, width=lw)
        d.line([top_l, in_l, bot], fill=edge_col, width=lw)
        d.line([top_r, in_r, bot], fill=edge_col, width=lw)

    elif name == "bell":
        # Golden Liberty Casino Bell
        # Top crown ring
        d.ellipse([cx - 8 * s, cy - 35 * s, cx + 8 * s, cy - 20 * s], outline=(245, 206, 102, 255), width=max(2, int(4 * s)))
        # Clapper
        d.ellipse([cx - 9 * s, cy + 20 * s, cx + 9 * s, cy + 36 * s], fill=(196, 144, 42, 255))
        # Bell body
        body = [
            (cx - 22 * s, cy - 12 * s),
            (cx - 18 * s, cy - 23 * s),
            (cx, cy - 27 * s),
            (cx + 18 * s, cy - 23 * s),
            (cx + 22 * s, cy - 12 * s),
            (cx + 30 * s, cy + 16 * s),
            (cx + 35 * s, cy + 23 * s),
            (cx - 35 * s, cy + 23 * s),
            (cx - 30 * s, cy + 16 * s),
        ]
        d.polygon(body, fill=(238, 188, 66, 255), outline=(146, 102, 24, 255))
        # Specular highlight curve on left side of bell
        d.line(
            [(cx - 12 * s, cy - 16 * s), (cx - 16 * s, cy + 8 * s)],
            fill=(255, 244, 190, 225),
            width=max(2, int(5 * s)),
        )
        # Bottom rim band
        d.rounded_rectangle(
            [cx - 36 * s, cy + 17 * s, cx + 36 * s, cy + 26 * s],
            radius=int(4 * s),
            fill=(255, 222, 118, 255),
            outline=(140, 96, 22, 255),
            width=max(1, int(2 * s)),
        )

    elif name == "clover":
        # Lucky 4-leaf emerald casino clover
        d.line(
            [(cx, cy + 4 * s), (cx - 4 * s, cy + 26 * s), (cx - 12 * s, cy + 36 * s)],
            fill=(22, 148, 76, 255),
            width=max(2, int(5 * s)),
        )
        for ang_deg in [45, 135, 225, 315]:
            rad = math.radians(ang_deg)
            lx = cx + 17 * s * math.cos(rad)
            ly = cy - 4 * s + 17 * s * math.sin(rad)
            lr = 16 * s
            d.ellipse([lx - lr, ly - lr, lx + lr, ly + lr], fill=(22, 186, 98, 255), outline=(12, 112, 58, 255), width=max(1, int(2 * s)))
            d.ellipse(
                [lx - lr * 0.55, ly - lr * 0.55, lx + lr * 0.25, ly + lr * 0.25],
                fill=(92, 236, 152, 175),
            )
        d.ellipse([cx - 7 * s, cy - 11 * s, cx + 7 * s, cy + 3 * s], fill=(160, 250, 196, 220))

    elif name == "star":
        draw_star_poly(
            d, cx, cy, 35 * s, 15 * s,
            fill=(248, 200, 68, 255),
            outline=(168, 116, 24, 255),
            width=max(2, int(2.5 * s)),
        )
        draw_star_poly(
            d, cx, cy - 1 * s, 21 * s, 9 * s,
            fill=(255, 240, 164, 230),
        )

    elif name == "steps":
        # Custom Emerald Casino Medallion with crisp twin footprints (Schritte-Symbol!)
        r_out = 34 * s
        d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=(12, 86, 56, 255), outline=(238, 200, 98, 255), width=max(2, int(3.5 * s)))
        r_in = 28 * s
        d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], fill=(16, 158, 102, 255))
        # Left footprint
        d.ellipse([cx - 16 * s, cy - 14 * s, cx - 3 * s, cy + 4 * s], fill=(242, 255, 246, 255))
        d.ellipse([cx - 14 * s, cy + 6 * s, cx - 5 * s, cy + 16 * s], fill=(242, 255, 246, 255))
        # Right footprint (slightly lower)
        d.ellipse([cx + 3 * s, cy - 4 * s, cx + 16 * s, cy + 14 * s], fill=(242, 255, 246, 255))
        d.ellipse([cx + 5 * s, cy + 16 * s, cx + 14 * s, cy + 25 * s], fill=(242, 255, 246, 255))

    elif name == "battery":
        # Custom Gold/Amber Casino Battery Cell + Lightning Bolt (Akku-Symbol!)
        r_out = 34 * s
        d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=(72, 46, 12, 255), outline=(245, 208, 108, 255), width=max(2, int(3.5 * s)))
        # Vertical battery cell body inside medallion
        d.rounded_rectangle(
            [cx - 16 * s, cy - 16 * s, cx + 16 * s, cy + 22 * s],
            radius=int(4 * s),
            fill=(26, 22, 16, 255),
            outline=(252, 218, 118, 255),
            width=max(2, int(3 * s)),
        )
        # Battery terminal cap
        d.rounded_rectangle(
            [cx - 7 * s, cy - 23 * s, cx + 7 * s, cy - 15 * s],
            radius=int(2 * s),
            fill=(252, 218, 118, 255),
        )
        # Glowing green/gold charge bars
        d.rectangle([cx - 11 * s, cy + 10 * s, cx + 11 * s, cy + 17 * s], fill=(52, 218, 138, 255))
        d.rectangle([cx - 11 * s, cy + 0 * s, cx + 11 * s, cy + 7 * s], fill=(52, 218, 138, 255))
        d.rectangle([cx - 11 * s, cy - 10 * s, cx + 11 * s, cy - 3 * s], fill=(252, 214, 88, 255))
        # Crisp lightning bolt overlay
        bolt = [
            (cx + 3 * s, cy - 11 * s),
            (cx - 7 * s, cy + 3 * s),
            (cx + 0 * s, cy + 3 * s),
            (cx - 3 * s, cy + 16 * s),
            (cx + 8 * s, cy + 1 * s),
            (cx + 1 * s, cy + 1 * s),
        ]
        d.polygon(bolt, fill=(255, 252, 224, 255))

    elif name.startswith("digit_"):
        digit = name.split("_")[1]
        font = load_font(FONT_BOLD_PATH, int(74 * s))
        # Subtle shadow + crisp warm-ivory casino numeral
        d.text((cx + 2 * s, cy + 3 * s), digit, font=font, fill=(10, 8, 6, 180), anchor="mm")
        d.text((cx, cy), digit, font=font, fill=(255, 246, 220, 255), anchor="mm")

    return img


def make_cylindrical_reel_drum(w: int, h: int) -> Image.Image:
    """Create a realistic curved 3D obsidian-charcoal mechanical slot reel drum backdrop."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    px = img.load()
    for y in range(h):
        # Normalized vertical position (-1 top .. 0 center .. +1 bottom)
        ny = (y / float(h - 1)) * 2.0 - 1.0
        # Cylindrical cosine falloff (brighter at front center, deep curve shadow at top & bottom)
        cyl = math.cos(ny * math.pi * 0.46)
        cyl = max(0.0, cyl)
        base_r = int(10 + 28 * (cyl ** 1.35))
        base_g = int(10 + 25 * (cyl ** 1.35))
        base_b = int(14 + 26 * (cyl ** 1.35))
        # Subtle warm metallic specular band slightly above center
        spec = math.exp(-((ny + 0.14) / 0.22) ** 2) * 14.0
        for x in range(w):
            nx = (x / float(w - 1)) * 2.0 - 1.0
            # Side inset shadow from metallic reel dividers
            edge = 1.0 - 0.38 * (abs(nx) ** 4.0)
            r = min(255, int((base_r + spec) * edge))
            g = min(255, int((base_g + spec * 0.85) * edge))
            b = min(255, int((base_b + spec * 0.55) * edge))
            px[x, y] = (r, g, b, 255)
    return img


def make_cylinder_shadow_mask(w: int, h: int) -> Image.Image:
    """Translucent top/bottom cylinder shading overlay applied over spinning reels."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y in range(h):
        ny = (y / float(h - 1)) * 2.0 - 1.0
        # Heavy curved shadow near top & bottom, transparent in center payline
        dark = max(0.0, (abs(ny) - 0.30) / 0.70)
        alpha = int(min(220, (dark ** 1.55) * 225))
        # Subtle glass glare line near top-center
        glare = int(math.exp(-((ny + 0.36) / 0.11) ** 2) * 16)
        for x in range(w):
            nx = (x / float(w - 1)) * 2.0 - 1.0
            side_dark = int(min(130, (max(0.0, (abs(nx) - 0.78) / 0.22) ** 1.6) * 140))
            if glare > 4 and alpha < 40:
                px[x, y] = (255, 248, 224, glare)
            else:
                px[x, y] = (5, 4, 7, max(alpha, side_dark))
    return img


def draw_cabinet_bg(out_path: Path, symbol_cache: dict[str, Image.Image]) -> None:
    """Render 450x450 luxury casino slot cabinet (4x supersampled)."""
    scale = 4
    S = CANVAS * scale
    cx = cy = S // 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    draw = ImageDraw.Draw(img)

    # 1. Deep burgundy-obsidian circular cabinet gradient
    max_r = int(224 * scale)
    for r in range(max_r, 0, -3):
        t = r / float(max_r)
        # Rich dark velvet-burgundy glow in center, obsidian near outer gold rim
        bell = math.sin(min(1.0, t) * math.pi)
        cr = int(12 + 34 * (1.0 - t * 0.65) + 12 * bell)
        cg = int(7 + 12 * (1.0 - t * 0.65) + 5 * bell)
        cb = int(10 + 16 * (1.0 - t * 0.65) + 6 * bell)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(cr, cg, cb, 255))

    # 2. Outer brushed champagne-gold double bezel rings
    def ring(radius_px: float, width_px: float, color: tuple[int, int, int, int]):
        rr = int(radius_px * scale)
        ww = max(1, int(width_px * scale))
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=color, width=ww)

    ring(223.5, 2.5, (142, 108, 44, 255))
    ring(221.4, 2.0, (242, 208, 126, 255))
    ring(219.4, 1.2, (88, 64, 24, 255))
    ring(196.0, 1.0, (140, 108, 46, 95))

    # 3. Top Marquee Chasing Bulbs Arch (308 deg -> 52 deg across 12 o'clock at R=207)
    bulb_r_orbit = 207 * scale
    glow_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow_layer)
    bulb_coords = []
    for deg in range(-52, 53, 13):  # 9 warm marquee bulbs
        rad = math.radians(deg - 90.0)
        bx = cx + bulb_r_orbit * math.cos(rad)
        by = cy + bulb_r_orbit * math.sin(rad)
        bulb_coords.append((bx, by))
        hr = 10.5 * scale
        gdraw.ellipse([bx - hr, by - hr, bx + hr, by + hr], fill=(255, 198, 72, 115))
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=4.5 * scale))
    img.alpha_composite(glow_layer)
    draw = ImageDraw.Draw(img)

    for bx, by in bulb_coords:
        # Brass bulb socket
        sr = 5.6 * scale
        draw.ellipse([bx - sr, by - sr, bx + sr, by + sr], fill=(142, 102, 34, 255), outline=(240, 204, 116, 255), width=max(1, scale))
        # Warm glowing ivory-gold bulb core
        br = 3.6 * scale
        draw.ellipse([bx - br, by - br, bx + br, by + br], fill=(255, 246, 206, 255))

    # Bottom 6-o'clock golden diamond accent separating Steps & Battery bezel arcs
    dy_bot = cy + 208 * scale
    dia = [
        (cx, dy_bot - 6.5 * scale),
        (cx + 6.5 * scale, dy_bot),
        (cx, dy_bot + 6.5 * scale),
        (cx - 6.5 * scale, dy_bot),
    ]
    draw.polygon(dia, fill=(240, 204, 112, 255), outline=(128, 92, 32, 255))

    # 4. Top Crown Emblem & "CASINO" Marquee Plaque (y=42..96)
    crown_y = 50 * scale
    crown_pts = [
        (cx - 16 * scale, crown_y + 8 * scale),
        (cx - 19 * scale, crown_y - 4 * scale),
        (cx - 8 * scale, crown_y + 1 * scale),
        (cx, crown_y - 9 * scale),
        (cx + 8 * scale, crown_y + 1 * scale),
        (cx + 19 * scale, crown_y - 4 * scale),
        (cx + 16 * scale, crown_y + 8 * scale),
    ]
    draw.polygon(crown_pts, fill=(244, 206, 108, 255), outline=(140, 98, 28, 255))
    # Tiny ruby jewel in center of crown
    draw.ellipse(
        [cx - 2.6 * scale, crown_y + 0.5 * scale, cx + 2.6 * scale, crown_y + 5.7 * scale],
        fill=(220, 30, 50, 255),
    )

    # Marquee nameplate plaque
    px0, py0, px1, py1 = 148 * scale, 66 * scale, 302 * scale, 97 * scale
    draw.rounded_rectangle(
        [px0, py0, px1, py1],
        radius=12 * scale,
        fill=(46, 10, 18, 255),
        outline=(236, 198, 104, 255),
        width=2 * scale,
    )
    draw.rounded_rectangle(
        [px0 + 3 * scale, py0 + 3 * scale, px1 - 3 * scale, py1 - 3 * scale],
        radius=10 * scale,
        outline=(140, 102, 36, 180),
        width=1 * scale,
    )
    marquee_font = load_font(FONT_SERIF_BOLD_PATH, int(20.0 * scale))
    draw.text((cx + 1 * scale, 82.5 * scale), "CASINO", font=marquee_font, fill=(18, 6, 8, 220), anchor="mm")
    draw.text((cx, 81.5 * scale), "CASINO", font=marquee_font, fill=(252, 224, 142, 255), anchor="mm")

    # 5. Recessed Right Pull-Lever Housing (x=380..418, y=184..266)
    lh_x0, lh_y0, lh_x1, lh_y1 = 378 * scale, 188 * scale, 417 * scale, 262 * scale
    draw.rounded_rectangle(
        [lh_x0, lh_y0, lh_x1, lh_y1],
        radius=12 * scale,
        fill=(42, 32, 22, 255),
        outline=(212, 174, 88, 255),
        width=2 * scale,
    )
    # Dark vertical track channel inside housing
    draw.rounded_rectangle(
        [401 * scale, 198 * scale, 413 * scale, 252 * scale],
        radius=5 * scale,
        fill=(10, 9, 12, 255),
        outline=(118, 92, 42, 255),
        width=1 * scale,
    )

    # 6. Main 4-Reel Mechanical Slot Cabinet Bezel (x=42..382, y=148..302)
    bx0, by0, bx1, by1 = CAB_X0 * scale, CAB_Y0 * scale, CAB_X1 * scale, CAB_Y1 * scale
    # Outer metallic bevel shadow
    draw.rounded_rectangle(
        [bx0 - 2 * scale, by0 - 2 * scale, bx1 + 2 * scale, by1 + 2 * scale],
        radius=17 * scale,
        fill=(8, 6, 8, 255),
    )
    # Outer brushed gold frame
    draw.rounded_rectangle(
        [bx0, by0, bx1, by1],
        radius=15 * scale,
        fill=(188, 148, 66, 255),
        outline=(252, 224, 142, 255),
        width=2 * scale,
    )
    # Inner bronze step bevel
    draw.rounded_rectangle(
        [bx0 + 4 * scale, by0 + 4 * scale, bx1 - 4 * scale, by1 - 4 * scale],
        radius=12 * scale,
        fill=(32, 24, 18, 255),
        outline=(104, 76, 28, 255),
        width=2 * scale,
    )

    # 7. Render the 4 Curved 3D Cylindrical Reel Drums + Peeking Top/Bottom Symbols
    drum_hi = make_cylindrical_reel_drum(REEL_W * scale, REEL_H * scale)
    cyl_shadow_hi = make_cylinder_shadow_mask(REEL_W * scale, REEL_H * scale)

    # Peeking top/bottom casino & telemetry symbols on each resting reel
    peek_pairs = [
        ("cherry", "steps"),     # Reel 1 (H1): Cherries above, Steps below
        ("diamond", "bell"),     # Reel 2 (H2): Diamond above, Bell below
        ("clover", "star"),      # Reel 3 (M1): Clover above, Star below
        ("seven", "battery"),    # Reel 4 (M2): Lucky 7 above, Battery below
    ]

    for idx, rx in enumerate(REEL_XS):
        reel_img = drum_hi.copy()
        top_sym_name, bot_sym_name = peek_pairs[idx]

        # Perspective-squashed peeking top symbol (curving up over the drum top)
        sym_w = int(42 * scale)
        sym_h = int(28 * scale)
        top_sym = symbol_cache[top_sym_name].resize((sym_w, sym_h), Image.Resampling.LANCZOS)
        # Dim slightly so center live digit dominates unmistakably
        top_sym_dim = top_sym.copy()
        a_top = top_sym_dim.getchannel("A").point(lambda v: int(v * 0.68))
        top_sym_dim.putalpha(a_top)
        reel_img.alpha_composite(top_sym_dim, ((REEL_W * scale - sym_w) // 2, int(3 * scale)))

        # Perspective-squashed peeking bottom symbol (curving down under drum bottom)
        bot_sym = symbol_cache[bot_sym_name].resize((sym_w, sym_h), Image.Resampling.LANCZOS)
        bot_sym_dim = bot_sym.copy()
        a_bot = bot_sym_dim.getchannel("A").point(lambda v: int(v * 0.68))
        bot_sym_dim.putalpha(a_bot)
        reel_img.alpha_composite(bot_sym_dim, ((REEL_W * scale - sym_w) // 2, REEL_H * scale - sym_h - int(3 * scale)))

        # Apply cylindrical depth shading over peeking symbols
        reel_img.alpha_composite(cyl_shadow_hi)

        # Subtle horizontal golden payline guide rails inside each reel
        rdraw = ImageDraw.Draw(reel_img)
        rdraw.line([(0, int(34 * scale)), (REEL_W * scale, int(34 * scale))], fill=(230, 194, 96, 60), width=max(1, scale))
        rdraw.line([(0, int(104 * scale)), (REEL_W * scale, int(104 * scale))], fill=(230, 194, 96, 60), width=max(1, scale))

        # Rounded clip mask for clean reel corners
        mask = Image.new("L", (REEL_W * scale, REEL_H * scale), 0)
        ImageDraw.Draw(mask).rounded_rectangle(
            [0, 0, REEL_W * scale - 1, REEL_H * scale - 1],
            radius=7 * scale,
            fill=255,
        )
        img.paste(reel_img, (rx * scale, REEL_Y0 * scale), mask)

        # Crisp gold-bronze recessed border around each reel well
        draw.rounded_rectangle(
            [rx * scale, REEL_Y0 * scale, (rx + REEL_W) * scale, REEL_Y1 * scale],
            radius=7 * scale,
            outline=(158, 122, 52, 220),
            width=max(1, int(1.4 * scale)),
        )

    # Metallic vertical separator trims between H1|H2 and M1|M2
    for div_x in [125.5, 298.5]:
        draw.line(
            [(div_x * scale, (REEL_Y0 + 4) * scale), (div_x * scale, (REEL_Y1 - 4) * scale)],
            fill=(232, 194, 102, 220),
            width=int(2.2 * scale),
        )

    # Central Colon Column recessed metal panel (x=203..221)
    draw.rounded_rectangle(
        [204 * scale, (REEL_Y0 + 6) * scale, 220 * scale, (REEL_Y1 - 6) * scale],
        radius=5 * scale,
        fill=(18, 14, 16, 255),
        outline=(118, 90, 38, 160),
        width=scale,
    )

    # Payline Pointer Triangles on Left & Right of Cabinet (y=225)
    left_tri = [
        (35 * scale, 217 * scale),
        (48 * scale, 225 * scale),
        (35 * scale, 233 * scale),
    ]
    draw.polygon(left_tri, fill=(230, 38, 56, 255), outline=(255, 222, 134, 255))
    right_tri = [
        (389 * scale, 217 * scale),
        (376 * scale, 225 * scale),
        (389 * scale, 233 * scale),
    ]
    draw.polygon(right_tri, fill=(230, 38, 56, 255), outline=(255, 222, 134, 255))

    # 8. Lower Twin Casino Credit / Telemetry Trays (Steps Left, Battery Right)
    for (tx0, tx1, label) in [(96, 216, "STEPS"), (234, 354, "POWER")]:
        ty0, ty1 = 320, 366
        draw.rounded_rectangle(
            [tx0 * scale, ty0 * scale, tx1 * scale, ty1 * scale],
            radius=11 * scale,
            fill=(14, 12, 15, 255),
            outline=(212, 174, 88, 225),
            width=int(1.8 * scale),
        )
        draw.rounded_rectangle(
            [(tx0 + 2.5) * scale, (ty0 + 2.5) * scale, (tx1 - 2.5) * scale, (ty1 - 2.5) * scale],
            radius=9 * scale,
            outline=(92, 68, 26, 150),
            width=scale,
        )
        # Tiny etched casino label centered on top border of tray
        lbl_font = load_font(FONT_BOLD_PATH, int(8.0 * scale))
        lcx = ((tx0 + tx1) / 2.0) * scale
        draw.rectangle([lcx - 22 * scale, (ty0 - 4) * scale, lcx + 22 * scale, (ty0 + 5) * scale], fill=(24, 12, 16, 255))
        draw.text((lcx, (ty0 + 0.5) * scale), label, font=lbl_font, fill=(214, 178, 92, 235), anchor="mm")

    # Downsample 4x -> 450x450 razor sharp
    final_img = img.resize((CANVAS, CANVAS), Image.Resampling.LANCZOS)
    final_img.save(out_path, "PNG", optimize=True)


def draw_pull_lever(
    canvas: Image.Image,
    pull_t: float,
    sx_to_ax,
    sy_to_ay,
    scale_x: float,
    scale_y: float,
) -> None:
    """
    Draw a dead-straight, razor-sharp 3D cylindrical chrome arm & glossy ruby ball knob
    centered precisely inside the recessed vertical lever channel (x = LEVER_CX).
    pull_t in [0.0 (UP) .. 1.0 (DOWN)].
    """
    d = ImageDraw.Draw(canvas)
    piv_x = float(LEVER_CX)
    piv_y = float(LEVER_Y_MID)

    # Smooth angular swing from -62 deg (UP) to +62 deg (DOWN), dead-straight vertically
    ang = math.radians(-62.0 + 124.0 * pull_t)
    knob_y = LEVER_Y_MID + (LEVER_Y_BOT - LEVER_Y_MID) * math.sin(ang) / math.sin(math.radians(62.0))
    knob_x = piv_x
    # Subtle 3D perspective scale as the knob swings closest to the viewer at mid-stroke
    knob_r = 12.0 + 2.2 * math.cos(ang)

    ax_piv, ay_piv = sx_to_ax(piv_x), sy_to_ay(piv_y)
    ax_kn, ay_kn = sx_to_ax(knob_x), sy_to_ay(knob_y)
    ar_x = knob_r * scale_x
    ar_y = knob_r * scale_y

    # 1. Sculpted 3D metallic gold pivot collar seated in the recessed slot
    kr_x, kr_y = 6.6 * scale_x, 6.6 * scale_y
    d.ellipse(
        [ax_piv - kr_x + 1.2 * scale_x, ay_piv - kr_y + 1.5 * scale_y, ax_piv + kr_x + 1.2 * scale_x, ay_piv + kr_y + 1.5 * scale_y],
        fill=(6, 4, 6, 170),
    )
    d.ellipse(
        [ax_piv - kr_x, ay_piv - kr_y, ax_piv + kr_x, ay_piv + kr_y],
        fill=(182, 142, 62, 255),
        outline=(92, 66, 22, 255),
        width=max(1, int(1.3 * scale_x)),
    )
    d.ellipse(
        [ax_piv - kr_x * 0.72, ay_piv - kr_y * 0.72, ax_piv + kr_x * 0.58, ay_piv + kr_y * 0.58],
        fill=(246, 214, 128, 255),
    )

    # 2. Perfectly vertical 3D cylindrical chrome shaft (no draw.line stair-stepping!)
    top_y = min(ay_piv, ay_kn)
    bot_y = max(ay_piv, ay_kn)
    if bot_y - top_y > 1.5 * scale_y:
        half_w = 3.2 * scale_x
        rad = max(2, int(half_w))
        # Soft drop shadow behind rod
        d.rounded_rectangle(
            [ax_piv - half_w + 1.6 * scale_x, top_y, ax_piv + half_w + 1.6 * scale_x, bot_y],
            radius=rad,
            fill=(6, 4, 6, 155),
        )
        # Outer dark steel rod silhouette
        d.rounded_rectangle(
            [ax_piv - half_w, top_y, ax_piv + half_w, bot_y],
            radius=rad,
            fill=(112, 118, 128, 255),
        )
        # Mid brushed-chrome body
        d.rounded_rectangle(
            [ax_piv - half_w * 0.76, top_y + 0.5 * scale_y, ax_piv + half_w * 0.72, bot_y - 0.5 * scale_y],
            radius=max(1, int(half_w * 0.7)),
            fill=(196, 202, 212, 255),
        )
        # Bright vertical specular chrome highlight down left-center
        d.rounded_rectangle(
            [ax_piv - half_w * 0.48, top_y + 1.0 * scale_y, ax_piv + half_w * 0.08, bot_y - 1.0 * scale_y],
            radius=max(1, int(half_w * 0.3)),
            fill=(246, 250, 255, 250),
        )

    # 3. Glossy 3D crimson ruby ball knob (smooth multi-ring radial shading)
    # Drop shadow
    d.ellipse(
        [ax_kn - ar_x + 1.8 * scale_x, ay_kn - ar_y + 2.6 * scale_y, ax_kn + ar_x + 1.8 * scale_x, ay_kn + ar_y + 2.6 * scale_y],
        fill=(8, 3, 5, 175),
    )
    # Dark outer ruby rim with subtle warm gold edge reflection
    d.ellipse(
        [ax_kn - ar_x, ay_kn - ar_y, ax_kn + ar_x, ay_kn + ar_y],
        fill=(124, 10, 24, 255),
        outline=(236, 194, 114, 200),
        width=max(1, int(1.2 * scale_x)),
    )
    # Smooth radial dome layers shifted slightly up-left toward light source
    steps = 7
    for i in range(steps):
        t = i / float(steps - 1)  # 0 outer -> 1 inner core
        frac = 0.90 - 0.58 * t
        off_x = -ar_x * 0.14 * t
        off_y = -ar_y * 0.16 * t
        cr = int(156 + 86 * t)
        cg = int(14 + 34 * (t ** 1.4))
        cb = int(28 + 38 * (t ** 1.4))
        d.ellipse(
            [ax_kn + off_x - ar_x * frac, ay_kn + off_y - ar_y * frac,
             ax_kn + off_x + ar_x * frac, ay_kn + off_y + ar_y * frac],
            fill=(cr, cg, cb, 255),
        )
    # Crisp glossy specular highlight dot + soft halo
    d.ellipse(
        [ax_kn - ar_x * 0.54, ay_kn - ar_y * 0.56, ax_kn - ar_x * 0.10, ay_kn - ar_y * 0.14],
        fill=(255, 212, 218, 175),
    )
    d.ellipse(
        [ax_kn - ar_x * 0.46, ay_kn - ar_y * 0.48, ax_kn - ar_x * 0.18, ay_kn - ar_y * 0.22],
        fill=(255, 244, 246, 245),
    )


def render_idle_overlay(out_path: Path) -> Image.Image:
    """
    Render static thumbnail overlay (ANIM_W x ANIM_H, 3x supersampled):
    100% transparent over all 4 reel windows + resting upright chrome/ruby pull lever on the right.
    """
    ss = 3
    W, H = ANIM_W * ss, ANIM_H * ss
    scale_x = W / float(ANIM_BOX_W)
    scale_y = H / float(ANIM_BOX_H)
    sx_to_ax = lambda sx: (sx - ANIM_BOX_X) * scale_x
    sy_to_ay = lambda sy: (sy - ANIM_BOX_Y) * scale_y

    hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_pull_lever(hi, 0.0, sx_to_ax, sy_to_ay, scale_x, scale_y)

    idle = hi.resize((ANIM_W, ANIM_H), Image.Resampling.LANCZOS)
    idle.save(out_path, "PNG", optimize=True)
    return idle


def build_reel_strip(
    symbol_names: list[str],
    reel_w: int,
    cell_h: int,
    symbol_cache: dict[str, Image.Image],
) -> Image.Image:
    """Build a seamless looping vertical strip of vibrant slot symbols on an obsidian-velvet band."""
    n = len(symbol_names)
    strip_h = n * cell_h
    strip = Image.new("RGBA", (reel_w, strip_h), (24, 22, 28, 255))
    d = ImageDraw.Draw(strip)

    # Subtle vertical sheen across strip background
    for x in range(reel_w):
        nx = (x / float(max(1, reel_w - 1))) * 2.0 - 1.0
        edge = 1.0 - 0.35 * (abs(nx) ** 3.5)
        r = int(28 * edge)
        g = int(25 * edge)
        b = int(31 * edge)
        d.line([(x, 0), (x, strip_h)], fill=(r, g, b, 255))

    sym_sz = int(min(reel_w * 0.84, cell_h * 0.82))
    for i, name in enumerate(symbol_names):
        y0 = i * cell_h
        # Subtle gold divider line between cells on the spinning drum
        d.line([(int(reel_w * 0.12), y0), (int(reel_w * 0.88), y0)], fill=(140, 112, 54, 75), width=2)
        sym = symbol_cache[name].resize((sym_sz, sym_sz), Image.Resampling.LANCZOS)
        ox = (reel_w - sym_sz) // 2
        oy = y0 + (cell_h - sym_sz) // 2
        strip.alpha_composite(sym, (ox, oy))

    return strip


def sample_scrolling_reel(
    strip: Image.Image,
    y_offset: float,
    reel_w: int,
    reel_h: int,
    velocity_px: float,
    cyl_shadow: Image.Image,
) -> Image.Image:
    """Sample a vertical window from the looping reel strip with realistic directional motion blur."""
    strip_h = strip.height

    def crop_wrap(offset_f: float) -> Image.Image:
        off = int(offset_f) % strip_h
        out = Image.new("RGBA", (reel_w, reel_h), (20, 18, 24, 255))
        if off + reel_h <= strip_h:
            out.paste(strip.crop((0, off, reel_w, off + reel_h)), (0, 0))
        else:
            first_h = strip_h - off
            out.paste(strip.crop((0, off, reel_w, strip_h)), (0, 0))
            out.paste(strip.crop((0, 0, reel_w, reel_h - first_h)), (0, first_h))
        return out

    # Smooth 5-tap directional vertical motion blur proportional to spin speed
    if velocity_px > 18.0:
        span = min(velocity_px * 0.36, reel_h * 0.24)
        taps = [crop_wrap(y_offset + span * k) for k in (-0.5, -0.25, 0.0, 0.25, 0.5)]
        blended = taps[0]
        for idx, t in enumerate(taps[1:], start=2):
            blended = Image.blend(blended, t, 1.0 / idx)
    elif velocity_px > 7.0:
        span = velocity_px * 0.22
        a = crop_wrap(y_offset - span * 0.5)
        b = crop_wrap(y_offset)
        c = crop_wrap(y_offset + span * 0.5)
        blended = Image.blend(Image.blend(a, b, 0.5), c, 0.34)
    else:
        blended = crop_wrap(y_offset)

    # Apply 3D cylindrical roll-off shadow on top & bottom
    blended.alpha_composite(cyl_shadow)
    return blended


def generate_spin_animation(
    stem: str,
    reel_symbol_lists: list[list[str]],
    accent_rgb: tuple[int, int, int],
    symbol_cache: dict[str, Image.Image],
) -> Image.Image:
    """Generate a 34-frame staggered 4-reel slot spin + pull-lever animated WebP."""
    ss = 3
    W, H = ANIM_W * ss, ANIM_H * ss
    scale_x = W / float(ANIM_BOX_W)
    scale_y = H / float(ANIM_BOX_H)
    sx_to_ax = lambda sx: (sx - ANIM_BOX_X) * scale_x
    sy_to_ay = lambda sy: (sy - ANIM_BOX_Y) * scale_y

    rw_px = int(round(REEL_W * scale_x))
    rh_px = int(round(REEL_H * scale_y))
    cell_h = int(round(rh_px * 0.56))  # ~1.8 symbols visible simultaneously in window

    # Pre-build looping reel strips & reusable cylinder shadow + rounded corner mask
    strips = [build_reel_strip(syms, rw_px, cell_h, symbol_cache) for syms in reel_symbol_lists]
    cyl_shadow = make_cylinder_shadow_mask(rw_px, rh_px)
    reel_mask = Image.new("L", (rw_px, rh_px), 0)
    ImageDraw.Draw(reel_mask).rounded_rectangle(
        [0, 0, rw_px - 1, rh_px - 1],
        radius=max(4, int(round(7 * scale_x))),
        fill=255,
    )

    # Staggered lock-in flash frames left-to-right (H1 -> H2 -> M1 -> M2)
    stop_frames = [14, 19, 24, 29]
    # Pre-compute cumulative scroll offset per reel (accelerates, cruises fast, decelerates right into lock-in)
    reel_offsets: list[list[tuple[float, float]]] = []
    for r_idx, stop_f in enumerate(stop_frames):
        pos = float(r_idx * cell_h * 1.7)
        traj = []
        for f in range(ANIM_FRAMES):
            if f < stop_f:
                u = f / float(stop_f)
                # Fast spin-up (0..0.15), blazing cruise (0.15..0.72), dramatic mechanical braking (0.72..1.0)
                if u < 0.15:
                    speed = (0.25 + 0.75 * (u / 0.15)) * (cell_h * 0.92)
                elif u < 0.72:
                    speed = cell_h * (0.96 + 0.08 * (r_idx % 2))
                else:
                    dec = (u - 0.72) / 0.28
                    speed = cell_h * 0.96 * max(0.14, (1.0 - dec) ** 1.35)
                pos += speed
                traj.append((pos, speed))
            else:
                traj.append((pos, 0.0))
        reel_offsets.append(traj)

    frames: list[Image.Image] = []
    mid_spin_snapshot = None

    for f in range(ANIM_FRAMES):
        hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hi)

        # 1. Pull-lever motion: pulls down (frames 0..4), springs back up (frames 5..10), rests up (11..33)
        if f <= 4:
            u = f / 4.0
            pull_t = math.sin(u * math.pi * 0.5)
        elif f <= 10:
            u = (f - 4) / 6.0
            # Elastic return with subtle mechanical settle
            pull_t = max(0.0, (1.0 - u) ** 1.6)
        else:
            pull_t = 0.0
        draw_pull_lever(hi, pull_t, sx_to_ax, sy_to_ay, scale_x, scale_y)

        # 2. Render each of the 4 reels
        for r_idx, rx in enumerate(REEL_XS):
            stop_f = stop_frames[r_idx]
            rx0 = int(round(sx_to_ax(rx)))
            ry0 = int(round(sy_to_ay(REEL_Y0)))

            if f < stop_f:
                # Actively spinning — opaque curved drum hides static digit underneath
                pos, vel = reel_offsets[r_idx][f]
                reel_frame = sample_scrolling_reel(strips[r_idx], pos, rw_px, rh_px, vel, cyl_shadow)
                hi.paste(reel_frame, (rx0, ry0), reel_mask)

            elif f == stop_f:
                # Crisp golden mechanical lock-in shutter gleam (semi-translucent flash unveiling live digit!)
                flash = Image.new("RGBA", (rw_px, rh_px), (0, 0, 0, 0))
                fd = ImageDraw.Draw(flash)
                # Soft golden payline burst
                fd.rounded_rectangle(
                    [0, 0, rw_px - 1, rh_px - 1],
                    radius=max(4, int(round(7 * scale_x))),
                    fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 145),
                )
                fd.rectangle(
                    [0, int(rh_px * 0.26), rw_px, int(rh_px * 0.74)],
                    fill=(255, 250, 224, 185),
                )
                hi.alpha_composite(flash, (rx0, ry0))
                d.rounded_rectangle(
                    [rx0, ry0, rx0 + rw_px - 1, ry0 + rh_px - 1],
                    radius=max(4, int(round(7 * scale_x))),
                    outline=(255, 242, 186, 255),
                    width=max(2, int(3.2 * scale_x)),
                )

            elif f <= stop_f + 3:
                # Reel interior is 100% TRANSPARENT -> REAL LIVE TIME DIGIT SHOWS THROUGH!
                # Draw a fading golden lock-in rim glow around the locked reel
                decay = 1.0 - (f - stop_f) / 3.5
                glow_a = int(235 * decay)
                d.rounded_rectangle(
                    [rx0, ry0, rx0 + rw_px - 1, ry0 + rh_px - 1],
                    radius=max(4, int(round(7 * scale_x))),
                    outline=(accent_rgb[0], accent_rgb[1], accent_rgb[2], glow_a),
                    width=max(2, int(2.6 * scale_x)),
                )

        # 3. Jackpot Payline Celebration Shimmer across all 4 revealed reels (frames 30..32)
        if 30 <= f <= 32:
            prog = (f - 30) / 2.0  # 0.0 -> 1.0
            glow_a = int(220 * (1.0 - 0.55 * prog))
            fx0 = int(round(sx_to_ax(CAB_X0 + 2)))
            fy0 = int(round(sy_to_ay(CAB_Y0 + 2)))
            fx1 = int(round(sx_to_ax(CAB_X1 - 2)))
            fy1 = int(round(sy_to_ay(CAB_Y1 - 2)))
            d.rounded_rectangle(
                [fx0, fy0, fx1, fy1],
                radius=max(6, int(round(14 * scale_x))),
                outline=(255, 236, 152, glow_a),
                width=max(2, int(3.0 * scale_x)),
            )
            # Highlight the payline arrows
            for tri in [
                [(sx_to_ax(35), sy_to_ay(217)), (sx_to_ax(48), sy_to_ay(225)), (sx_to_ax(35), sy_to_ay(233))],
                [(sx_to_ax(389), sy_to_ay(217)), (sx_to_ax(376), sy_to_ay(225)), (sx_to_ax(389), sy_to_ay(233))],
            ]:
                d.polygon(tri, fill=(255, 240, 160, glow_a))

        # Frame 33 (last frame): ONLY upright resting lever, all 4 reel interiors 100% transparent!
        frame_img = hi.resize((ANIM_W, ANIM_H), Image.Resampling.LANCZOS)
        frames.append(frame_img)

        if f == 16:  # Mid-spin snapshot (Reel 1 already locked on H1, Reels 2..4 still spinning!)
            mid_spin_snapshot = frame_img.copy()

    out_webp = OUT_DIR / f"{stem}.webp"
    durations = [FRAME_DURATION_MS] * (ANIM_FRAMES - 1) + [120]
    frames[0].save(
        out_webp,
        format="WEBP",
        save_all=True,
        append_images=frames[1:],
        duration=durations,
        loop=1,
        quality=94,
        method=5,
    )
    return mid_spin_snapshot if mid_spin_snapshot is not None else frames[-1]


def draw_icon_steps(out_path: Path) -> None:
    """Crisp 64x64 white-on-transparent footsteps icon (tintable by WFF themeColor)."""
    S = 256
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = (255, 255, 255, 255)
    # Left footprint
    d.ellipse([48, 36, 114, 134], fill=w)
    d.ellipse([58, 144, 108, 198], fill=w)
    # Right footprint (offset lower)
    d.ellipse([140, 70, 206, 168], fill=w)
    d.ellipse([150, 178, 200, 232], fill=w)
    img.resize((64, 64), Image.Resampling.LANCZOS).save(out_path, "PNG", optimize=True)


def draw_icon_battery(out_path: Path) -> None:
    """Crisp 64x64 white-on-transparent horizontal battery icon (tintable)."""
    S = 256
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    w = (255, 255, 255, 255)
    d.rounded_rectangle([24, 68, 214, 188], radius=24, outline=w, width=18)
    d.rounded_rectangle([222, 102, 240, 154], radius=8, fill=w)
    # Charge fill bars inside
    d.rounded_rectangle([52, 96, 100, 160], radius=8, fill=w)
    d.rounded_rectangle([112, 96, 160, 160], radius=8, fill=w)
    img.resize((64, 64), Image.Resampling.LANCZOS).save(out_path, "PNG", optimize=True)


def draw_icon_bolt(out_path: Path) -> None:
    """Crisp 64x64 white-on-transparent charging lightning bolt icon (tintable)."""
    S = 256
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    bolt = [
        (146, 20),
        (56, 142),
        (120, 142),
        (102, 236),
        (202, 110),
        (136, 110),
    ]
    d.polygon(bolt, fill=(255, 255, 255, 255))
    img.resize((64, 64), Image.Resampling.LANCZOS).save(out_path, "PNG", optimize=True)


def draw_preview(cabinet_path: Path, overlay_img: Image.Image, out_path: Path) -> None:
    """Render realistic 450x450 watchface picker preview matching watchface.xml."""
    img = Image.open(cabinet_path).convert("RGBA")
    d = ImageDraw.Draw(img)

    # Outer lower-bezel progress arcs (Steps bottom-left, Battery bottom-right)
    # Convert WFF angles (0=12h clockwise) to Pillow arc angles (0=3h clockwise -> pil = wff - 90)
    arc_layer = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arc_layer)
    bbox = [225 - 208, 225 - 208, 225 + 208, 225 + 208]
    # Steps track & 74% fill (192..244 -> pil 102..154)
    ad.arc(bbox, start=102, end=154, fill=(230, 194, 96, 60), width=7)
    ad.arc(bbox, start=102, end=140, fill=(16, 185, 129, 255), width=7)
    # Battery track & 84% fill (116..168 -> pil 26..78)
    ad.arc(bbox, start=26, end=78, fill=(230, 194, 96, 60), width=7)
    ad.arc(bbox, start=34, end=78, fill=(230, 194, 96, 255), width=7)
    img.alpha_composite(arc_layer)
    d = ImageDraw.Draw(img)

    # Date below marquee
    f_date = load_font(FONT_BOLD_PATH, 15)
    d.text((225, 119), "DO 3. DEZ", font=f_date, fill=(230, 194, 96, 255), anchor="mm")

    # 4 Live Time Reel Digits ("1", "0", ":", "0", "9")
    f_digit = load_font(FONT_BOLD_PATH, 58)
    digits = ["1", "0", "0", "9"]
    for rx, dig in zip(REEL_XS, digits):
        d.text((rx + REEL_W / 2.0, 225), dig, font=f_digit, fill=(255, 248, 231, 255), anchor="mm")

    # Colon dots
    d.ellipse([207, 201, 217, 211], fill=(230, 194, 96, 255))
    d.ellipse([207, 239, 217, 249], fill=(230, 194, 96, 255))

    # Composite overlay (resting lever or mid-spin snapshot)
    ov_scaled = overlay_img.resize((ANIM_BOX_W, ANIM_BOX_H), Image.Resampling.LANCZOS)
    img.alpha_composite(ov_scaled, (ANIM_BOX_X, ANIM_BOX_Y))

    # Steps & Battery HUD inside lower credit trays
    f_hud = load_font(FONT_BOLD_PATH, 18)
    steps_ic = Image.open(OUT_DIR / "icon_steps.png").convert("RGBA").resize((20, 20), Image.Resampling.LANCZOS)
    steps_tint = Image.new("RGBA", (20, 20), (16, 185, 129, 255))
    steps_tint.putalpha(steps_ic.getchannel("A"))
    img.alpha_composite(steps_tint, (108, 333))
    d.text((134, 343), "7420", font=f_hud, fill=(255, 248, 231, 255), anchor="lm")

    batt_ic = Image.open(OUT_DIR / "icon_battery.png").convert("RGBA").resize((20, 20), Image.Resampling.LANCZOS)
    batt_tint = Image.new("RGBA", (20, 20), (230, 194, 96, 255))
    batt_tint.putalpha(batt_ic.getchannel("A"))
    img.alpha_composite(batt_tint, (248, 333))
    d.text((274, 343), "84%", font=f_hud, fill=(255, 248, 231, 255), anchor="lm")

    # Spin hint cue
    f_hint = load_font(FONT_BOLD_PATH, 11)
    d.text((225, 386), "TAP TO SPIN", font=f_hint, fill=(230, 194, 96, 230), anchor="mm")

    # Circular watch mask for clean picker preview
    mask = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, CANVAS - 1, CANVAS - 1], fill=255)
    out = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    out.save(out_path, "PNG", optimize=True)


def draw_app_icons(symbol_cache: dict[str, Image.Image]) -> None:
    """Generate adaptive foreground + legacy square/round Android launcher icons."""
    S = 512
    cx = cy = S // 2
    disc = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(disc)

    # Luxury crimson-obsidian circular badge with double gold rim
    r_outer = int(S * 0.48)
    d.ellipse([cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer], fill=(30, 10, 16, 255), outline=(240, 202, 106, 255), width=14)
    r_in = int(S * 0.435)
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], outline=(136, 98, 36, 200), width=4)

    # Golden slot machine window with 3 glowing "7 7 7" reels
    wx0, wy0, wx1, wy1 = 84, 174, 404, 338
    d.rounded_rectangle([wx0, wy0, wx1, wy1], radius=24, fill=(198, 158, 72, 255), outline=(255, 228, 146, 255), width=6)
    d.rounded_rectangle([wx0 + 10, wy0 + 10, wx1 - 10, wy1 - 10], radius=18, fill=(22, 18, 22, 255))

    seven_tile = symbol_cache["seven"].resize((88, 88), Image.Resampling.LANCZOS)
    for i, rx in enumerate([102, 200, 298]):
        d.rounded_rectangle([rx, 194, rx + 88, 318], radius=12, fill=(32, 28, 36, 255), outline=(170, 134, 58, 220), width=3)
        disc.alpha_composite(seven_tile, (rx, 212))

    # Mini ruby lever on right edge
    d.line([(416, 260), (434, 176)], fill=(228, 232, 240, 255), width=12)
    d.ellipse([412, 152, 456, 196], fill=(224, 26, 46, 255), outline=(255, 222, 140, 255), width=4)
    d.ellipse([422, 160, 436, 174], fill=(255, 224, 228, 235))

    # Top crown
    crown = [
        (cx - 42, 146), (cx - 50, 114), (cx - 20, 128),
        (cx, 100), (cx + 20, 128), (cx + 50, 114), (cx + 42, 146),
    ]
    d.polygon(crown, fill=(248, 210, 112, 255), outline=(142, 102, 30, 255))

    # 1. Adaptive foreground (432x432 in mipmap-xxxhdpi, safe zone 68%)
    fg = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
    fg_disc = disc.resize((296, 296), Image.Resampling.LANCZOS)
    fg.alpha_composite(fg_disc, ((432 - 296) // 2, (432 - 296) // 2))
    xxxhdpi = RES_DIR / "mipmap-xxxhdpi"
    xxxhdpi.mkdir(parents=True, exist_ok=True)
    fg.save(xxxhdpi / "ic_launcher_foreground.png", "PNG", optimize=True)

    # 2. Legacy square & round mipmaps
    for folder, px in [
        ("mipmap-mdpi", 48),
        ("mipmap-hdpi", 72),
        ("mipmap-xhdpi", 96),
        ("mipmap-xxhdpi", 144),
        ("mipmap-xxxhdpi", 192),
    ]:
        out_d = RES_DIR / folder
        out_d.mkdir(parents=True, exist_ok=True)
        disc.resize((px, px), Image.Resampling.LANCZOS).save(out_d / "ic_launcher_round.png", "PNG", optimize=True)

        sq = Image.new("RGBA", (px, px), (20, 9, 11, 255))
        inner = max(1, int(round(px * 0.90)))
        sq.alpha_composite(disc.resize((inner, inner), Image.Resampling.LANCZOS), ((px - inner) // 2, (px - inner) // 2))
        sq.save(out_d / "ic_launcher.png", "PNG", optimize=True)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Generating Casino Watch Face assets into {OUT_DIR} ...")

    # Build shared crisp symbol tile cache (128x128)
    symbol_names = [
        "cherry", "seven", "diamond", "bell", "clover", "star", "steps", "battery",
        "digit_0", "digit_1", "digit_2", "digit_3", "digit_4",
        "digit_5", "digit_6", "digit_7", "digit_8", "digit_9",
    ]
    symbol_cache = {name: render_symbol_tile(name, size=128) for name in symbol_names}

    cabinet_path = OUT_DIR / "cabinet_bg.png"
    draw_cabinet_bg(cabinet_path, symbol_cache)
    print("  ✓ cabinet_bg.png (450x450)")

    draw_icon_steps(OUT_DIR / "icon_steps.png")
    draw_icon_battery(OUT_DIR / "icon_battery.png")
    draw_icon_bolt(OUT_DIR / "icon_bolt.png")
    print("  ✓ icon_steps.png, icon_battery.png, icon_bolt.png")

    idle_img = render_idle_overlay(OUT_DIR / "slot_idle.png")
    print(f"  ✓ slot_idle.png ({ANIM_W}x{ANIM_H})")

    total_webp_bytes = 0
    mid_spin_img = idle_img
    for stem, sym_lists, accent_rgb in SPIN_VARIANTS:
        snap = generate_spin_animation(stem, sym_lists, accent_rgb, symbol_cache)
        sz = (OUT_DIR / f"{stem}.webp").stat().st_size
        total_webp_bytes += sz
        print(f"  ✓ {stem}.webp ({ANIM_FRAMES} frames, {ANIM_W}x{ANIM_H}, {sz / 1024:.1f} KB)")
        if stem == "spin_jackpot_gold":
            mid_spin_img = snap

    draw_preview(cabinet_path, idle_img, OUT_DIR / "preview.png")
    print(f"  ✓ preview.png (450x450) | Total animated WebP disk size: {total_webp_bytes / 1024:.1f} KB")

    draw_app_icons(symbol_cache)
    print("  ✓ ic_launcher & ic_launcher_round (mdpi..xxxhdpi + adaptive foreground)")


if __name__ == "__main__":
    main()
