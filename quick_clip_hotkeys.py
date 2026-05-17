import ctypes
import json
import queue
import threading
import time
import tkinter as tk
from ctypes import wintypes
from pathlib import Path
from tkinter import messagebox, ttk

APP_TITLE = "Quick Clip Hotkeys"
CONFIG_PATH = Path(__file__).with_name("phrases.json")
SETTINGS_PATH = Path(__file__).with_name("settings.json")

DEFAULT_SETTINGS = {
    "language": "zh",
    "close_action": "exit",
}

LANGUAGE_NAMES = {
    "zh": "中文",
    "en": "English",
}

CLOSE_ACTIONS = {
    "exit": {
        "zh": "完全退出",
        "en": "Exit",
    },
    "tray": {
        "zh": "最小化到系统托盘",
        "en": "Minimize to tray",
    },
}

TEXT = {
    "zh": {
        "only_one_main_key": "快捷键只能有一个主键",
        "main_key_required": "请设置一个主键，例如 F8 或 Ctrl+Alt+1",
        "unsupported_key": "不支持的按键：{name}",
        "edit_phrase": "编辑文字",
        "name": "名称",
        "hotkey": "快捷键",
        "record": "录制",
        "text_to_copy": "复制到剪贴板的文字",
        "cancel": "取消",
        "save": "保存",
        "record_hotkey": "录制快捷键",
        "record_prompt": "按下快捷键组合，例如 Ctrl+Alt+F8",
        "name_required": "请填写名称。",
        "hotkey_required": "请设置快捷键。",
        "text_required": "请填写要复制的文字。",
        "empty_status": "未添加文字。",
        "header": "快捷剪贴板",
        "add": "添加",
        "delete": "删除",
        "edit": "编辑",
        "description": "按你设置的全局快捷键后，对应文字会写入系统剪贴板。",
        "preview": "文字预览",
        "language": "语言",
        "close_action": "关闭窗口",
        "reload_hotkeys": "重新注册快捷键",
        "config_read_failed": "phrases.json 读取失败，将以空配置启动。",
        "settings_read_failed": "settings.json 读取失败，将使用默认设置。",
        "duplicate_hotkey": "这个快捷键已经被当前列表使用。",
        "select_first": "请先选择一条记录。",
        "register_failed": "{name}：无法注册 {hotkey}，可能已被其他程序占用",
        "active_status": "已启用 {count} 个全局快捷键。",
        "copied_status": "{time} 已复制：{name}",
        "tray_tip": "Quick Clip Hotkeys 正在后台运行",
        "tray_restore": "显示窗口",
        "tray_exit": "退出",
    },
    "en": {
        "only_one_main_key": "A hotkey can only have one main key.",
        "main_key_required": "Set a main key, for example F8 or Ctrl+Alt+1.",
        "unsupported_key": "Unsupported key: {name}",
        "edit_phrase": "Edit Phrase",
        "name": "Name",
        "hotkey": "Hotkey",
        "record": "Record",
        "text_to_copy": "Text copied to clipboard",
        "cancel": "Cancel",
        "save": "Save",
        "record_hotkey": "Record Hotkey",
        "record_prompt": "Press a hotkey combination, for example Ctrl+Alt+F8",
        "name_required": "Enter a name.",
        "hotkey_required": "Set a hotkey.",
        "text_required": "Enter the text to copy.",
        "empty_status": "No phrases added.",
        "header": "Quick Clipboard",
        "add": "Add",
        "delete": "Delete",
        "edit": "Edit",
        "description": "Press a configured global hotkey to copy its text to the system clipboard.",
        "preview": "Text Preview",
        "language": "Language",
        "close_action": "Close window",
        "reload_hotkeys": "Register hotkeys again",
        "config_read_failed": "Could not read phrases.json. Starting with an empty configuration.",
        "settings_read_failed": "Could not read settings.json. Using default settings.",
        "duplicate_hotkey": "This hotkey is already used by the current list.",
        "select_first": "Select a record first.",
        "register_failed": "{name}: could not register {hotkey}; it may be used by another program.",
        "active_status": "{count} global hotkey(s) enabled.",
        "copied_status": "{time} Copied: {name}",
        "tray_tip": "Quick Clip Hotkeys is running in the background",
        "tray_restore": "Show window",
        "tray_exit": "Exit",
    },
}


