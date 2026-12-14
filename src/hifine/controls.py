"""Small native controls used in HiFine's desktop viewer."""

from math import ceil

from PIL import Image
from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QIcon, QImage, QPainter, QPainterPath, QPen, QPixmap, QPolygonF, QTextOption
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QScrollArea, QSizePolicy,
    QTextEdit, QToolButton, QVBoxLayout, QWidget,
)

from .appearance import colors, text_size


def glyph(name, color=None, *, checkable=False):
    """Render the toolbar's 24-unit line icons at a high-DPI resolution."""
    c = colors()
    icon = QIcon()
    variants = [(QIcon.Mode.Normal, QIcon.State.Off, color or c.text),
                (QIcon.Mode.Disabled, QIcon.State.Off, c.muted)]
    if checkable:
        variants.append((QIcon.Mode.Normal, QIcon.State.On, c.star if name == "star" else c.accent))
    for mode, state, ink in variants:
        pix = QPixmap(72, 72)
        pix.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.scale(3, 3)
        pen = QPen(QColor(ink), 1.8, Qt.PenStyle.SolidLine,
                   Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)

        def line(*coords):
            painter.drawPolyline(QPolygonF([QPointF(x, y) for x, y in coords]))

        if name == "copy":
            painter.drawRoundedRect(QRectF(8, 8, 13, 13), 2, 2)
            line((5, 16), (4, 16), (3, 15), (3, 5), (5, 3), (15, 3), (16, 4), (16, 5))
        elif name == "close":
            line((5, 5), (19, 19))
            line((5, 19), (19, 5))
        elif name == "reveal":
            line((2, 9), (2, 6), (4, 4), (9, 4), (11, 6.5), (20, 6.5),
                 (22, 8.5), (22, 18), (20, 20), (4, 20), (2, 18), (2, 9), (21, 9))
        elif name == "history":
            painter.drawArc(QRectF(3, 3, 18, 18), 160 * 16, -310 * 16)
            line((3, 4), (3, 9), (8, 9))
            line((12, 7), (12, 12), (15, 14))
        elif name == "keyboard":
            painter.drawRoundedRect(QRectF(2, 5, 20, 14), 2, 2)
            for y in (9, 12):
                for x in (6, 10, 14, 18):
                    painter.drawPoint(QPointF(x, y))
            line((8, 15), (16, 15))
        elif name == "sidebar":
            painter.drawRoundedRect(QRectF(2, 4, 20, 16), 3, 3)
            line((9, 5), (9, 19))
            for y in (8, 12, 16):
                line((5, y), (6, y))
        elif name == "info":
            painter.drawEllipse(QPointF(12, 12), 9.5, 9.5)
            line((11, 11), (12, 11), (12, 16))
            line((10.5, 16), (13.5, 16))
            painter.setBrush(QColor(ink))
            painter.drawEllipse(QPointF(12, 7.5), 0.45, 0.45)
        elif name in ("star", "star-filled"):
            if name == "star-filled" or state == QIcon.State.On:
                painter.setBrush(QColor(ink))
            painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in (
                (12, 2.5), (15, 8.7), (22, 9.7), (17, 14.6), (18.2, 21.5),
                (12, 18.2), (5.8, 21.5), (7, 14.6), (2, 9.7), (9, 8.7),
            )]))
        elif name == "filter":
            painter.drawEllipse(QPointF(12, 12), 9.5, 9.5)
            for y, left, right in ((8.5, 7, 17), (12, 8.5, 15.5), (15.5, 10, 14)):
                line((left, y), (right, y))
        elif name == "fullscreen":
            line((13, 4), (20, 4), (20, 11))
            line((4, 13), (4, 20), (11, 20))
            line((14, 10), (20, 4))
            line((4, 20), (10, 14))
        elif name == "settings":
            for y, knob in ((6, 9), (12, 16), (18, 9)):
                line((3, y), (knob - 2, y))
                painter.drawEllipse(QPointF(knob, y), 2, 2)
                line((knob + 2, y), (21, y))
        elif name == "left":
            line((14, 6), (8, 12), (14, 18))
        elif name == "right":
            line((10, 6), (16, 12), (10, 18))
        elif name == "play":
            line((7, 4), (19, 12), (7, 20), (7, 4))
        elif name == "pause":
            line((8, 5), (8, 19))
            line((16, 5), (16, 19))
        elif name in ("minus", "plus"):
            line((5, 12), (19, 12))
            if name == "plus":
                line((12, 5), (12, 19))
        elif name == "fit":
            line((7, 4), (3, 4), (3, 8))
            line((17, 4), (21, 4), (21, 8))
            line((3, 16), (3, 20), (7, 20))
            line((21, 16), (21, 20), (17, 20))
            painter.drawRoundedRect(QRectF(7, 8, 10, 8), 0.8, 0.8)
        elif name == "image":
            painter.drawRoundedRect(QRectF(3, 4, 18, 16), 2, 2)
            painter.drawEllipse(QPointF(8, 9), 1.3, 1.3)
            line((4, 17), (9, 13), (12, 15), (16, 10), (20, 15))
        painter.end()
        pix.setDevicePixelRatio(3)
        icon.addPixmap(pix, mode, state)
    return icon


