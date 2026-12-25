"""Turns a page from results/ into a moving picture, for example for a README.

python scripts/make_gif.py results/walk_jump_tired.html results/walk_jump_tired.gif [width of one figure]
"""
import json
import math
import re
import sys

from PIL import Image, ImageDraw

page, out = sys.argv[1:3]
WIDE = int(sys.argv[3]) if len(sys.argv) > 3 else 640
HIGH, FPS, YAW, FINE = round(WIDE * 0.8), 15, 0.7, 2  # Drawn twice as large, so that lines are smooth
clips = json.loads(re.search(r"const data=(.*), views=", open(page, encoding="utf-8").read()).group(1))["clips"]
size = WIDE * FINE / 900
sin, cos = math.sin(YAW), math.cos(YAW)


def panel(clip, second):
    joints = clip["joints"]
    pose = joints[int(second * 30) % len(joints)]
    hip = pose[0]
    image = Image.new("RGB", (WIDE * FINE, HIGH * FINE), "#1f242a")
    draw = ImageDraw.Draw(image)

    def at(x, y, z):
        x, z = x - hip[0], z - hip[2]
        across, near = x * cos - z * sin, x * sin + z * cos
        scale = 5 / (5 - near) * 245 * size
        return WIDE * FINE / 2 + across * scale, HIGH * FINE * 0.88 - (y - 0.12 * near) * scale

    for i in range(-4, 5):
        x, z = round(hip[0] * 2) / 2 + i / 2, round(hip[2] * 2) / 2 + i / 2
        draw.line([at(x, 0, hip[2] - 2), at(x, 0, hip[2] + 2)], fill="#39414a", width=FINE)
        draw.line([at(hip[0] - 2, 0, z), at(hip[0] + 2, 0, z)], fill="#39414a", width=FINE)
    color = "#8fb7c9" if clip["title"].startswith("NVIDIA") else "#f0a24b"
    for i, parent in enumerate(clip["parents"]):
        if parent >= 0:
            thick = max(round((3 if math.dist(pose[i], pose[parent]) < 0.07 else 12) * size), 2)
            a, b = at(*pose[parent]), at(*pose[i])
            draw.line([a, b], fill=color, width=thick)
            for x, y in (a, b):
                draw.ellipse([x - thick / 2, y - thick / 2, x + thick / 2, y + thick / 2], fill=color)
    return image.resize((WIDE, HIGH), Image.LANCZOS)


frames = []
for k in range(round(max(len(c["joints"]) for c in clips) / 30 * FPS)):
    sheet = Image.new("RGB", (WIDE * len(clips) + 6 * (len(clips) - 1), HIGH), "#16191d")
    for i, clip in enumerate(clips):
        sheet.paste(panel(clip, k / FPS), (i * (WIDE + 6), 0))
    frames.append(sheet)
palette = frames[len(frames) // 2].quantize(32, dither=Image.Dither.NONE)
frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
frames[0].save(out, save_all=True, append_images=frames[1:], duration=round(1000 / FPS), loop=0, optimize=True)
print(out, frames[0].size, len(frames), "pictures")
