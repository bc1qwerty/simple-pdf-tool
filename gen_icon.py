"""Generate app icon: simple PDF document with red accent."""
from PIL import Image, ImageDraw, ImageFont
import os

SIZE = 256
img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Document body (rounded rect)
doc_x, doc_y = 40, 20
doc_w, doc_h = 176, 220
draw.rounded_rectangle([doc_x, doc_y, doc_x + doc_w, doc_y + doc_h],
                        radius=16, fill="#1e1e2e", outline="#3b5998", width=3)

# Folded corner
fold = 45
fx, fy = doc_x + doc_w - fold, doc_y
draw.polygon([(fx, fy), (doc_x + doc_w, fy + fold), (fx, fy + fold)],
             fill="#252540", outline="#3b5998", width=2)

# "PDF" text
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 52)
except OSError:
    font = ImageFont.load_default()

bbox = draw.textbbox((0, 0), "PDF", font=font)
tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
tx = doc_x + (doc_w - tw) // 2
ty = doc_y + 55
draw.text((tx, ty), "PDF", fill="#e94560", font=font)

# Lines (representing text)
line_y = ty + th + 30
for i in range(3):
    lw = 110 if i < 2 else 70
    lx = doc_x + (doc_w - lw) // 2
    ly = line_y + i * 22
    draw.rounded_rectangle([lx, ly, lx + lw, ly + 8], radius=4, fill="#3b5998")

out_dir = os.path.dirname(os.path.abspath(__file__))

# Save as .ico (multiple sizes) and .png
icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
img.save(os.path.join(out_dir, "icon.ico"), format="ICO",
         sizes=icon_sizes)
img.save(os.path.join(out_dir, "icon.png"), format="PNG")
print("Generated icon.ico and icon.png")