class ToolButton(QToolButton):
    def __init__(self, name, title, callback=None, *, text="", checkable=False):
        super().__init__()
        self._key_hint = ""
        self.mouse_focus_target = None
        self.describe(title)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(checkable)
        self.setMinimumSize(34, 34)
        self.set_glyph(name)
        if text:
            self.setText(text)
            self.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon if name
                                    else Qt.ToolButtonStyle.ToolButtonTextOnly)
        if callback is not None:
            self.clicked.connect(callback)

    def set_glyph(self, name):
        self.glyph_name = name
        if name:
            self.setIcon(glyph(name, checkable=self.isCheckable()))
            edge = max(20, text_size())
            self.setIconSize(QSize(edge, edge))

    def describe(self, title, keys=None):
        if keys is not None:
            self._key_hint = keys
        self.setAccessibleName(title)
        self.setToolTip(f"{title}（{self._key_hint}）" if self._key_hint else title)

    def mousePressEvent(self, event):
        if self.mouse_focus_target is not None and event.button() == Qt.MouseButton.LeftButton:
            self.mouse_focus_target.setFocus(Qt.FocusReason.MouseFocusReason)
        super().mousePressEvent(event)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            if not event.isAutoRepeat():
                self.click()
            event.accept()
            return
        super().keyPressEvent(event)


class ElidedLabel(QLabel):
    def __init__(self, object_name):
        super().__init__()
        self.setObjectName(object_name)
        self.setTextFormat(Qt.TextFormat.PlainText)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self._full_text = ""

    @property
    def full_text(self):
        return self._full_text

    def set_full_text(self, text):
        self._full_text = text
        self._elide()

    def _elide(self):
        self.setText(self.fontMetrics().elidedText(
            self._full_text, Qt.TextElideMode.ElideMiddle, max(0, self.width())))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._elide()


class WrappedText(QTextEdit):
    """Read-only text that can wrap inside a long filename without changing it."""

    def __init__(self, alignment, *, selectable=False):
        super().__init__()
        self.setReadOnly(True)
        self.setAcceptDrops(False)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.viewport().setAutoFillBackground(False)
        self.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse if selectable
                                     else Qt.TextInteractionFlag.NoTextInteraction)
        self.setFocusPolicy(Qt.FocusPolicy.ClickFocus if selectable else Qt.FocusPolicy.NoFocus)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.document().setDocumentMargin(0)
        option = self.document().defaultTextOption()
        option.setAlignment(alignment)
        option.setWrapMode(QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        self.document().setDefaultTextOption(option)
        policy = QSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.textChanged.connect(self.updateGeometry)

    def minimumSizeHint(self):
        return QSize(0, self.fontMetrics().height())

    def sizeHint(self):
        return self.minimumSizeHint()

    def heightForWidth(self, width):
        # Layouts can probe several widths before assigning the on-screen geometry.
        document = self.document().clone()
        document.setTextWidth(max(1, width))
        return ceil(document.size().height())


class Toast(QFrame):
    """One floating notification above the viewer toolbar."""

    def __init__(self, parent, footer, icon, action):
        super().__init__(parent)
        self.setObjectName("toast")
        self._footer = footer
        self._timer = QTimer(self, singleShot=True)
        self._timer.timeout.connect(self.hide)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 16)
        layout.setSpacing(6)
        header = QHBoxLayout()
        header.setSpacing(8)
        logo = QLabel()
        logo.setPixmap(icon.pixmap(QSize(18, 18), self.devicePixelRatioF()))
        header.addWidget(logo)
        header.addWidget(QLabel("HiFine"), 1)
        close = ToolButton("close", "关闭通知", self.hide)
        close.setFixedSize(32, 32)
        close.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        header.addWidget(close)
        layout.addLayout(header)
        self.message = WrappedText(Qt.AlignmentFlag.AlignLeft, selectable=True)
        self.message.setObjectName("toastMessage")
        layout.addWidget(self.message)
        self._action = action
        action.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout.addWidget(action)
        self.hide()

    def notify(self, text, timeout=5000, *, show_action=False):
        self._timer.stop()
        self.message.setPlainText(text)
        self._action.setVisible(show_action)
        self.show()
        self.raise_()
        self.reposition()
        if timeout:
            self._timer.start(timeout)

    def reposition(self):
        width = 336
        height = min(self.layout().totalHeightForWidth(width), self.parentWidget().height() - 140)
        self.setGeometry(self.parentWidget().width() - width - 16,
                         self.parentWidget().height() - self._footer.height() - height - 16, width, height)


def divider(vertical=False):
    rule = QFrame()
    rule.setObjectName("divider")
    if vertical:
        rule.setFixedSize(1, 18)
    else:
        rule.setFixedHeight(1)
    return rule


def format_bytes(size):
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024


