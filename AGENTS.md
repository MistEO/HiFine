# HiFine 开发指引

HiFine 是面向 Windows、macOS 和 Linux 的桌面图片查看器。通用功能放在 `src/hifine/`，文件管理器集成和安装包按平台放在 `packaging/`。

- 改图片解码或元数据时，从 `imaging.py` 和 `tests/test_imaging.py` 入手。改界面交互时，从 `viewer.py`、`canvas.py` 和 `tests/test_viewer.py` 入手。
- 改文件关联、缩略图或打包逻辑时，用目标平台的安装包验证实际入口。各平台的检查命令可查 [.github/workflows/desktop.yml](.github/workflows/desktop.yml)。
- 提交使用 MistEO 身份。提交前核对 Git 的 author 和 committer，推送前核对实际推送凭据对应的 GitHub 账号。

在仓库根目录激活虚拟环境后，常用命令如下。

```sh
python -m pip install -e ".[build,test]"
python -m hifine
python -m pytest -q
```

用户可见行为变更时同步更新 [README.md](README.md)。安装和发版步骤也维护在那里。

## 界面设计参考

设计或评审界面时，可参考 [Apple Design Skill](https://github.com/dickwu/apple-design-skill/blob/main/SKILL.md) 的桌面端指南，按需查阅[工具栏](https://github.com/dickwu/apple-design-skill/blob/main/references/hig/toolbars.md)、[侧栏](https://github.com/dickwu/apple-design-skill/blob/main/references/hig/sidebars.md)和[无障碍](https://github.com/dickwu/apple-design-skill/blob/main/references/hig/accessibility.md)章节。

- 优先给照片留空间，按用途组织操作。沿用 PySide6 原生窗口和各平台的快捷键习惯，颜色和字号集中在 `src/hifine/appearance.py`。
- 改布局后用示例照片检查常规窗口和 600 × 380 的最小窗口，切换浅色、深色和跟随系统，留意大字号、长文件名、多选数量和键盘焦点。
