"""Shared colours and type sizes for the viewer and its dialogs."""

from dataclasses import dataclass, replace

from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QFontInfo
from PySide6.QtWidgets import QApplication, QDialog


@dataclass(frozen=True)
class Colors:
    surface: str
    canvas: str
    raised: str
    line: str
    text: str
    secondary: str
    muted: str
    hover: str
    selected: str
    accent: str
    star: str


LIGHT = Colors(
    surface="#f7f8fa", canvas="#eceef1", raised="#ffffff", line="#dadce1",
    text="#1d2025", secondary="#62666e", muted="#969ba4", hover="#e6e8ed",
    selected="#dfeeff", accent="#065cbe", star="#bd7100",
)
DARK = Colors(
    surface="#232426", canvas="#131416", raised="#303135", line="#3c3e43",
    text="#f3f4f6", secondary="#b4b7be", muted="#777b83", hover="#3b3d42",
    selected="#193855", accent="#77baff", star="#ffbf42",
)


def set_theme(name):
    app = QApplication.instance()
    app.setProperty("viewerTheme", name)
    scheme = {"light": Qt.ColorScheme.Light, "dark": Qt.ColorScheme.Dark, "system": Qt.ColorScheme.Unknown}
    app.styleHints().setColorScheme(scheme[name])


def colors():
    palette = QApplication.palette()
    name = QApplication.instance().property("viewerTheme")
    dark = name == "dark" or (name != "light" and palette.window().color().lightness() < 128)
    theme = DARK if dark else LIGHT
    hints = QApplication.styleHints()
    if hints.accessibility().contrastPreference() == Qt.ContrastPreference.HighContrast:
        return replace(theme, secondary=theme.text, line=theme.secondary, muted=theme.secondary)
    return theme


def text_size():
    font = QApplication.font()
    return max(13, font.pixelSize(), QFontInfo(font).pixelSize())


def viewer_style():
    c = colors()
    size = text_size()
    return f"""
    QWidget {{ color: {c.text}; font-size: {size}px; }}
    QFrame#header, QFrame#footer, QFrame#panel, QWidget#infoContent, QScrollArea,
    QListView#thumbnailList {{ background: {c.surface}; }}
    QWidget#state {{ background: {c.canvas}; }}
    QFrame#divider {{ background: {c.line}; border: none; }}
    QLabel#location, QLabel#selection, QLabel#metaKey, QTextEdit#stateDescription,
    QFrame#toast QLabel {{ color: {c.secondary}; }}
    QLabel#location, QLabel#keyHint, QListView#thumbnailList {{ font-size: {size - 1}px; }}
    QLabel#filename {{ font-size: {size + 2}px; font-weight: 600; }}
    QLabel#panelTitle, QLabel#stateTitle {{ font-size: {size + 4}px; font-weight: 600; }}
    QLabel#sectionTitle {{ font-size: {size + 1}px; font-weight: 600; }}
    QLabel#keyHint {{ padding: 1px 6px; color: {c.secondary};
        background: {c.raised}; border: 1px solid {c.line}; border-radius: 5px; }}
    QTextEdit {{ background: transparent; selection-background-color: {c.accent};
        selection-color: {c.raised}; }}
    QListView#thumbnailList {{ border: 1px solid transparent; }}
    QListView#thumbnailList:focus {{ border-color: {c.accent}; }}
    QFrame#buttonGroup {{ background: {c.raised}; border: 1px solid {c.line}; border-radius: 19px; }}
    QToolButton {{ background: transparent; border: 1px solid transparent;
        border-radius: 16px; padding: 2px 6px; }}
    QToolButton#recent {{ padding-right: 14px; }}
    QToolButton::menu-indicator {{ subcontrol-position: center right; right: 5px; }}
    QToolButton:hover {{ background: {c.hover}; }}
    QToolButton:checked {{ background: {c.selected}; color: {c.accent}; }}
    QToolButton#favorite:checked {{ background: transparent; }}
    QToolButton#favorite:checked:hover {{ background: {c.hover}; }}
    QToolButton:checked:hover {{ background: {c.hover}; }}
    QToolButton:pressed {{ background: {c.selected}; border-color: {c.accent}; }}
    QToolButton:disabled {{ color: {c.muted}; }}
    QToolButton:focus {{ border-color: {c.accent}; }}
    QToolButton#zoom, QLabel#position {{ font-weight: 600; }}
    QFrame#toast {{ background: {c.raised}; border: 1px solid {c.line}; border-radius: 16px; }}
    QTextEdit#toastMessage {{ font-size: {size + 1}px; }}
    QToolButton#toastAction {{ background: {c.selected}; color: {c.accent}; font-weight: 600; }}
    QToolButton#toastAction:hover {{ background: {c.hover}; }}
    QScrollBar:vertical {{ background: transparent; width: 7px; }}
    QScrollBar::handle:vertical {{ background: {c.muted}; min-height: 26px; border-radius: 3px; }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0px; }}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
    QToolTip {{ background: {c.raised}; color: {c.text}; border: 1px solid {c.line}; padding: 4px; }}
    QMenu#recentFolders {{ background: {c.raised}; border: 1px solid {c.line}; padding: 5px; }}
    QMenu#recentFolders::item {{ padding: 7px 14px; border-radius: 6px; }}
    QMenu#recentFolders::item:selected {{ background: {c.selected}; color: {c.accent}; }}
    QMenu#recentFolders::item:disabled {{ color: {c.secondary}; }}
    QMenu#recentFolders::separator {{ height: 1px; background: {c.line}; margin: 4px 8px; }}
    """


