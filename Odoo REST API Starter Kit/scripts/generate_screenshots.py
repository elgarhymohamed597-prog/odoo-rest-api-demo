# -*- coding: utf-8 -*-
"""Generate README screenshots (Postman-style + Odoo backend mockups)."""

from __future__ import annotations

import os

from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.dirname(__file__)), "screenshots")

COLORS = {
    "bg": (30, 30, 30),
    "sidebar": (37, 37, 38),
    "header": (45, 45, 48),
    "border": (60, 60, 60),
    "text": (212, 212, 212),
    "key": (156, 220, 254),
    "string": (206, 145, 120),
    "number": (181, 206, 168),
    "bool": (86, 156, 214),
    "punct": (212, 212, 212),
    "method_post": (255, 193, 7),
    "method_get": (63, 185, 80),
    "white": (255, 255, 255),
    "muted": (140, 140, 140),
    "tab": (0, 122, 204),
    "status_ok": (63, 185, 80),
}


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\consolab.ttf" if bold else r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\CascadiaMono.ttf",
        r"C:\Windows\Fonts\cour.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _ui_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_postman_window(
    title: str,
    method: str,
    url: str,
    status: str,
    json_lines: list,
    method_color: tuple,
    out_path: str,
    width: int = 1100,
    height: int = 720,
) -> None:
    img = Image.new("RGB", (width, height), COLORS["bg"])
    d = ImageDraw.Draw(img)
    f_title = _ui_font(14)
    f_mono = _font(15)
    f_mono_sm = _font(13)
    f_mono_b = _font(16, bold=True)
    f_ui = _ui_font(13)
    f_ui_b = _ui_font(14, bold=True)

    d.rectangle([0, 0, width, 36], fill=COLORS["header"])
    for i, color in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([12 + i * 18, 10, 24 + i * 18, 22], fill=color)
    d.text((80, 9), title, fill=COLORS["text"], font=f_title)

    d.rectangle([0, 36, 48, height], fill=COLORS["sidebar"])

    y = 48
    d.rounded_rectangle([60, y, width - 20, y + 44], radius=6, fill=(45, 45, 48), outline=COLORS["border"])
    d.text((76, y + 12), method, fill=method_color, font=f_mono_b)
    method_w = d.textlength(method, font=f_mono_b)
    d.text((76 + method_w + 16, y + 13), url, fill=COLORS["text"], font=f_mono_sm)
    d.rounded_rectangle([width - 110, y + 8, width - 32, y + 36], radius=4, fill=(255, 108, 55))
    d.text((width - 95, y + 13), "Send", fill=COLORS["white"], font=f_ui_b)

    y = 108
    for i, tab in enumerate(["Body", "Cookies", "Headers", "Test Results"]):
        x = 70 + i * 110
        color = COLORS["white"] if i == 0 else COLORS["muted"]
        d.text((x, y), tab, fill=color, font=f_ui)
        if i == 0:
            d.rectangle([x, y + 22, x + 40, y + 24], fill=COLORS["tab"])

    y = 145
    d.text((70, y), f"{status}  ·  42 ms  ·  1.2 KB", fill=COLORS["status_ok"], font=f_mono_sm)

    y = 175
    d.rounded_rectangle([60, y, width - 20, height - 20], radius=6, fill=(24, 24, 24), outline=COLORS["border"])
    line_h = 22
    x0 = 80
    yy = y + 16
    for line in json_lines:
        xx = x0
        for text, color in line:
            d.text((xx, yy), text, fill=color, font=f_mono)
            xx += d.textlength(text, font=f_mono)
        yy += line_h

    img.save(out_path, "PNG", optimize=True)
    print("Wrote", out_path)


