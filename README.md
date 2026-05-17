# Quick Clip Hotkeys / 快捷剪贴板

Quick Clip Hotkeys is a small Windows desktop utility for binding reusable text snippets to global hotkeys. Press a configured hotkey and the matching text is copied to the system clipboard, ready to paste into chat boxes, forms, games, tools, or any other focused application.

快捷剪贴板是一个轻量 Windows 桌面工具，用来把常用文字绑定到全局快捷键。按下配置好的快捷键后，对应文字会写入系统剪贴板，随后可以粘贴到聊天框、表单、游戏或其他软件里。

## Features / 功能

- Global Windows hotkeys for custom text snippets.
- Add, edit, delete, and re-register hotkeys from the desktop UI.
- Built-in Chinese and English interface switching.
- Configurable close behavior: exit completely or minimize to the system tray.
- Local JSON storage. No network access, no account, no background service installer.

- 给自定义文字绑定 Windows 全局快捷键。
- 在图形界面中添加、编辑、删除和重新注册快捷键。
- 内置中文和英文界面切换。
- 可设置关闭窗口时完全退出，或最小化到系统托盘。
- 使用本地 JSON 保存配置，不联网、不需要账号、不安装后台服务。

## Requirements / 运行环境

- Windows 10 or later is recommended.
- Python 3.11 is used by the included startup scripts.
- The program uses only Python standard library modules: `tkinter`, `ctypes`, `json`, `threading`, and related built-ins.

- 推荐 Windows 10 或更新版本。
- 自带启动脚本默认使用 Python 3.11。
- 程序只使用 Python 标准库模块，包括 `tkinter`、`ctypes`、`json`、`threading` 等。

## Files / 文件说明

- `quick_clip_hotkeys.py`: main application code.
- `quick_clip_hotkeys.pyw`: no-console launcher that imports and starts the app.
- `start_quick_clip.vbs`: silent Windows launcher for normal use.
- `run.bat`: batch launcher for machines with the Python launcher installed.
- `phrases.json`: generated automatically after saving phrases. Stores text snippets and hotkeys.
- `settings.json`: generated automatically after changing settings. Stores language and close-window behavior.

- `quick_clip_hotkeys.py`：主程序代码。
- `quick_clip_hotkeys.pyw`：无控制台启动入口，导入并启动主程序。
- `start_quick_clip.vbs`：常用静默启动脚本。
- `run.bat`：批处理启动脚本，适合已安装 Python Launcher 的机器。
- `phrases.json`：保存文字和快捷键后自动生成。
- `settings.json`：修改设置后自动生成，用于保存语言和关闭窗口行为。

## Usage / 使用方法

1. Double-click `start_quick_clip.vbs` to start the app without a terminal window.
2. Click `Add` / `添加`.
3. Fill in a name, hotkey, and the text to copy.
4. Save the entry.
5. Press the hotkey anywhere in Windows. The text is copied to the clipboard.
6. Paste it where you need it.

1. 双击 `start_quick_clip.vbs` 启动，默认不会显示终端窗口。
2. 点击 `添加` / `Add`。
3. 填写名称、快捷键和要复制的文字。
4. 保存记录。
5. 在 Windows 任意位置按下该快捷键，对应文字会复制到剪贴板。
6. 在需要的位置粘贴。

## Hotkey Format / 快捷键格式

Supported modifiers:

- `Ctrl`
- `Alt`
- `Shift`
- `Win`

Each hotkey must include one main key. Examples:

- `Ctrl+Alt+F8`
- `Shift+F9`
- `Ctrl+Alt+1`
- `Win+Shift+S`

支持的修饰键：

- `Ctrl`
- `Alt`
- `Shift`
- `Win`

每个快捷键必须有一个主键。例如：

- `Ctrl+Alt+F8`
- `Shift+F9`
- `Ctrl+Alt+1`
- `Win+Shift+S`

If registration fails, the hotkey is probably already used by Windows, a game, or another program. Change to a different combination and click `Register hotkeys again` / `重新注册快捷键`.

如果提示无法注册，通常说明该组合已经被系统、游戏或其他软件占用。换一个组合后，点击 `重新注册快捷键` / `Register hotkeys again`。

## Language Setting / 语言设置

Use the `Language` / `语言` selector in the main window to switch between English and Chinese. The setting is saved to `settings.json` and will be restored next time the app starts.

可以在主窗口的 `语言` / `Language` 下拉框中切换中文或英文。设置会保存到 `settings.json`，下次启动时自动恢复。

## Close Behavior / 关闭窗口行为

The `Close window` / `关闭窗口` setting controls what happens when you click the window close button:

- `Exit` / `完全退出`: unregisters hotkeys and closes the app.
- `Minimize to tray` / `最小化到系统托盘`: hides the window and keeps hotkeys running.

When minimized to tray, double-click the tray icon to restore the window. Right-click the tray icon to open a small menu with restore and exit actions.

`关闭窗口` / `Close window` 设置用于控制点击窗口关闭按钮后的行为：

- `完全退出` / `Exit`：注销快捷键并关闭程序。
- `最小化到系统托盘` / `Minimize to tray`：隐藏窗口，快捷键继续生效。

最小化到托盘后，可以双击托盘图标恢复窗口，也可以右键托盘图标打开菜单并选择显示窗口或退出。

## Data Storage / 数据保存

All data is stored next to the program files:

- `phrases.json` stores phrase entries as a JSON list.
- `settings.json` stores app settings as a JSON object.

The app does not upload, download, or sync these files.

所有数据都保存在程序所在文件夹：

- `phrases.json` 保存文字记录列表。
- `settings.json` 保存程序设置。

程序不会上传、下载或同步这些文件。

## Game Usage Notes / 游戏内使用说明

The app only registers Windows global hotkeys and writes text to the clipboard. It does not send keyboard input, inspect game memory, read game processes, or automate game actions.

Borderless windowed mode or normal windowed mode is usually more reliable than exclusive fullscreen. Some exclusive fullscreen games may intercept global hotkeys before Windows can deliver them to this app.

本程序只注册 Windows 全局快捷键，并把文字写入剪贴板。它不会发送键盘输入，不读取游戏内存，不读取游戏进程，也不自动执行游戏操作。

无边框窗口或普通窗口模式通常更稳定。少数独占全屏游戏可能会先拦截快捷键，导致本程序无法收到热键事件。

## GitHub Preparation / 上传 GitHub 前建议

Recommended files to include:

- `quick_clip_hotkeys.py`
- `quick_clip_hotkeys.pyw`
- `start_quick_clip.vbs`
- `run.bat`
- `README.md`

Recommended files to ignore:

- `__pycache__/`
- `*.pyc`
- `phrases.json`
- `settings.json`

`phrases.json` and `settings.json` are user-local runtime files. They may contain personal text snippets or personal preferences, so they should usually not be committed.

建议上传：

- `quick_clip_hotkeys.py`
- `quick_clip_hotkeys.pyw`
- `start_quick_clip.vbs`
- `run.bat`
- `README.md`

建议忽略：

- `__pycache__/`
- `*.pyc`
- `phrases.json`
- `settings.json`

`phrases.json` 和 `settings.json` 是本地运行时文件，可能包含个人常用文字或个人偏好，通常不建议提交。