def tr(lang, key, **kwargs):
    template = TEXT.get(lang, TEXT["en"]).get(key, TEXT["en"][key])
    return template.format(**kwargs)

MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
WM_HOTKEY = 0x0312
WM_QUIT = 0x0012
PM_REMOVE = 0x0001

MODIFIER_LABELS = {
    "ctrl": ("Ctrl", MOD_CONTROL),
    "control": ("Ctrl", MOD_CONTROL),
    "alt": ("Alt", MOD_ALT),
    "shift": ("Shift", MOD_SHIFT),
    "win": ("Win", MOD_WIN),
    "windows": ("Win", MOD_WIN),
}

VK_BY_NAME = {
    "backspace": 0x08,
    "tab": 0x09,
    "enter": 0x0D,
    "return": 0x0D,
    "pause": 0x13,
    "capslock": 0x14,
    "esc": 0x1B,
    "escape": 0x1B,
    "space": 0x20,
    "pageup": 0x21,
    "pagedown": 0x22,
    "end": 0x23,
    "home": 0x24,
    "left": 0x25,
    "up": 0x26,
    "right": 0x27,
    "down": 0x28,
    "insert": 0x2D,
    "delete": 0x2E,
}

for i in range(1, 25):
    VK_BY_NAME[f"f{i}"] = 0x6F + i


class MSG(ctypes.Structure):
    _fields_ = [
        ("hwnd", wintypes.HWND),
        ("message", wintypes.UINT),
        ("wParam", wintypes.WPARAM),
        ("lParam", wintypes.LPARAM),
        ("time", wintypes.DWORD),
        ("pt", wintypes.POINT),
    ]


user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

user32.RegisterHotKey.argtypes = [
    wintypes.HWND,
    ctypes.c_int,
    wintypes.UINT,
    wintypes.UINT,
]
user32.RegisterHotKey.restype = wintypes.BOOL
user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
user32.UnregisterHotKey.restype = wintypes.BOOL
user32.GetMessageW.argtypes = [
    ctypes.POINTER(MSG),
    wintypes.HWND,
    wintypes.UINT,
    wintypes.UINT,
]
user32.GetMessageW.restype = ctypes.c_int
user32.PeekMessageW.argtypes = [
    ctypes.POINTER(MSG),
    wintypes.HWND,
    wintypes.UINT,
    wintypes.UINT,
    wintypes.UINT,
]
user32.PeekMessageW.restype = wintypes.BOOL
user32.PostThreadMessageW.argtypes = [
    wintypes.DWORD,
    wintypes.UINT,
    wintypes.WPARAM,
    wintypes.LPARAM,
]
user32.PostThreadMessageW.restype = wintypes.BOOL
kernel32.GetCurrentThreadId.restype = wintypes.DWORD

shell32 = ctypes.windll.shell32

WM_APP = 0x8000
WM_TRAYICON = WM_APP + 1
WM_LBUTTONDBLCLK = 0x0203
WM_RBUTTONUP = 0x0205
WM_COMMAND = 0x0111
WM_DESTROY = 0x0002

NIM_ADD = 0x00000000
NIM_MODIFY = 0x00000001
NIM_DELETE = 0x00000002
NIF_MESSAGE = 0x00000001
NIF_ICON = 0x00000002
NIF_TIP = 0x00000004

IDI_APPLICATION = 32512
MF_STRING = 0x00000000
TPM_RETURNCMD = 0x0100
TPM_RIGHTBUTTON = 0x0002
GWL_WNDPROC = -4
GWLP_WNDPROC = -4

CMD_TRAY_RESTORE = 1001
CMD_TRAY_EXIT = 1002

LRESULT = getattr(wintypes, "LRESULT", wintypes.LPARAM)
UINT_PTR = getattr(wintypes, "UINT_PTR", wintypes.WPARAM)


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


class NOTIFYICONDATA(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("hWnd", wintypes.HWND),
        ("uID", wintypes.UINT),
        ("uFlags", wintypes.UINT),
        ("uCallbackMessage", wintypes.UINT),
        ("hIcon", wintypes.HICON),
        ("szTip", wintypes.WCHAR * 128),
    ]


