#!/usr/bin/env python3
"""
Play Store listing asset generator for the Casino Watch Face.

Generates Play-Console-compliant graphics into store-assets/play-store/:
- app_icon_512x512.png        (512x512, 32-bit PNG, full-bleed square)
- feature_graphic_1024x500.png (1024x500, 24-bit RGB PNG, no alpha)
- wear-os/wear_01..06.png     (450x450, 1:1, 24-bit RGB PNG, NO frame, NO alpha, NO extra text)
- phone-de/01..04.png         (1080x1920, 9:16, 24-bit RGB PNG, German showcase cards)
- phone-en/01..04.png         (1080x1920, 9:16, 24-bit RGB PNG, English showcase cards)
"""

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
DRAWABLE_DIR = ROOT_DIR / "watchface" / "src" / "main" / "res" / "drawable"
STORE_DIR = ROOT_DIR / "store-assets" / "play-store"
WEAR_DIR = STORE_DIR / "wear-os"
PHONE_DE_DIR = STORE_DIR / "phone-de"
PHONE_EN_DIR = STORE_DIR / "phone-en"

FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_SERIF_BOLD_PATH = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

# Shared coordinates from watchface.xml
CANVAS = 450
REEL_XS = [50, 129, 223, 302]
REEL_W = 72
ANIM_BOX_X, ANIM_BOX_Y = 42, 146
ANIM_BOX_W, ANIM_BOX_H = 386, 160

# Exact 4 color themes from watchface.xml (accent, steps, primary_text, low_batt)
THEMES = {
    "gold": ((230, 194, 96), (16, 185, 129), (255, 248, 231), (220, 38, 38)),
    "ruby": ((255, 107, 129), (245, 158, 11), (255, 245, 240), (239, 68, 68)),
    "emerald": ((52, 211, 153), (245, 208, 97), (236, 253, 245), (239, 68, 68)),
    "platinum": ((226, 232, 240), (56, 189, 248), (255, 255, 255), (239, 68, 68)),
}


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def tint_icon(icon_path: Path, rgb: tuple[int, int, int], size: int = 20) -> Image.Image:
    ic = Image.open(icon_path).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    tinted = Image.new("RGBA", (size, size), (*rgb, 255))
    tinted.putalpha(ic.getchannel("A"))
    return tinted


def extract_webp_frame(webp_path: Path, frame_idx: int) -> Image.Image:
    im = Image.open(webp_path)
    im.seek(frame_idx)
    return im.convert("RGBA")