def draw_backend_tokens(out_path: str) -> None:
    width, height = 1200, 700
    img = Image.new("RGB", (width, height), (243, 243, 243))
    d = ImageDraw.Draw(img)
    f = _ui_font(13)
    fb = _ui_font(14, bold=True)
    fs = _ui_font(12)
    fh = _ui_font(18, bold=True)
    fm = _font(12)

    d.rectangle([0, 0, width, 46], fill=(113, 75, 103))
    d.text((16, 12), "odoo", fill=(255, 255, 255), font=fh)
    d.text((90, 14), "Settings", fill=(255, 230, 240), font=fb)
    d.text((width - 180, 14), "Administrator", fill=(255, 255, 255), font=f)

    d.rectangle([0, 46, 220, height], fill=(255, 255, 255))
    d.line([220, 46, 220, height], fill=(220, 220, 220))
    menu_items = [
        ("Technical", False),
        ("  REST API Starter", False),
        ("    API Tokens", True),
        ("  Sequences", False),
        ("  User Interface", False),
        ("  Database Structure", False),
    ]
    yy = 70
    for label, active in menu_items:
        if active:
            d.rectangle([8, yy - 4, 212, yy + 22], fill=(247, 236, 243))
            color = (113, 75, 103)
        elif not label.startswith("  "):
            color = (40, 40, 40)
        else:
            color = (80, 80, 80)
        d.text((16, yy), label, fill=color, font=fs if label.startswith("  ") else fb)
        yy += 28

    d.rectangle([220, 46, width, 100], fill=(255, 255, 255))
    d.line([220, 100, width, 100], fill=(220, 220, 220))
    d.text((240, 60), "API Tokens", fill=(40, 40, 40), font=fh)
    d.rounded_rectangle([width - 160, 56, width - 40, 88], radius=4, fill=(113, 75, 103))
    d.text((width - 140, 62), "New", fill=(255, 255, 255), font=fb)

    d.rounded_rectangle([240, 116, 520, 144], radius=4, fill=(255, 255, 255), outline=(200, 200, 200))
    d.text((252, 122), "Search...", fill=(160, 160, 160), font=f)

    headers = ["Name", "User", "Token", "Last Used", "Active", "Created"]
    cols = [240, 420, 560, 820, 980, 1080]
    d.rectangle([240, 160, width - 30, 196], fill=(248, 248, 248))
    for i, header in enumerate(headers):
        d.text((cols[i], 170), header, fill=(100, 100, 100), font=fb)

    rows = [
        ("API Token — admin", "Administrator", "a3f8c2e9…3a7c", "2026-07-13 09:41", "Yes", "2026-07-12"),
        ("Mobile App — Admin", "Administrator", "b1c4d7e0…9f2a", "2026-07-13 08:15", "Yes", "2026-07-11"),
        ("Storefront Integration", "API User", "e9a1b2c3…7d4e", "2026-07-12 19:02", "Yes", "2026-07-10"),
        ("Archived Client Token", "API Client", "f0e1d2c3…8a9b", "2026-07-01 11:20", "No", "2026-06-28"),
    ]
    yy = 196
    for ri, row in enumerate(rows):
        bg = (255, 255, 255) if ri % 2 == 0 else (250, 250, 250)
        d.rectangle([240, yy, width - 30, yy + 44], fill=bg)
        d.line([240, yy + 44, width - 30, yy + 44], fill=(230, 230, 230))
        for i, val in enumerate(row):
            color = (40, 40, 40)
            if i == 4:
                color = (40, 167, 69) if val == "Yes" else (180, 40, 40)
            d.text((cols[i], yy + 12), val, fill=color, font=f if i != 2 else fm)
        yy += 44

    d.text(
        (240, height - 36),
        "Settings  ›  Technical  ›  REST API Starter  ›  API Tokens",
        fill=(120, 120, 120),
        font=fs,
    )
    img.save(out_path, "PNG", optimize=True)
    print("Wrote", out_path)


