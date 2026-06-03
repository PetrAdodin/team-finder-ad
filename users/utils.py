from io import BytesIO
import random

from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont

AVATAR_SIZE = 200
AVATAR_FONT_SIZE = 120
AVATAR_VERTICAL_OFFSET = 10
AVATAR_BACKGROUND_COLORS = (
    "#D7E8FA",
    "#E4F3D8",
    "#F8E6D2",
    "#EADCF8",
    "#D9F0EF",
)
AVATAR_TEXT_COLOR = "#2F3A4A"
AVATAR_FORMAT = "PNG"
AVATAR_FONT_NAME = "arial.ttf"


def generate_default_avatar(user):
    image = Image.new(
        "RGB",
        (AVATAR_SIZE, AVATAR_SIZE),
        color=random.choice(AVATAR_BACKGROUND_COLORS),
    )
    draw = ImageDraw.Draw(image)
    letter = (user.name[:1] or user.email[:1] or "?").upper()

    try:
        font = ImageFont.truetype(AVATAR_FONT_NAME, AVATAR_FONT_SIZE)
    except OSError:
        font = ImageFont.load_default()

    bbox = draw.textbbox((0, 0), letter, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    position = (
        (AVATAR_SIZE - text_width) / 2,
        (AVATAR_SIZE - text_height) / 2 - AVATAR_VERTICAL_OFFSET,
    )

    draw.text(
        position,
        letter,
        fill=AVATAR_TEXT_COLOR,
        font=font,
    )

    buffer = BytesIO()
    image.save(buffer, format=AVATAR_FORMAT)

    return ContentFile(buffer.getvalue())
