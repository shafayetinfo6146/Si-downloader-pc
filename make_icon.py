"""Writes the program's icon file for the build."""
from PIL import Image, ImageDraw

image = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
d = ImageDraw.Draw(image)
d.rounded_rectangle((8, 8, 248, 248), 56, fill="#7c3aed")
d.rectangle((108, 48, 148, 138), fill="white")
d.polygon([(64, 118), (192, 118), (128, 184)], fill="white")
d.rounded_rectangle((60, 196, 196, 220), 10, fill="white")
image.save("icon.ico", sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])
image.save("icon.png")