WNDPROC = ctypes.WINFUNCTYPE(
    LRESULT,
    wintypes.HWND,
    wintypes.UINT,
    wintypes.WPARAM,
    wintypes.LPARAM,
)

if ctypes.sizeof(ctypes.c_void_p) == ctypes.sizeof(ctypes.c_longlong):
    user32.SetWindowLongPtrW.argtypes = [
        wintypes.HWND,
        ctypes.c_int,
        ctypes.c_void_p,
    ]
    user32.SetWindowLongPtrW.restype = ctypes.c_void_p
    user32.CallWindowProcW.argtypes = [
        ctypes.c_void_p,
        wintypes.HWND,
        wintypes.UINT,
        wintypes.WPARAM,
        wintypes.LPARAM,
    ]
else:
    user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
    user32.SetWindowLongW.restype = ctypes.c_void_p
    user32.CallWindowProcW.argtypes = [
        ctypes.c_void_p,
        wintypes.HWND,
        wintypes.UINT,
        wintypes.WPARAM,
        wintypes.LPARAM,
    ]
user32.CallWindowProcW.restype = LRESULT
user32.LoadIconW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR]
user32.LoadIconW.restype = wintypes.HICON
user32.CreatePopupMenu.restype = wintypes.HMENU
user32.AppendMenuW.argtypes = [
    wintypes.HMENU,
    wintypes.UINT,
    UINT_PTR,
    wintypes.LPCWSTR,
]
user32.TrackPopupMenu.argtypes = [
    wintypes.HMENU,
    wintypes.UINT,
    ctypes.c_int,
    ctypes.c_int,
    ctypes.c_int,
    wintypes.HWND,
    ctypes.c_void_p,
]
user32.TrackPopupMenu.restype = wintypes.UINT
user32.DestroyMenu.argtypes = [wintypes.HMENU]
user32.DestroyMenu.restype = wintypes.BOOL
user32.GetCursorPos.argtypes = [ctypes.POINTER(POINT)]
user32.GetCursorPos.restype = wintypes.BOOL
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.SetForegroundWindow.restype = wintypes.BOOL
shell32.Shell_NotifyIconW.argtypes = [wintypes.DWORD, ctypes.POINTER(NOTIFYICONDATA)]
shell32.Shell_NotifyIconW.restype = wintypes.BOOL


def normalize_hotkey(text, lang="zh"):
    parts = [part.strip().lower() for part in text.replace("-", "+").split("+")]
    parts = [part for part in parts if part]
    modifiers = 0
    modifier_names = []
    main_key = None

    for part in parts:
        if part in MODIFIER_LABELS:
            label, flag = MODIFIER_LABELS[part]
            if label not in modifier_names:
                modifier_names.append(label)
                modifiers |= flag
        elif main_key is None:
            main_key = part
        else:
            raise ValueError(tr(lang, "only_one_main_key"))

    if main_key is None:
        raise ValueError(tr(lang, "main_key_required"))

    vk = vk_from_name(main_key, lang)
    display_key = display_name_for_key(main_key)
    display_parts = [
        name for name in ("Ctrl", "Alt", "Shift", "Win") if name in modifier_names
    ]
    display_parts.append(display_key)
    return "+".join(display_parts), modifiers, vk


def vk_from_name(name, lang="zh"):
    if len(name) == 1:
        char = name.upper()
        if "A" <= char <= "Z" or "0" <= char <= "9":
            return ord(char)
    if name in VK_BY_NAME:
        return VK_BY_NAME[name]
    raise ValueError(tr(lang, "unsupported_key", name=name))


def display_name_for_key(name):
    if len(name) == 1:
        return name.upper()
    aliases = {
        "esc": "Esc",
        "escape": "Esc",
        "return": "Enter",
        "pageup": "PageUp",
        "pagedown": "PageDown",
        "capslock": "CapsLock",
    }
    if name in aliases:
        return aliases[name]
    if name.startswith("f") and name[1:].isdigit():
        return name.upper()
    return name[:1].upper() + name[1:]