def render_watch_screen(
    theme_key: str,
    time_str: str = "10:09",
    date_str: str = "DO 3. DEZ",
    steps: int = 7420,
    battery: int = 84,
    charging: bool = False,
    show_hint: bool = True,
    overlay_img: Image.Image | None = None,
    ambient: bool = False,
) -> Image.Image:
    """Render an authentic 450x450 Wear OS watchface screenshot on pure black (no transparency)."""
    accent, steps_col, text_col, alert_col = THEMES[theme_key]
    img = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 255))

    if ambient:
        # Minimalist AOD wireframe (matches watchface.xml ambient_wireframe)
        d = ImageDraw.Draw(img)
        wire_col = (*accent, 155)
        for rx in REEL_XS:
            d.rounded_rectangle([rx, 172, rx + REEL_W, 278], radius=8, outline=wire_col, width=2)

        f_date = load_font(FONT_BOLD_PATH, 15)
        d.text((225, 119), date_str, font=f_date, fill=(*accent, 175), anchor="mm")

        f_digit = load_font(FONT_BOLD_PATH, 58)
        digits = [time_str[0], time_str[1], time_str[3], time_str[4]]
        for rx, dig in zip(REEL_XS, digits):
            d.text((rx + REEL_W / 2.0, 225), dig, font=f_digit, fill=(*text_col, 235), anchor="mm")

        d.ellipse([207, 201, 217, 211], fill=(*accent, 180))
        d.ellipse([207, 239, 217, 249], fill=(*accent, 180))

        # Dimmed HUD
        f_hud = load_font(FONT_BOLD_PATH, 18)
        st_ic = tint_icon(DRAWABLE_DIR / "icon_steps.png", steps_col, 20)
        st_ic.putalpha(st_ic.getchannel("A").point(lambda v: int(v * 0.62)))
        img.alpha_composite(st_ic, (108, 333))
        d.text((134, 343), str(steps), font=f_hud, fill=(*text_col, 165), anchor="lm")

        b_ic_file = "icon_bolt.png" if charging else "icon_battery.png"
        b_col = steps_col if charging else (alert_col if battery <= 20 else accent)
        ba_ic = tint_icon(DRAWABLE_DIR / b_ic_file, b_col, 20)
        ba_ic.putalpha(ba_ic.getchannel("A").point(lambda v: int(v * 0.62)))
        img.alpha_composite(ba_ic, (248, 333))
        d.text((274, 343), f"{battery}%", font=f_hud, fill=(*text_col, 165), anchor="lm")

        return img.convert("RGB")

    # Interactive mode
    cabinet = Image.open(DRAWABLE_DIR / "cabinet_bg.png").convert("RGBA")
    img.alpha_composite(cabinet)

    # Outer bezel gauges
    arc_layer = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    ad = ImageDraw.Draw(arc_layer)
    bbox = [225 - 208, 225 - 208, 225 + 208, 225 + 208]

    step_pct = min(100.0, max(0.0, steps / 100.0))
    batt_pct = min(100.0, max(0.0, float(battery)))

    # Steps track & fill (WFF 192..244 -> PIL 102..154)
    ad.arc(bbox, start=102, end=154, fill=(230, 194, 96, 60), width=7)
    ad.arc(bbox, start=102, end=102 + step_pct * 0.52, fill=(*steps_col, 255), width=7)

    # Battery track & fill (WFF 116..168 -> PIL 26..78)
    ad.arc(bbox, start=26, end=78, fill=(230, 194, 96, 60), width=7)
    batt_arc_col = accent if battery > 20 else alert_col
    ad.arc(bbox, start=78 - batt_pct * 0.52, end=78, fill=(*batt_arc_col, 255), width=7)

    img.alpha_composite(arc_layer)
    d = ImageDraw.Draw(img)

    # Date
    f_date = load_font(FONT_BOLD_PATH, 15)
    d.text((225, 119), date_str, font=f_date, fill=(*accent, 255), anchor="mm")

    # 4 Live Time Digits
    f_digit = load_font(FONT_BOLD_PATH, 58)
    digits = [time_str[0], time_str[1], time_str[3], time_str[4]]
    for rx, dig in zip(REEL_XS, digits):
        d.text((rx + REEL_W / 2.0, 225), dig, font=f_digit, fill=(*text_col, 255), anchor="mm")

    # Colon dots
    d.ellipse([207, 201, 217, 211], fill=(*accent, 255))
    d.ellipse([207, 239, 217, 249], fill=(*accent, 255))

    # Overlay (resting lever or mid-spin animation frame)
    if overlay_img is None:
        overlay_img = Image.open(DRAWABLE_DIR / "slot_idle.png").convert("RGBA")
    ov_scaled = overlay_img.resize((ANIM_BOX_W, ANIM_BOX_H), Image.Resampling.LANCZOS)
    img.alpha_composite(ov_scaled, (ANIM_BOX_X, ANIM_BOX_Y))

    # Lower HUD
    f_hud = load_font(FONT_BOLD_PATH, 18)
    img.alpha_composite(tint_icon(DRAWABLE_DIR / "icon_steps.png", steps_col, 20), (108, 333))
    d.text((134, 343), str(steps), font=f_hud, fill=(*text_col, 255), anchor="lm")

    b_ic_file = "icon_bolt.png" if charging else "icon_battery.png"
    b_col = steps_col if charging else (alert_col if battery <= 20 else accent)
    img.alpha_composite(tint_icon(DRAWABLE_DIR / b_ic_file, b_col, 20), (248, 333))
    d.text((274, 343), f"{battery}%", font=f_hud, fill=(*text_col, 255), anchor="lm")

    if show_hint:
        f_hint = load_font(FONT_BOLD_PATH, 11)
        d.text((225, 386), "TAP TO SPIN", font=f_hint, fill=(*accent, 230), anchor="mm")

    # Ensure pure black corners outside the 450px watch circle (no alpha, Wear OS compliant)
    mask = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, CANVAS - 1, CANVAS - 1], fill=255)
    out = Image.new("RGB", (CANVAS, CANVAS), (0, 0, 0))
    out.paste(img.convert("RGB"), (0, 0), mask)
    return out


