"""
Generates high-resolution AppIcon for MarketSentinel.app
"""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def create_app_icon():
    size = 1024
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Rounded rectangle background
    corner_radius = 220
    rect = [40, 40, size - 40, size - 40]
    draw.rounded_rectangle(rect, radius=corner_radius, fill=(15, 23, 42, 255), outline=(56, 189, 248, 200), width=16)

    # Inner glow / gradient plate
    inner_rect = [70, 70, size - 70, size - 70]
    draw.rounded_rectangle(inner_rect, radius=corner_radius - 20, fill=(26, 34, 56, 255))

    # Draw grid lines (Financial chart look)
    for y in range(200, 800, 120):
        draw.line([(120, y), (size - 120, y)], fill=(40, 53, 85, 180), width=4)

    # Bullish Trend Line (Glowing Cyan to Emerald)
    trend_points = [
        (150, 720),
        (280, 640),
        (380, 680),
        (520, 500),
        (650, 540),
        (780, 320),
        (880, 240)
    ]
    # Draw glow underneath
    for offset in range(12, 0, -2):
        draw.line(trend_points, fill=(56, 189, 248, int(30 * (12 - offset) / 12)), width=18 + offset * 2)
    # Main trend line
    draw.line(trend_points, fill=(52, 211, 153, 255), width=20)

    # Dots at key nodes
    for pt in trend_points:
        draw.ellipse([pt[0] - 16, pt[1] - 16, pt[0] + 16, pt[1] + 16], fill=(56, 189, 248, 255), outline=(255, 255, 255, 255), width=6)

    # Draw Bull/Shield Badge
    # Top badge
    draw.rounded_rectangle([380, 110, 644, 210], radius=50, fill=(30, 58, 138, 255), outline=(56, 189, 248, 255), width=6)

    # Draw Text "SENTINEL"
    # Fallback to simple shapes or text
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 60)
        draw.text((512, 160), "SENTINEL", fill=(255, 255, 255, 255), font=font, anchor="mm")
        font_sub = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 46)
        draw.text((512, 850), "BSE • NSE • NASDAQ", fill=(148, 163, 184, 255), font=font_sub, anchor="mm")
    except Exception:
        pass

    out_dir = Path("/Users/deepu/Documents/myprojects/market_sentinel/static")
    out_dir.mkdir(parents=True, exist_ok=True)
    img.save(out_dir / "app_icon.png")
    print(f"Icon generated at {out_dir / 'app_icon.png'}")
    return img

if __name__ == "__main__":
    create_app_icon()
