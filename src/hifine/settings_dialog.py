"""Desktop preferences for HiFine."""

from dataclasses import replace

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import (
    QCheckBox, QDialogButtonBox, QFormLayout, QGroupBox, QHBoxLayout, QLabel,
    QLineEdit, QRadioButton, QSpinBox, QVBoxLayout,
)

from .appearance import ViewerDialog, colors, text_size
from .settings import MAX_SETTING_INT, AppSettings


class SettingsDialog(ViewerDialog):
    def __init__(self, settings: AppSettings, parent=None):
        super().__init__(parent)
        self._settings = settings
        self.setWindowTitle("设置")
        self.setMinimumWidth(max(360, text_size() * 23))
        self.resize(max(440, self.minimumWidth()), 1)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(16)
        appearance = QGroupBox("外观")
        choices = QHBoxLayout(appearance)
        choices.setContentsMargins(16, 12, 16, 12)
        self.themes = {}
        for key, title in (("system", "跟随系统"), ("light", "浅色"), ("dark", "深色")):
            button = QRadioButton(title)
            choices.addWidget(button)
            button.setChecked(settings.theme == key)
            self.themes[key] = button
        layout.addWidget(appearance)
        view_group = QGroupBox("图片浏览")
        view_layout = QVBoxLayout(view_group)
        view_layout.setContentsMargins(16, 14, 16, 14)
        self.keep_zoom_position = QCheckBox("翻图时保留缩放倍率和查看位置")
        self.keep_zoom_position.setChecked(settings.keep_zoom_position)
        view_layout.addWidget(self.keep_zoom_position)
        layout.addWidget(view_group)
        layout.addWidget(self._cache_group())
        layout.addWidget(self._update_group())
        layout.addStretch()

        button = QDialogButtonBox.StandardButton
        self.buttons = QDialogButtonBox(button.Save | button.Cancel)
        save = self.buttons.button(button.Save)
        save.setObjectName("save")
        save.setText("保存")
        save.setDefault(True)
        save_key = QKeySequence(QKeySequence.StandardKey.Save)
        save.setShortcut(save_key)
        save.setToolTip(f"保存设置（{save_key.toString(QKeySequence.SequenceFormat.NativeText)}）")
        cancel = self.buttons.button(button.Cancel)
        cancel.setText("取消")
        cancel.setToolTip("取消更改（Esc）")
        for action in (save, cancel):
            action.setCursor(Qt.CursorShape.PointingHandCursor)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)
        self._apply_style()

    def _apply_style(self):
        super()._apply_style()
        self.cdk_label.setText(f'<a style="color: {colors().accent}" '
                               'href="https://mirrorchyan.com/zh?source=HiFine-settings">Mirror 酱</a> CDK')

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.setMinimumHeight(self.layout().totalHeightForWidth(event.size().width()))

    def _cache_group(self):
        group = QGroupBox("图片缓存")
        form = QFormLayout(group)
        form.setContentsMargins(16, 14, 16, 14)
        form.setVerticalSpacing(12)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        description = QLabel("缓存已解码的图片，加快前后翻页。")
        description.setObjectName("description")
        description.setWordWrap(True)
        form.addRow(description)
        self.cache_max_entries = self._spin_box(self._settings.cache_max_entries, " 张")
        self.cache_max_mib = self._spin_box(self._settings.cache_max_mib, " MiB")
        form.addRow("图片数量上限", self.cache_max_entries)
        form.addRow("缓存内存上限", self.cache_max_mib)
        return group

    @staticmethod
    def _spin_box(value, suffix):
        field = QSpinBox()
        field.setRange(1, MAX_SETTING_INT)
        field.setSuffix(suffix)
        field.setValue(value)
        return field

    def _update_group(self):
        group = QGroupBox("软件更新")
        layout = QVBoxLayout(group)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(12)
        description = QLabel("启动时检查更新。保存新的 CDK 后会立即验证并检查更新，发现新版会自动下载并打开安装包。")
        description.setObjectName("description")
        description.setWordWrap(True)
        layout.addWidget(description)

        row = QHBoxLayout()
        self.mirrorchyan_cdk = QLineEdit()
        self.mirrorchyan_cdk.setAccessibleName("Mirror 酱 CDK")
        self.mirrorchyan_cdk.setEchoMode(QLineEdit.EchoMode.Password)
        self.mirrorchyan_cdk.setText(self._settings.mirrorchyan_cdk)
        self.cdk_label = QLabel()
        self.cdk_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.cdk_label.setOpenExternalLinks(True)
        self.cdk_label.setBuddy(self.mirrorchyan_cdk)
        row.addWidget(self.cdk_label)
        row.addWidget(self.mirrorchyan_cdk, 1)
        layout.addLayout(row)
        return group

    def settings(self) -> AppSettings:
        return replace(self._settings, cache_max_entries=self.cache_max_entries.value(),
                       theme=next(key for key, button in self.themes.items() if button.isChecked()),
                       cache_max_mib=self.cache_max_mib.value(), mirrorchyan_cdk=self.mirrorchyan_cdk.text().strip(),
                       keep_zoom_position=self.keep_zoom_position.isChecked())
