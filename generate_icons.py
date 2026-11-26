"""Генератор иконок экспертиз и иконки приложения через Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ICONS_DIR = Path(__file__).parent / "icons"
ICONS_DIR.mkdir(exist_ok=True)

# (имя файла, буква, цвет фона)
ICONS = [
    ("handwriting.png", "П", "#4A90D9"),   # Почерковедческая
    ("ballistics.png",  "Б", "#D9534F"),   # Баллистическая
    ("dna.png",         "Д", "#5CB85C"),   # ДНК
    ("trace.png",       "Т", "#F0AD4E"),   # Трасологическая
    ("medical.png",     "М", "#9B59B6"),   # Судебно-медицинская
    ("psychiatry.png",  "П", "#1ABC9C"),   # Психиатрическая
    ("finance.png",     "Ф", "#E67E22"),   # Финансово-экономическая
    ("computer.png",    "К", "#34495E"),   # Компьютерно-техническая
]

SIZE = 64


def get_font(size: int):
    """Пытается загрузить шрифт с кириллицей, иначе — дефолтный."""
    for name in ("arial.ttf", "DejaVuSans.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_icon(letter: str, color: str, path: Path):
    """Рисует квадрат с буквой по центру и сохраняет в PNG."""
    img = Image.new("RGBA", (SIZE, SIZE), color)
    draw = ImageDraw.Draw(img)
    font = get_font(int(SIZE * 0.55))
    # Центрируем букву
    bbox = draw.textbbox((0, 0), letter, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    x = (SIZE - w) / 2 - bbox[0]
    y = (SIZE - h) / 2 - bbox[1]
    draw.text((x, y), letter, fill="white", font=font)
    img.save(path)


def make_app_icon(path: Path):
    """Иконка приложения: синий квадрат с буквой «Р» (Реестр)."""
    make_icon("Р", "#2C3E50", path)


def main():
    """Генерирует все иконки."""
    for filename, letter, color in ICONS:
        make_icon(letter, color, ICONS_DIR / filename)
        print(f"Создано: {filename}")
    make_app_icon(ICONS_DIR / "app.png")
    print("Создано: app.png")
    print(f"\nГотово. Иконки в: {ICONS_DIR}")


if __name__ == "__main__":
    main()