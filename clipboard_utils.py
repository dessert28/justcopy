# -*- coding: utf-8 -*-
"""
JustCopy - 剪贴板工具模块
负责剪贴板的保存、恢复和通过剪贴板粘贴中文字符
"""

import time
import ctypes
import ctypes.wintypes as wintypes

# ==================== Windows API 设置 ====================
CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002
GMEM_ZEROINIT = 0x0040

# 正确设置 ctypes 函数签名（修复 64 位指针截断问题）
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32

user32.OpenClipboard.argtypes = [wintypes.HWND]
user32.OpenClipboard.restype = wintypes.BOOL
user32.CloseClipboard.restype = wintypes.BOOL
user32.EmptyClipboard.restype = wintypes.BOOL
user32.IsClipboardFormatAvailable.argtypes = [wintypes.UINT]
user32.IsClipboardFormatAvailable.restype = wintypes.BOOL
user32.GetClipboardData.argtypes = [wintypes.UINT]
user32.GetClipboardData.restype = ctypes.c_void_p
user32.SetClipboardData.argtypes = [wintypes.UINT, ctypes.c_void_p]
user32.SetClipboardData.restype = ctypes.c_void_p

kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = ctypes.c_void_p
kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
kernel32.GlobalUnlock.restype = wintypes.BOOL


def get_clipboard_text():
    """获取当前剪贴板中的文本内容"""
    if not user32.OpenClipboard(None):
        return ""
    try:
        if user32.IsClipboardFormatAvailable(CF_UNICODETEXT):
            handle = user32.GetClipboardData(CF_UNICODETEXT)
            if handle:
                ptr = kernel32.GlobalLock(handle)
                if ptr:
                    try:
                        text = ctypes.wstring_at(ptr)
                        return text
                    finally:
                        kernel32.GlobalUnlock(handle)
        return ""
    finally:
        user32.CloseClipboard()


def set_clipboard_text(text):
    """将文本设置到剪贴板"""
    if not user32.OpenClipboard(None):
        return
    try:
        user32.EmptyClipboard()
        if text:
            data = text.encode("utf-16-le") + b"\x00\x00"
            h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE | GMEM_ZEROINIT, len(data))
            if not h_mem:
                return
            ptr = kernel32.GlobalLock(h_mem)
            if not ptr:
                return
            try:
                ctypes.memmove(ptr, data, len(data))
            finally:
                kernel32.GlobalUnlock(h_mem)
            user32.SetClipboardData(CF_UNICODETEXT, h_mem)
    finally:
        user32.CloseClipboard()


class ClipboardGuard:
    """
    剪贴板上下文管理器。
    进入时保存剪贴板内容，退出时恢复。
    """

    def __init__(self):
        self._saved_text = None

    def __enter__(self):
        try:
            self._saved_text = get_clipboard_text()
        except Exception:
            self._saved_text = None
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        try:
            if self._saved_text is not None:
                set_clipboard_text(self._saved_text)
        except Exception:
            pass
        return False

    def paste_char(self, char):
        """
        通过剪贴板粘贴单个字符（用于中文等非 ASCII 字符）。
        将字符写入剪贴板，然后模拟 Ctrl+V。
        """
        import keyboard
        set_clipboard_text(char)
        time.sleep(0.02)
        keyboard.send("ctrl+v")
        time.sleep(0.05)
