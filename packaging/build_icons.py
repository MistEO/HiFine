"""Export the desktop icons from HiFine.svg using the project dependencies."""

from pathlib import Path

from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer


def main():
    packaging = Path(__file__).resolve().parent
    svg = QSvgRenderer(str(packaging / "HiFine.svg"))
    if not svg.isValid():
        raise ValueError("Invalid HiFine.svg")
    canvas = QImage(2048, 2048, QImage.Format.Format_RGBA8888)
    canvas.fill(Qt.GlobalColor.transparent)
    with QPainter(canvas) as painter:
        svg.render(painter)
    icon = Image.frombytes("RGBA", (2048, 2048), canvas.bits())
    icon.save(packaging / "macos/HiFine.icns")
    icon.save(packaging / "HiFine.ico", sizes=[(s, s) for s in (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)])
    icon.resize((256, 256), Image.Resampling.LANCZOS).save(packaging.parent / "src/hifine/assets/HiFine.png")


if __name__ == "__main__":
    main()
