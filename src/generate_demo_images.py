from pathlib import Path
from PIL import Image, ImageDraw
import random

PROJECT_ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = PROJECT_ROOT / "data" / "sample_images"


def make_low(path: Path):
    img = Image.new("RGB", (900, 540), (148, 190, 128))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 340, 900, 540], fill=(160, 205, 120))
    d.rectangle([80, 250, 820, 350], fill=(205, 210, 170))
    for _ in range(25):
        x = random.randint(0, 880); y = random.randint(30, 300)
        d.ellipse([x, y, x+25, y+25], fill=(80, 145, 70))
    img.save(path)


def make_medium(path: Path):
    img = Image.new("RGB", (900, 540), (170, 180, 185))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 380, 900, 540], fill=(70, 110, 155))
    d.rectangle([0, 260, 900, 350], fill=(110, 110, 110))
    for x in range(60, 900, 150):
        d.rectangle([x, 120, x+80, 330], fill=(130, 135, 140))
    for x in range(20, 900, 90):
        d.rectangle([x, 290, x+45, 315], fill=(45, 45, 55))
    img.save(path)


def make_high(path: Path):
    img = Image.new("RGB", (900, 540), (150, 160, 170))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 360, 900, 540], fill=(60, 95, 145))
    for x in range(0, 900, 70):
        h = random.randint(180, 390)
        d.rectangle([x+5, 360-h, x+62, 360], fill=(105, 110, 120))
        for wy in range(370-h, 350, 28):
            d.line([x+10, wy, x+58, wy], fill=(190, 195, 190), width=1)
    d.line([0, 410, 900, 300], fill=(85, 85, 85), width=18)
    d.line([0, 450, 900, 330], fill=(120, 120, 120), width=10)
    img.save(path)


def main():
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    for i in range(1, 4):
        make_low(IMG_DIR / f"low_open_field_{i}.jpg")
        make_medium(IMG_DIR / f"medium_road_water_{i}.jpg")
        make_high(IMG_DIR / f"high_dense_city_water_{i}.jpg")
    print(f"Sample images generated: {IMG_DIR}")


if __name__ == "__main__":
    main()