class ViewerDialog(QDialog):
    def event(self, event):
        result = super().event(event)
        if event.type() in (QEvent.Type.ApplicationPaletteChange, QEvent.Type.ApplicationFontChange):
            self._apply_style()
        return result

    def _apply_style(self):
        c = colors()
        size = text_size()
        self.setStyleSheet(f"""
            QDialog, QScrollArea, QWidget#shortcutGroups {{ background: {c.surface}; }}
            QLabel, QCheckBox, QRadioButton, QGroupBox, QSpinBox, QLineEdit, QPushButton {{
                color: {c.text}; font-size: {size}px; }}
            QGroupBox {{ font-weight: 600; font-size: {size + 1}px; background: {c.raised};
                border: 1px solid {c.line}; border-radius: 12px; margin-top: {size + 14}px; }}
            QGroupBox::title {{ subcontrol-origin: margin; left: 4px; }}
            QLabel#description {{ color: {c.secondary}; }}
            QRadioButton::indicator {{ width: 10px; height: 10px; border-radius: 9px;
                border: 4px solid {c.muted}; background: {c.raised}; }}
            QRadioButton::indicator:checked {{ border-color: {c.accent}; background: {c.accent}; }}
            QRadioButton:checked {{ color: {c.accent}; font-weight: 600; }}
            QLabel#shortcutKeys {{ background: {c.surface}; font-size: {size - 1}px;
                border: 1px solid {c.line}; border-radius: 5px; padding: 2px 6px; }}
            QSpinBox, QLineEdit {{ background: {c.surface}; border: 1px solid {c.line};
                border-radius: 6px; padding: 5px 8px; selection-background-color: {c.accent};
                selection-color: {c.raised}; }}
            QPushButton {{ background: {c.raised}; border: 1px solid {c.line}; border-radius: 9px;
                min-width: 56px; min-height: 24px; padding: 3px 12px; }}
            QPushButton:hover {{ background: {c.hover}; }}
            QPushButton:pressed {{ background: {c.selected}; }}
            QPushButton#save {{ background: {c.accent}; border-color: {c.accent}; color: {c.raised};
                font-weight: 600; }}
            QPushButton#save:hover {{ background: {c.text}; }}
            QSpinBox:focus, QLineEdit:focus, QPushButton:focus {{ border-color: {c.accent}; }}
            QPushButton#save:focus {{ border-color: {c.text}; }}
        """)