def center_window(window):
    window.update_idletasks()
    width = window.winfo_width()
    height = window.winfo_height()
    if width <= 1 or height <= 1:
        geometry = window.geometry().split("+", 1)[0]
        width_text, height_text = geometry.split("x", 1)
        width = int(width_text)
        height = int(height_text)
    x = max((window.winfo_screenwidth() - width) // 2, 0)
    y = max((window.winfo_screenheight() - height) // 2, 0)
    window.geometry(f"{width}x{height}+{x}+{y}")


def create_app_icon():
    icon = tk.PhotoImage(width=64, height=64)
    icon.put("#1f2937", to=(0, 0, 64, 64))
    icon.put("#2563eb", to=(8, 8, 56, 56))
    icon.put("#60a5fa", to=(14, 14, 50, 24))
    icon.put("#ffffff", to=(18, 31, 46, 36))
    icon.put("#ffffff", to=(18, 43, 38, 48))
    icon.put("#93c5fd", to=(46, 39, 54, 54))
    icon.put("#93c5fd", to=(39, 46, 54, 54))
    return icon


class TrayIcon:
    def __init__(self, app):
        self.app = app
        self.hwnd = None
        self.icon = None
        self.visible = False
        self._new_proc = None
        self._old_proc = None

    def setup(self):
        if self.hwnd:
            return
        self.app.update_idletasks()
        self.hwnd = wintypes.HWND(self.app.winfo_id())
        self.icon = user32.LoadIconW(None, ctypes.c_wchar_p(IDI_APPLICATION))
        self._new_proc = WNDPROC(self._window_proc)
        if ctypes.sizeof(ctypes.c_void_p) == ctypes.sizeof(ctypes.c_longlong):
            self._old_proc = user32.SetWindowLongPtrW(
                self.hwnd, GWLP_WNDPROC, ctypes.cast(self._new_proc, ctypes.c_void_p)
            )
        else:
            self._old_proc = user32.SetWindowLongW(
                self.hwnd, GWL_WNDPROC, ctypes.cast(self._new_proc, ctypes.c_void_p)
            )

    def show(self):
        self.setup()
        data = self._data()
        action = NIM_MODIFY if self.visible else NIM_ADD
        if shell32.Shell_NotifyIconW(action, ctypes.byref(data)):
            self.visible = True

    def hide(self):
        if not self.hwnd or not self.visible:
            return
        data = self._data()
        shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(data))
        self.visible = False

    def _data(self):
        data = NOTIFYICONDATA()
        data.cbSize = ctypes.sizeof(NOTIFYICONDATA)
        data.hWnd = self.hwnd
        data.uID = 1
        data.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        data.uCallbackMessage = WM_TRAYICON
        data.hIcon = self.icon
        data.szTip = tr(self.app.language, "tray_tip")[:127]
        return data

    def _window_proc(self, hwnd, msg, wparam, lparam):
        if msg == WM_TRAYICON:
            if int(lparam) == WM_LBUTTONDBLCLK:
                self.app.restore_from_tray()
                return 0
            if int(lparam) == WM_RBUTTONUP:
                self._show_menu()
                return 0
        if msg == WM_COMMAND:
            command = int(wparam) & 0xFFFF
            if command == CMD_TRAY_RESTORE:
                self.app.restore_from_tray()
                return 0
            if command == CMD_TRAY_EXIT:
                self.app.exit_app()
                return 0
        if msg == WM_DESTROY:
            self.hide()
        return user32.CallWindowProcW(self._old_proc, hwnd, msg, wparam, lparam)

    def _show_menu(self):
        menu = user32.CreatePopupMenu()
        try:
            user32.AppendMenuW(
                menu,
                MF_STRING,
                CMD_TRAY_RESTORE,
                tr(self.app.language, "tray_restore"),
            )
            user32.AppendMenuW(
                menu,
                MF_STRING,
                CMD_TRAY_EXIT,
                tr(self.app.language, "tray_exit"),
            )
            point = POINT()
            user32.GetCursorPos(ctypes.byref(point))
            user32.SetForegroundWindow(self.hwnd)
            command = user32.TrackPopupMenu(
                menu,
                TPM_RETURNCMD | TPM_RIGHTBUTTON,
                point.x,
                point.y,
                0,
                self.hwnd,
                None,
            )
            if command == CMD_TRAY_RESTORE:
                self.app.restore_from_tray()
            elif command == CMD_TRAY_EXIT:
                self.app.exit_app()
        finally:
            user32.DestroyMenu(menu)


class HotkeyManager:
    def __init__(self, event_queue):
        self.event_queue = event_queue
        self.thread = None
        self.thread_id = None
        self.stop_event = threading.Event()
        self.ready_event = threading.Event()
        self.registered = {}
        self.errors = []

    def start(self, entries, lang="zh"):
        self.stop()
        self.stop_event.clear()
        self.ready_event.clear()
        self.registered = {}
        self.errors = []
        self.thread = threading.Thread(
            target=self._run, args=(entries, lang), daemon=True
        )
        self.thread.start()
        self.ready_event.wait(timeout=2)

    def stop(self):
        if self.thread and self.thread.is_alive() and self.thread_id:
            self.stop_event.set()
            user32.PostThreadMessageW(self.thread_id, WM_QUIT, 0, 0)
            self.thread.join(timeout=1)
        self.thread = None
        self.thread_id = None

    def _run(self, entries, lang):
        self.thread_id = kernel32.GetCurrentThreadId()
        msg = MSG()
        user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, PM_REMOVE)

        for index, entry in enumerate(entries, start=1):
            try:
                hotkey_text, modifiers, vk = normalize_hotkey(entry["hotkey"], lang)
            except ValueError as exc:
                separator = "：" if lang == "zh" else ": "
                self.errors.append(f"{entry['name']}{separator}{exc}")
                continue
            hotkey_id = index
            if not user32.RegisterHotKey(None, hotkey_id, modifiers, vk):
                self.errors.append(
                    tr(
                        lang,
                        "register_failed",
                        name=entry["name"],
                        hotkey=hotkey_text,
                    )
                )
                continue
            self.registered[hotkey_id] = entry

        self.ready_event.set()

        while not self.stop_event.is_set():
            result = user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
            if result <= 0:
                break
            if msg.message == WM_HOTKEY:
                entry = self.registered.get(int(msg.wParam))
                if entry:
                    self.event_queue.put(entry)

        for hotkey_id in list(self.registered):
            user32.UnregisterHotKey(None, hotkey_id)
        self.registered.clear()


