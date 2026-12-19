"""Export the desktop icons from HiFine.svg using the project dependencies."""

from pathlib import Path

from PIL import Image
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer


def main():
    packaging = Path(__file__).resolve().parent
    svg = QSvgRenderer(str(packaging / "HiFine.svg"))
    if not svg.isValid():
        raise ValueError("Invalid HiFine.svg")

    def render(width):
        # Width of the white tile in a 1024px icon. The SVG tile including its stroke spans 482 of 512 units.
        side = 2 * width * 512 / 482
        inset = (2048 - side) / 2
        canvas = QImage(2048, 2048, QImage.Format.Format_RGBA8888)
        canvas.fill(Qt.GlobalColor.transparent)
        with QPainter(canvas) as painter:
            svg.render(painter, QRectF(inset, inset, side, side))
        return Image.frombytes("RGBA", (2048, 2048), canvas.bits())

    assets = packaging.parent / "src/hifine/assets"
    mac = render(824)
    mac.save(packaging / "macos/HiFine.icns")
    mac.resize((512, 512), Image.Resampling.LANCZOS).save(assets / "HiFine-macOS.png")

    icon = render(896)
    icon.save(packaging / "HiFine.ico", sizes=[(s, s) for s in (16, 20, 24, 32, 40, 48, 64, 96, 128, 256)])
    icon.resize((256, 256), Image.Resampling.LANCZOS).save(assets / "HiFine.png")


if __name__ == "__main__":
    main()