def main() -> None:
    os.makedirs(OUT, exist_ok=True)
    k, s, n, b, p = (
        COLORS["key"],
        COLORS["string"],
        COLORS["number"],
        COLORS["bool"],
        COLORS["punct"],
    )

    login_lines = [
        [("{", p)],
        [('  "success": ', k), ("true", b), (",", p)],
        [('  "data": ', k), ("{", p)],
        [('    "token": ', k), ('"a3f8c2e91b7d4e6f0a1c5d8e2b9f3a7c..."', s), (",", p)],
        [('    "token_type": ', k), ('"Bearer"', s), (",", p)],
        [('    "user": ', k), ("{", p)],
        [('      "id": ', k), ("2", n), (",", p)],
        [('      "name": ', k), ('"Administrator"', s), (",", p)],
        [('      "login": ', k), ('"admin"', s)],
        [("    }", p)],
        [("  }", p)],
        [("}", p)],
    ]
    draw_postman_window(
        "Postman — Odoo REST API Starter Kit",
        "POST",
        "http://localhost:8069/api/v1/auth/login",
        "200 OK",
        login_lines,
        COLORS["method_post"],
        os.path.join(OUT, "01_login.png"),
    )

    products_lines = [
        [("{", p)],
        [('  "success": ', k), ("true", b), (",", p)],
        [('  "data": ', k), ("[", p)],
        [("    {", p)],
        [('      "id": ', k), ("18", n), (",", p)],
        [('      "name": ', k), ('"Customizable Desk"', s), (",", p)],
        [('      "list_price": ', k), ("750.0", n), (",", p)],
        [('      "default_code": ', k), ('"DESK001"', s), (",", p)],
        [('      "type": ', k), ('"consu"', s)],
        [("    },", p)],
        [("    {", p)],
        [('      "id": ', k), ("25", n), (",", p)],
        [('      "name": ', k), ('"Office Chair"', s), (",", p)],
        [('      "list_price": ', k), ("235.0", n), (",", p)],
        [('      "default_code": ', k), ('"CHAIR01"', s), (",", p)],
        [('      "type": ', k), ('"consu"', s)],
        [("    }", p)],
        [("  ]", p)],
        [("}", p)],
    ]
    draw_postman_window(
        "Postman — Odoo REST API Starter Kit",
        "GET",
        "http://localhost:8069/api/v1/products",
        "200 OK",
        products_lines,
        COLORS["method_get"],
        os.path.join(OUT, "02_products.png"),
        height=760,
    )

    orders_lines = [
        [("{", p)],
        [('  "success": ', k), ("true", b), (",", p)],
        [('  "data": ', k), ("[", p)],
        [("    {", p)],
        [('      "id": ', k), ("12", n), (",", p)],
        [('      "name": ', k), ('"S00012"', s), (",", p)],
        [('      "partner_id": ', k), ("7", n), (",", p)],
        [('      "partner_name": ', k), ('"Azure Interior"', s), (",", p)],
        [('      "state": ', k), ('"sale"', s), (",", p)],
        [('      "amount_total": ', k), ("1940.0", n), (",", p)],
        [('      "date_order": ', k), ('"2026-07-12 10:24:00"', s)],
        [("    },", p)],
        [("    {", p)],
        [('      "id": ', k), ("15", n), (",", p)],
        [('      "name": ', k), ('"S00015"', s), (",", p)],
        [('      "partner_id": ', k), ("9", n), (",", p)],
        [('      "partner_name": ', k), ('"Deco Addict"', s), (",", p)],
        [('      "state": ', k), ('"draft"', s), (",", p)],
        [('      "amount_total": ', k), ("470.0", n), (",", p)],
        [('      "date_order": ', k), ('"2026-07-13 08:01:00"', s)],
        [("    }", p)],
        [("  ]", p)],
        [("}", p)],
    ]
    draw_postman_window(
        "Postman — Odoo REST API Starter Kit",
        "GET",
        "http://localhost:8069/api/v1/orders",
        "200 OK",
        orders_lines,
        COLORS["method_get"],
        os.path.join(OUT, "04_orders.png"),
        height=780,
    )

    draw_backend_tokens(os.path.join(OUT, "03_token_backend.png"))
    print("DONE")


if __name__ == "__main__":
    main()