class Histogram(QWidget):
    """A small RGB preview sampled from the decoded frame, independent of zoom."""

    def __init__(self, image):
        super().__init__()
        self.setFixedHeight(80)
        self.setAccessibleName("RGB 直方图")
        self.setToolTip("RGB 直方图（采样）\n从左到右显示各颜色通道从暗到亮的像素分布。")
        # Bound the work even for camera originals. Ignore fully transparent pixels.
        size = image.size().boundedTo(QSize(256, 256))
        sample = image.scaled(size).convertToFormat(QImage.Format.Format_RGBA8888)
        pixels = Image.frombytes("RGBA", size.toTuple(), sample.constBits())
        counts = pixels.histogram(mask=pixels.getchannel("A"))
        self.channels = [counts[i:i + 256] for i in (0, 256, 512)]
        self.peak = max(map(max, self.channels))
        if self.peak:
            peaks = [f"{name} {values.index(max(values))}" for name, values in zip("红绿蓝", self.channels)]
            self.setAccessibleDescription("采样中最常见的通道值为" + "，".join(peaks))

    def paintEvent(self, event):
        c = colors()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        box = QPainterPath()
        box.addRoundedRect(self.rect(), 9, 9)
        painter.setClipPath(box)
        painter.fillPath(box, QColor(c.raised))
        painter.setPen(QPen(QColor(c.line), 1, Qt.PenStyle.DotLine))
        for i in range(1, 4):
            x = self.width() * i // 4
            painter.drawLine(x, 0, x, self.height())
        if not self.peak:
            return
        height = self.height()
        for values, color in zip(self.channels, ("#f05258", "#16b878", "#3988fa")):
            path = QPainterPath(QPointF(5, height))
            for i, count in enumerate(values):
                path.lineTo(5 + i * (self.width() - 10) / 255, height - count * (height - 6) / self.peak)
            path.lineTo(self.width() - 5, height)
            ink = QColor(color)
            ink.setAlphaF(0.32)
            painter.fillPath(path, ink)
            painter.setPen(QPen(QColor(color), 1))
            painter.drawPath(path)


class InfoPanel(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("panel")
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        header = QHBoxLayout()
        header.setContentsMargins(18, 18, 18, 14)
        title = QLabel("照片信息")
        title.setObjectName("panelTitle")
        header.addWidget(title)
        header.addStretch()
        hint = QLabel("Tab")
        hint.setObjectName("keyHint")
        hint.setToolTip("显示或隐藏照片信息")
        header.addWidget(hint)
        outer.addLayout(header)
        self.scroll = QScrollArea()
        self.scroll.setAccessibleName("照片信息")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        outer.addWidget(self.scroll, 1)
        self.set_details(None, {})

    def set_details(self, path, data, image=None):
        content = QWidget()
        content.setObjectName("infoContent")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(18, 2, 18, 18)
        layout.setSpacing(0)

        def section(title, rows):
            rows = [(key, value) for key, value in rows if value is not None and value != ""]
            if not rows:
                return
            if layout.count():
                layout.addSpacing(16)
                layout.addWidget(divider())
                layout.addSpacing(16)
            label = QLabel(title)
            label.setObjectName("sectionTitle")
            layout.addWidget(label)
            layout.addSpacing(10)
            grid = QGridLayout()
            grid.setHorizontalSpacing(12)
            grid.setVerticalSpacing(10)
            grid.setColumnStretch(1, 1)
            for i, (name, value) in enumerate(rows):
                key = QLabel(name)
                key.setObjectName("metaKey")
                key.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
                val = WrappedText(Qt.AlignmentFlag.AlignRight, selectable=True)
                val.setObjectName("metaValue")
                val.setAccessibleName(name)
                val.setPlainText(str(value))
                val.setToolTip(str(value))
                grid.addWidget(key, i, 0)
                grid.addWidget(val, i, 1)
            layout.addLayout(grid)

        if path is None:
            message = QLabel("打开图片后可查看详细信息")
            message.setObjectName("metaKey")
            message.setWordWrap(True)
            layout.addWidget(message)
        else:
            width, height = data.get("width"), data.get("height")
            size = data.get("file_size")
            section("拍摄信息", [
                ("相机", data.get("camera_model")),
                ("镜头", data.get("lens")),
                ("焦距", data.get("focal_length")),
                ("光圈", data.get("aperture")),
                ("快门", data.get("exposure")),
                ("ISO", data.get("iso")),
                ("拍摄时间", data.get("taken_at")),
                ("摄影者", data.get("artist")),
            ])
            section("图像", [
                ("格式", data.get("format")),
                ("尺寸", f"{width:,} × {height:,}" if width and height else None),
                ("像素", f"{width * height / 1_000_000:.1f} MP" if width and height else None),
                ("像素模式", data.get("color_mode")),
                ("位深", f"{data['bit_depth']} 位" if data.get("bit_depth") else None),
            ])
            section("文件", [
                ("名称", path.name),
                ("大小", format_bytes(size) if size is not None else None),
                ("修改时间", data.get("modified")),
            ])
            if image is not None and not data.get("animated"):
                layout.insertWidget(0, Histogram(image))
                layout.insertSpacing(1, 18)
        layout.addStretch()
        self.scroll.setWidget(content)