class PhraseEditor(tk.Toplevel):
    def __init__(self, parent, entry=None, lang="zh"):
        super().__init__(parent)
        self.lang = lang
        self.title(tr(self.lang, "edit_phrase"))
        self.resizable(False, False)
        self.result = None
        self.configure(bg="#f6f7fb")
        self.transient(parent)
        self.grab_set()

        frame = ttk.Frame(self, padding=18)
        frame.grid(row=0, column=0, sticky="nsew")

        ttk.Label(frame, text=tr(self.lang, "name")).grid(row=0, column=0, sticky="w")
        self.name_var = tk.StringVar(value=(entry or {}).get("name", ""))
        ttk.Entry(frame, textvariable=self.name_var, width=34).grid(
            row=1, column=0, sticky="ew", pady=(4, 12)
        )

        ttk.Label(frame, text=tr(self.lang, "hotkey")).grid(row=2, column=0, sticky="w")
        hotkey_row = ttk.Frame(frame)
        hotkey_row.grid(row=3, column=0, sticky="ew", pady=(4, 12))
        self.hotkey_var = tk.StringVar(value=(entry or {}).get("hotkey", ""))
        ttk.Entry(hotkey_row, textvariable=self.hotkey_var, width=24).grid(
            row=0, column=0, sticky="ew"
        )
        ttk.Button(
            hotkey_row, text=tr(self.lang, "record"), command=self.capture_hotkey
        ).grid(row=0, column=1, padx=(8, 0))
        hotkey_row.columnconfigure(0, weight=1)

        ttk.Label(frame, text=tr(self.lang, "text_to_copy")).grid(
            row=4, column=0, sticky="w"
        )
        self.text = tk.Text(
            frame, width=46, height=6, wrap="word", relief="solid", borderwidth=1
        )
        self.text.grid(row=5, column=0, sticky="ew", pady=(4, 14))
        self.text.insert("1.0", (entry or {}).get("text", ""))

        button_row = ttk.Frame(frame)
        button_row.grid(row=6, column=0, sticky="e")
        ttk.Button(button_row, text=tr(self.lang, "cancel"), command=self.destroy).grid(
            row=0, column=0, padx=(0, 8)
        )
        ttk.Button(button_row, text=tr(self.lang, "save"), command=self.save).grid(
            row=0, column=1
        )

        self.bind(
            "<Return>", lambda event: self.save() if event.state & 0x0004 else None
        )
        self.bind("<Escape>", lambda event: self.destroy())
        self.wait_visibility()
        center_window(self)
        self.focus()

    def capture_hotkey(self):
        dialog = tk.Toplevel(self)
        dialog.title(tr(self.lang, "record_hotkey"))
        dialog.resizable(False, False)
        dialog.configure(bg="#111827")
        dialog.transient(self)
        dialog.grab_set()
        ttk.Label(
            dialog,
            text=tr(self.lang, "record_prompt"),
            padding=22,
            foreground="#ffffff",
            background="#111827",
        ).grid(row=0, column=0)

        def on_key(event):
            parts = []
            if event.state & 0x0004:
                parts.append("Ctrl")
            if event.state & 0x0008 or event.state & 0x00020000:
                parts.append("Alt")
            if event.state & 0x0001:
                parts.append("Shift")
            key = event.keysym
            if key in {
                "Control_L",
                "Control_R",
                "Alt_L",
                "Alt_R",
                "Shift_L",
                "Shift_R",
            }:
                return
            parts.append(key)
            try:
                normalized, _, _ = normalize_hotkey("+".join(parts), self.lang)
            except ValueError:
                return
            self.hotkey_var.set(normalized)
            dialog.destroy()

        dialog.bind("<KeyPress>", on_key)
        dialog.wait_visibility()
        center_window(dialog)
        dialog.focus_force()

    def save(self):
        name = self.name_var.get().strip()
        hotkey = self.hotkey_var.get().strip()
        text = self.text.get("1.0", "end").strip()
        if not name:
            messagebox.showwarning(APP_TITLE, tr(self.lang, "name_required"), parent=self)
            return
        if not hotkey:
            messagebox.showwarning(
                APP_TITLE, tr(self.lang, "hotkey_required"), parent=self
            )
            return
        if not text:
            messagebox.showwarning(APP_TITLE, tr(self.lang, "text_required"), parent=self)
            return
        try:
            normalized, _, _ = normalize_hotkey(hotkey, self.lang)
        except ValueError as exc:
            messagebox.showwarning(APP_TITLE, str(exc), parent=self)
            return
        self.result = {"name": name, "hotkey": normalized, "text": text}
        self.destroy()


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.settings = self.load_settings()
        self.language = self.settings["language"]
        self.close_action = self.settings["close_action"]
        self.title(APP_TITLE)
        self.geometry("760x500")
        self.minsize(680, 420)
        self.configure(bg="#f6f7fb")
        self.app_icon = create_app_icon()
        self.iconphoto(True, self.app_icon)
        self.event_queue = queue.Queue()
        self.hotkeys = HotkeyManager(self.event_queue)
        self.tray_icon = TrayIcon(self)
        self.entries = []
        self.status_var = tk.StringVar(value=tr(self.language, "empty_status"))
        self.language_var = tk.StringVar(value=LANGUAGE_NAMES[self.language])
        self.close_action_var = tk.StringVar(
            value=CLOSE_ACTIONS[self.close_action][self.language]
        )
        self.root_frame = None

        self.create_style()
        self.create_widgets()
        self.load_entries()
        self.refresh_table()
        self.register_hotkeys()
        self.after(100, self.process_hotkey_events)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        center_window(self)

    def load_settings(self):
        settings = dict(DEFAULT_SETTINGS)
        if SETTINGS_PATH.exists():
            try:
                data = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                messagebox.showwarning(APP_TITLE, tr("zh", "settings_read_failed"))
            else:
                if isinstance(data, dict):
                    settings.update(
                        {
                            key: value
                            for key, value in data.items()
                            if key in DEFAULT_SETTINGS
                        }
                    )
        if settings["language"] not in TEXT:
            settings["language"] = DEFAULT_SETTINGS["language"]
        if settings["close_action"] not in CLOSE_ACTIONS:
            settings["close_action"] = DEFAULT_SETTINGS["close_action"]
        return settings

    def save_settings(self):
        SETTINGS_PATH.write_text(
            json.dumps(self.settings, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def on_language_selected(self, event=None):
        selected = self.language_var.get()
        for code, label in LANGUAGE_NAMES.items():
            if label == selected:
                self.language = code
                self.settings["language"] = code
                break
        self.save_settings()
        self.language_var.set(LANGUAGE_NAMES[self.language])
        self.close_action_var.set(CLOSE_ACTIONS[self.close_action][self.language])
        self.create_widgets()
        self.refresh_table()
        self.register_hotkeys()
        self.tray_icon.show() if self.tray_icon.visible else None

    def on_close_action_selected(self, event=None):
        selected = self.close_action_var.get()
        for code, labels in CLOSE_ACTIONS.items():
            if labels[self.language] == selected:
                self.close_action = code
                self.settings["close_action"] = code
                break
        self.save_settings()

    def create_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#f6f7fb")
        style.configure(
            "TLabel",
            background="#f6f7fb",
            foreground="#1f2937",
            font=("Microsoft YaHei UI", 10),
        )
        style.configure(
            "Header.TLabel",
            font=("Microsoft YaHei UI", 18, "bold"),
            foreground="#111827",
        )
        style.configure("Sub.TLabel", foreground="#6b7280")
        style.configure("TButton", font=("Microsoft YaHei UI", 10), padding=(12, 7))
        style.configure("Primary.TButton", background="#2563eb", foreground="#ffffff")
        style.map(
            "Primary.TButton",
            background=[("active", "#1d4ed8")],
            foreground=[("active", "#ffffff")],
        )
        style.configure(
            "Treeview",
            rowheight=34,
            fieldbackground="#ffffff",
            background="#ffffff",
            foreground="#111827",
        )
        style.configure("Treeview.Heading", font=("Microsoft YaHei UI", 10, "bold"))

    def create_widgets(self):
        if self.root_frame is not None:
            self.root_frame.destroy()
        root = ttk.Frame(self, padding=20)
        self.root_frame = root
        root.pack(fill="both", expand=True)

        top = ttk.Frame(root)
        top.pack(fill="x")
        ttk.Label(top, text=tr(self.language, "header"), style="Header.TLabel").pack(
            side="left"
        )
        ttk.Button(
            top,
            text=tr(self.language, "add"),
            style="Primary.TButton",
            command=self.add_entry,
        ).pack(side="right")
        ttk.Button(top, text=tr(self.language, "delete"), command=self.delete_entry).pack(
            side="right", padx=(0, 8)
        )
        ttk.Button(top, text=tr(self.language, "edit"), command=self.edit_entry).pack(
            side="right", padx=(0, 8)
        )

        ttk.Label(
            root,
            text=tr(self.language, "description"),
            style="Sub.TLabel",
        ).pack(anchor="w", pady=(6, 14))

        settings_row = ttk.Frame(root)
        settings_row.pack(fill="x", pady=(0, 12))
        ttk.Label(settings_row, text=tr(self.language, "language")).pack(side="left")
        language_box = ttk.Combobox(
            settings_row,
            textvariable=self.language_var,
            values=list(LANGUAGE_NAMES.values()),
            width=12,
            state="readonly",
        )
        language_box.pack(side="left", padx=(8, 18))
        language_box.bind("<<ComboboxSelected>>", self.on_language_selected)

        ttk.Label(settings_row, text=tr(self.language, "close_action")).pack(
            side="left"
        )
        close_box = ttk.Combobox(
            settings_row,
            textvariable=self.close_action_var,
            values=[option[self.language] for option in CLOSE_ACTIONS.values()],
            width=22,
            state="readonly",
        )
        close_box.pack(side="left", padx=(8, 0))
        close_box.bind("<<ComboboxSelected>>", self.on_close_action_selected)

        table_frame = ttk.Frame(root)
        table_frame.pack(fill="both", expand=True)
        columns = ("name", "hotkey", "preview")
        self.table = ttk.Treeview(
            table_frame, columns=columns, show="headings", selectmode="browse"
        )
        self.table.heading("name", text=tr(self.language, "name"))
        self.table.heading("hotkey", text=tr(self.language, "hotkey"))
        self.table.heading("preview", text=tr(self.language, "preview"))
        self.table.column("name", width=170, anchor="w")
        self.table.column("hotkey", width=140, anchor="center")
        self.table.column("preview", width=390, anchor="w")
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.table.yview
        )
        scrollbar.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.bind("<Double-1>", lambda event: self.edit_entry())

        bottom = ttk.Frame(root)
        bottom.pack(fill="x", pady=(12, 0))
        ttk.Label(bottom, textvariable=self.status_var, style="Sub.TLabel").pack(
            side="left"
        )
        ttk.Button(
            bottom,
            text=tr(self.language, "reload_hotkeys"),
            command=self.register_hotkeys,
        ).pack(side="right")

    def load_entries(self):
        if not CONFIG_PATH.exists():
            self.entries = []
            return
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            messagebox.showwarning(APP_TITLE, tr(self.language, "config_read_failed"))
            self.entries = []
            return
        self.entries = data if isinstance(data, list) else []

    def save_entries(self):
        CONFIG_PATH.write_text(
            json.dumps(self.entries, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def refresh_table(self):
        self.table.delete(*self.table.get_children())
        for index, entry in enumerate(self.entries):
            preview = entry["text"].replace("\n", " / ")
            if len(preview) > 70:
                preview = preview[:67] + "..."
            self.table.insert(
                "",
                "end",
                iid=str(index),
                values=(entry["name"], entry["hotkey"], preview),
            )

    def selected_index(self):
        selection = self.table.selection()
        if not selection:
            return None
        return int(selection[0])

    def add_entry(self):
        editor = PhraseEditor(self, lang=self.language)
        self.wait_window(editor)
        if editor.result:
            if self.has_duplicate_hotkey(editor.result["hotkey"]):
                messagebox.showwarning(APP_TITLE, tr(self.language, "duplicate_hotkey"))
                return
            self.entries.append(editor.result)
            self.persist_and_reload()

    def edit_entry(self):
        index = self.selected_index()
        if index is None:
            messagebox.showinfo(APP_TITLE, tr(self.language, "select_first"))
            return
        editor = PhraseEditor(self, self.entries[index], self.language)
        self.wait_window(editor)
        if editor.result:
            if self.has_duplicate_hotkey(editor.result["hotkey"], ignore_index=index):
                messagebox.showwarning(APP_TITLE, tr(self.language, "duplicate_hotkey"))
                return
            self.entries[index] = editor.result
            self.persist_and_reload()

    def delete_entry(self):
        index = self.selected_index()
        if index is None:
            messagebox.showinfo(APP_TITLE, tr(self.language, "select_first"))
            return
        del self.entries[index]
        self.persist_and_reload()

    def has_duplicate_hotkey(self, hotkey, ignore_index=None):
        for index, entry in enumerate(self.entries):
            if index != ignore_index and entry["hotkey"].lower() == hotkey.lower():
                return True
        return False

    def persist_and_reload(self):
        self.save_entries()
        self.refresh_table()
        self.register_hotkeys()

    def register_hotkeys(self):
        self.hotkeys.start(self.entries, self.language)
        active_count = len(self.hotkeys.registered)
        if self.hotkeys.errors:
            self.status_var.set("；".join(self.hotkeys.errors))
        elif active_count:
            self.status_var.set(tr(self.language, "active_status", count=active_count))
        else:
            self.status_var.set(tr(self.language, "empty_status"))

    def process_hotkey_events(self):
        while True:
            try:
                entry = self.event_queue.get_nowait()
            except queue.Empty:
                break
            self.copy_to_clipboard(entry["text"])
            self.status_var.set(
                tr(
                    self.language,
                    "copied_status",
                    time=time.strftime("%H:%M:%S"),
                    name=entry["name"],
                )
            )
        self.after(100, self.process_hotkey_events)

    def copy_to_clipboard(self, text):
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update_idletasks()

    def on_close(self):
        if self.close_action == "tray":
            self.tray_icon.show()
            self.withdraw()
            return
        self.exit_app()

    def restore_from_tray(self):
        self.deiconify()
        self.lift()
        self.focus_force()
        self.tray_icon.hide()

    def exit_app(self):
        self.tray_icon.hide()
        self.hotkeys.stop()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