def make_circular_watch_cutout(screen_rgb: Image.Image, target_size: int) -> Image.Image:
    """Create a clean circular RGBA watch dial cutout with subtle dark metallic ring for promo cards."""
    ss = 2
    s = target_size * ss
    dial = screen_rgb.convert("RGBA").resize((s, s), Image.Resampling.LANCZOS)
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).ellipse([2, 2, s - 3, s - 3], fill=255)

    pad = int(s * 0.06)
    canvas = Image.new("RGBA", (s + pad * 2, s + pad * 2), (0, 0, 0, 0))

    # Soft drop shadow behind watch face
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse(
        [pad - 4, pad + 10, pad + s + 4, pad + s + 18],
        fill=(0, 0, 0, 175),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=pad * 0.42))
    canvas.alpha_composite(shadow)

    # Subtle outer metallic bezel halo (no branded hardware frame, pure minimal glass rim)
    d = ImageDraw.Draw(canvas)
    d.ellipse([pad - 6, pad - 6, pad + s + 6, pad + s + 6], fill=(28, 22, 18, 255), outline=(210, 172, 86, 200), width=4)
    canvas.paste(dial, (pad, pad), mask)
    return canvas.resize((target_size + int(target_size * 0.12), target_size + int(target_size * 0.12)), Image.Resampling.LANCZOS)


def make_luxury_bg(w: int, h: int) -> Image.Image:
    """Create a rich dark velvet-burgundy & subtle golden vignette background (24-bit RGB)."""
    # Render at 1/4 res and upscale smoothly for silky banding-free gradient
    sw, sh = w // 4, h // 4
    small = Image.new("RGB", (sw, sh), (10, 5, 8))
    px = small.load()
    cx, cy = sw * 0.5, sh * 0.45
    max_d = math.hypot(sw * 0.65, sh * 0.65)
    for y in range(sh):
        for x in range(sw):
            d = math.hypot(x - cx, y - cy) / max_d
            g = max(0.0, 1.0 - d ** 1.35)
            r = int(12 + 48 * g)
            gr = int(6 + 14 * g)
            b = int(9 + 18 * g)
            px[x, y] = (r, gr, b)
    bg = small.resize((w, h), Image.Resampling.BICUBIC).convert("RGBA")

    # Subtle golden ambient bokeh orbs
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    orbs = [
        (0.14, 0.18, 0.18, (230, 180, 72, 26)),
        (0.86, 0.22, 0.22, (195, 36, 58, 24)),
        (0.82, 0.80, 0.20, (230, 180, 72, 22)),
        (0.18, 0.78, 0.16, (16, 175, 118, 20)),
    ]
    for fx, fy, fr, col in orbs:
        ox, oy, rr = w * fx, h * fy, min(w, h) * fr
        gd.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], fill=col)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=min(w, h) * 0.08))
    bg.alpha_composite(glow)
    return bg


