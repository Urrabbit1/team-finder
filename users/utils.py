import random
from io import BytesIO

from PIL import Image, ImageDraw, ImageFont
from django.core.files.base import ContentFile

AVATAR_COLORS = [
    (239, 83, 80), (171, 71, 188), (126, 87, 194),
    (92, 107, 192), (41, 182, 246), (38, 166, 154),
    (102, 187, 106), (255, 167, 38), (255, 112, 67),
]
AVATAR_SIZE = 200
LETTER_COLOR = (255, 255, 255)


def generate_avatar(instance):
    """
    Генерирует аватар для пользователя:
    - фон: случайный цвет из AVATAR_COLORS,
    - в центре – первая буква имени (заглавная).
    """
    bg_color = random.choice(AVATAR_COLORS)

    img = Image.new("RGB", (AVATAR_SIZE, AVATAR_SIZE), color=bg_color)
    draw = ImageDraw.Draw(img)

    letter = instance.name[0].upper() if instance.name else "U"
    font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), letter, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    x = (AVATAR_SIZE - w) / 2
    y = (AVATAR_SIZE - h) / 2
    draw.text((x, y), letter, fill=LETTER_COLOR, font=font)

    buffer = BytesIO()
    img.save(buffer, format="PNG")

    filename = f'avatar_{instance.email.split("@")[0]}.png'
    instance.avatar.save(filename, ContentFile(buffer.getvalue()), save=False)