def generate_app_icon_512() -> None:
    """Generate 512x512 32-bit PNG Google Play App Icon (full-bleed luxury burgundy square)."""
    S = 512
    cx = cy = S // 2
    img = Image.new("RGBA", (S, S), (20, 9, 11, 255))
    # Subtle radial vignette behind emblem
    bg = make_luxury_bg(S, S)
    img.alpha_composite(bg)

    # Reuse crisp adaptive foreground emblem from mipmap-xxxhdpi/ic_launcher_round or render clean at 512
    round_192 = ROOT_DIR / "watchface" / "src" / "main" / "res" / "mipmap-xxxhdpi" / "ic_launcher_foreground.png"
    fg = Image.open(round_192).convert("RGBA")
    # Crop safe zone (432 -> inner 310) and place generously on 512x512 Play Store icon canvas
    pad = (432 - 310) // 2
    cropped = fg.crop((pad, pad, 432 - pad, 432 - pad)).resize((436, 436), Image.Resampling.LANCZOS)
    img.alpha_composite(cropped, ((S - 436) // 2, (S - 436) // 2))
    img.save(STORE_DIR / "app_icon_512x512.png", "PNG", optimize=True)


def generate_feature_graphic(gold_watch: Image.Image, spin_watch: Image.Image) -> None:
    """Generate 1024x500 24-bit RGB PNG Google Play Feature Graphic (no transparency)."""
    W, H = 1024, 500
    bg = make_luxury_bg(W, H)
    d = ImageDraw.Draw(bg)

    # Subtle gold hairline decorative border inset
    d.rounded_rectangle([20, 20, W - 21, H - 21], radius=24, outline=(230, 194, 96, 85), width=2)

    # Left-center branding & value prop (clean breathing room from right watches)
    f_kicker = load_font(FONT_BOLD_PATH, 18)
    f_title = load_font(FONT_SERIF_BOLD_PATH, 72)
    f_sub = load_font(FONT_BOLD_PATH, 23)
    f_pill = load_font(FONT_BOLD_PATH, 14)

    tx = 66
    d.text((tx, 132), "WEAR OS 5+ WATCH FACE", font=f_kicker, fill=(230, 194, 96, 235), anchor="lm")
    d.text((tx, 212), "CASINO", font=f_title, fill=(248, 216, 128, 255), anchor="lm")
    d.text((tx, 290), "4-Reel Slot Machine Live Time", font=f_sub, fill=(242, 234, 224, 235), anchor="lm")

    # Compact feature pills — comfortably clear of the watch face rim (ends < x=510)
    pills = [
        ("TAP & WAKE SPIN", (230, 194, 96)),
        ("STEPS & BATTERY", (16, 185, 129)),
        ("4 THEMES", (255, 107, 129)),
    ]
    px = tx
    for label, col in pills:
        tw = int(d.textlength(label, font=f_pill))
        pw = tw + 22
        d.rounded_rectangle([px, 344, px + pw, 378], radius=17, fill=(28, 16, 20, 220), outline=(*col, 210), width=2)
        d.text((px + pw / 2.0, 361), label, font=f_pill, fill=(255, 248, 236, 255), anchor="mm")
        px += pw + 10

    # Right side: overlapping mid-spin preview behind main Classic Gold watch face
    w_spin = make_circular_watch_cutout(spin_watch, 272)
    bg.alpha_composite(w_spin, (842 - w_spin.width // 2, H // 2 - w_spin.height // 2 - 8))

    w_main = make_circular_watch_cutout(gold_watch, 344)
    bg.alpha_composite(w_main, (718 - w_main.width // 2, H // 2 - w_main.height // 2))

    # Export strictly as 24-bit RGB PNG (no alpha!)
    bg.convert("RGB").save(STORE_DIR / "feature_graphic_1024x500.png", "PNG", optimize=True)


def generate_phone_cards(
    out_dir: Path,
    screens: dict[str, Image.Image],
    lang: str,
) -> None:
    """Generate 4 cohesive 1080x1920 9:16 RGB showcase screenshots for store phone listing."""
    out_dir.mkdir(parents=True, exist_ok=True)
    W, H = 1080, 1920

    copy = {
        "de": [
            ("01_hero_4_walzen.png", "CASINO WATCH FACE", "4 WALZEN.\nECHTE UHRZEIT.", "Mechanischer Casino-Automat mit Live-Uhrzeit,\nSchritten & Akku für Wear OS 5+"),
            ("02_spin_aktion.png", "INTERAKTIVER SPIN", "TIPPEN, AUFWECKEN\n& MINUTEN-SPIN", "Ziehe den Hebel per Tipp, beim Armheben\noder optional bei jedem Minutenwechsel"),
            ("03_farbstile.png", "ANPASSBAR AUF DER UHR", "4 LUXUS-\nFARBSTILE", "Klassik Gold · Karmesin Rubin\nSmaragd Club · Mitternacht Platin"),
            ("04_schritte_akku_aod.png", "SMART & SPARSAM", "SCHRITTE, AKKU\n& ALWAYS-ON", "Live-Fortschrittsbögen, Lade-Anzeige\nund OLED-schonendes Gold-Wireframe AOD"),
        ],
        "en": [
            ("01_hero_4_reels.png", "CASINO WATCH FACE", "4 REELS.\nLIVE TIME.", "Mechanical casino slot watch face with live time,\nsteps & battery for Wear OS 5+"),
            ("02_spin_action.png", "INTERACTIVE SPIN", "TAP, WAKE &\nMINUTE SPIN", "Pull the lever on tap, wrist wake-up,\nor optionally on every minute change"),
            ("03_color_themes.png", "CUSTOMIZE ON WATCH", "4 LUXURY\nCOLOR THEMES", "Classic Gold · Crimson Ruby\nEmerald Club · Midnight Platinum"),
            ("04_steps_battery_aod.png", "SMART & EFFICIENT", "STEPS, BATTERY\n& ALWAYS-ON", "Live bezel gauges, charging indicator,\nand battery-friendly gold wireframe AOD"),
        ],
    }[lang]

    f_kicker = load_font(FONT_BOLD_PATH, 32)
    f_head = load_font(FONT_SERIF_BOLD_PATH, 84)
    f_sub = load_font(FONT_REG_PATH, 34)
    f_cap = load_font(FONT_BOLD_PATH, 28)

    def draw_header(bg: Image.Image, kicker: str, head: str, sub: str) -> None:
        d = ImageDraw.Draw(bg)
        d.text((W // 2, 130), kicker, font=f_kicker, fill=(230, 194, 96, 235), anchor="mm")
        # Gold separator bar
        d.rounded_rectangle([W // 2 - 48, 168, W // 2 + 48, 174], radius=3, fill=(230, 194, 96, 210))
        d.multiline_text((W // 2, 290), head, font=f_head, fill=(255, 248, 232, 255), anchor="mm", align="center", spacing=14)
        d.multiline_text((W // 2, 470), sub, font=f_sub, fill=(224, 214, 206, 220), anchor="mm", align="center", spacing=12)

    # Card 1: Hero Classic Gold
    bg1 = make_luxury_bg(W, H)
    draw_header(bg1, *copy[0][1:])
    hero = make_circular_watch_cutout(screens["gold"], 820)
    bg1.alpha_composite(hero, ((W - hero.width) // 2, 660))
    # Subtle footer badge
    d1 = ImageDraw.Draw(bg1)
    foot1 = "Watch Face Format v2 · 12h / 24h"
    d1.text((W // 2, 1785), foot1, font=f_cap, fill=(230, 194, 96, 190), anchor="mm")
    bg1.convert("RGB").save(out_dir / copy[0][0], "PNG", optimize=True)

    # Card 2: Spin Action
    bg2 = make_luxury_bg(W, H)
    draw_header(bg2, *copy[1][1:])
    spin_cut = make_circular_watch_cutout(screens["spin"], 820)
    bg2.alpha_composite(spin_cut, ((W - spin_cut.width) // 2, 660))
    d2 = ImageDraw.Draw(bg2)
    foot2 = "4 Spin Variations · Toggle Wake & Minute Spin" if lang == "en" else "4 Spin-Varianten · Wake- & Minuten-Spin abschaltbar"
    d2.text((W // 2, 1785), foot2, font=f_cap, fill=(230, 194, 96, 190), anchor="mm")
    bg2.convert("RGB").save(out_dir / copy[1][0], "PNG", optimize=True)

    # Card 3: 4 Themes 2x2 Grid
    bg3 = make_luxury_bg(W, H)
    draw_header(bg3, *copy[2][1:])
    theme_grid = [
        ("gold", "Klassik Gold" if lang == "de" else "Classic Gold", 285, 865),
        ("ruby", "Karmesin Rubin" if lang == "de" else "Crimson Ruby", 795, 865),
        ("emerald", "Smaragd Club" if lang == "de" else "Emerald Club", 285, 1415),
        ("platinum", "Mitternacht Platin" if lang == "de" else "Midnight Platinum", 795, 1415),
    ]
    d3 = ImageDraw.Draw(bg3)
    for tkey, label, cx, cy in theme_grid:
        cut = make_circular_watch_cutout(screens[tkey], 410)
        bg3.alpha_composite(cut, (cx - cut.width // 2, cy - cut.height // 2))
        d3 = ImageDraw.Draw(bg3)
        d3.text((cx, cy + 252), label, font=f_cap, fill=(255, 244, 220, 235), anchor="mm")
    bg3.convert("RGB").save(out_dir / copy[2][0], "PNG", optimize=True)

    # Card 4: Steps/Battery + AOD Showcase
    bg4 = make_luxury_bg(W, H)
    draw_header(bg4, *copy[3][1:])
    act_cut = make_circular_watch_cutout(screens["ruby"], 510)
    aod_cut = make_circular_watch_cutout(screens["aod"], 510)
    bg4.alpha_composite(act_cut, (310 - act_cut.width // 2, 910 - act_cut.height // 2))
    bg4.alpha_composite(aod_cut, (765 - aod_cut.width // 2, 1390 - aod_cut.height // 2))
    d4 = ImageDraw.Draw(bg4)
    lbl_act = "AKTIV · LADE-ANZEIGE" if lang == "de" else "ACTIVE · CHARGING"
    lbl_aod = "ALWAYS-ON DISPLAY (AOD)"
    d4.text((310, 1222), lbl_act, font=f_cap, fill=(255, 244, 220, 225), anchor="mm")
    d4.text((765, 1702), lbl_aod, font=f_cap, fill=(230, 194, 96, 225), anchor="mm")
    bg4.convert("RGB").save(out_dir / copy[3][0], "PNG", optimize=True)


def main() -> None:
    WEAR_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Generating Play Store assets into {STORE_DIR} ...")

    # Render mid-spin frame (frame 16: Reel 1 locked on H1, Reels 2-4 spinning with 7s/cherries/clovers!)
    mid_spin_frame = extract_webp_frame(DRAWABLE_DIR / "spin_jackpot_gold.webp", 16)

    # 1. 6 Wear OS 1:1 Screenshots (450x450, 24-bit RGB, pure black corners, no frame, no extra text)
    screens = {
        "gold": render_watch_screen("gold", time_str="10:09", date_str="DO 3. DEZ", steps=7420, battery=84),
        "spin": render_watch_screen("gold", time_str="10:09", date_str="DO 3. DEZ", steps=7420, battery=84, overlay_img=mid_spin_frame),
        "ruby": render_watch_screen("ruby", time_str="20:26", date_str="FR 4. DEZ", steps=9150, battery=92, charging=True),
        "emerald": render_watch_screen("emerald", time_str="14:45", date_str="SA 5. DEZ", steps=6280, battery=68),
        "platinum": render_watch_screen("platinum", time_str="08:30", date_str="SO 6. DEZ", steps=4120, battery=18),
        "aod": render_watch_screen("gold", time_str="10:09", date_str="DO 3. DEZ", steps=7420, battery=84, ambient=True),
    }

    wear_files = [
        ("wear_01_classic_gold.png", screens["gold"]),
        ("wear_02_spin_action.png", screens["spin"]),
        ("wear_03_crimson_ruby.png", screens["ruby"]),
        ("wear_04_emerald_club.png", screens["emerald"]),
        ("wear_05_midnight_platinum.png", screens["platinum"]),
        ("wear_06_always_on_aod.png", screens["aod"]),
    ]
    for fname, im in wear_files:
        im.save(WEAR_DIR / fname, "PNG", optimize=True)
        print(f"  ✓ wear-os/{fname} ({im.size[0]}x{im.size[1]}, {im.mode})")

    # 2. App Icon (512x512, 32-bit PNG)
    generate_app_icon_512()
    print("  ✓ app_icon_512x512.png (512x512, RGBA)")

    # 3. Feature Graphic (1024x500, 24-bit RGB PNG)
    generate_feature_graphic(screens["gold"], screens["spin"])
    print("  ✓ feature_graphic_1024x500.png (1024x500, RGB)")

    # 4. Phone Showcase Cards (1080x1920, 9:16, 24-bit RGB PNG) — German & English
    generate_phone_cards(PHONE_DE_DIR, screens, "de")
    print("  ✓ phone-de/01..04 (1080x1920, RGB)")
    generate_phone_cards(PHONE_EN_DIR, screens, "en")
    print("  ✓ phone-en/01..04 (1080x1920, RGB)")


if __name__ == "__main__":
    main()
