# -*- coding: utf-8 -*-
"""
JustCopy - 逐字符输出引擎
负责在子线程中逐字符模拟键盘输入
"""

import threading
import time
import ctypes
import keyboard
from clipboard_utils import ClipboardGuard
from config import (
    DEFAULT_DELAY_MS,
    DEFAULT_CHINESE_MODE,
    CHINESE_MODE_UNICODE,
    CHINESE_MODE_CLIPBOARD,
    CHINESE_MODE_SKIP,
    DEFAULT_SUPPRESS_AUTOCOMPLETE,
    AUTO_PAIR_MAP,
    PAIR_PRESETS,
    DEFAULT_PAIR_PRESET,
)


class TyperEngine:
    """逐字符输出引擎"""

    def __init__(self):
        self._thread = None
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        self._pause_event.set()  # 初始不暂停
        self._delay_ms = DEFAULT_DELAY_MS
        self._chinese_mode = DEFAULT_CHINESE_MODE
        self._suppress_autocomplete = DEFAULT_SUPPRESS_AUTOCOMPLETE
        self._pair_map = PAIR_PRESETS[DEFAULT_PAIR_PRESET].copy()
        self._text = ""
        self._current_index = 0
        self._on_status_change = None   # 状态变化回调
        self._on_progress = None        # 进度回调
        self._is_running = False

    @property
    def is_running(self):
        return self._is_running

    @property
    def is_paused(self):
        return not self._pause_event.is_set()

    @property
    def delay_ms(self):
        return self._delay_ms

    @delay_ms.setter
    def delay_ms(self, value):
        self._delay_ms = max(10, min(500, value))

    @property
    def chinese_mode(self):
        return self._chinese_mode

    @chinese_mode.setter
    def chinese_mode(self, value):
        if value in (CHINESE_MODE_UNICODE, CHINESE_MODE_CLIPBOARD, CHINESE_MODE_SKIP):
            self._chinese_mode = value

    @property
    def suppress_autocomplete(self):
        return self._suppress_autocomplete

    @suppress_autocomplete.setter
    def suppress_autocomplete(self, value):
        self._suppress_autocomplete = bool(value)

    @property
    def pair_map(self):
        return self._pair_map

    @pair_map.setter
    def pair_map(self, value):
        """设置配对映射字典"""
        if isinstance(value, dict):
            self._pair_map = value

    def set_pair_preset(self, preset_name):
        """使用预设模板设置配对映射"""
        if preset_name in PAIR_PRESETS:
            self._pair_map = PAIR_PRESETS[preset_name].copy()

    def set_callbacks(self, on_status_change=None, on_progress=None):
        """设置回调函数"""
        self._on_status_change = on_status_change
        self._on_progress = on_progress

    def start(self, text):
        """开始逐字符输出"""
        if self._is_running:
            return False

        if not text.strip():
            self._notify_status("no_text")
            return False

        self._text = text
        self._current_index = 0
        self._stop_event.clear()
        self._pause_event.set()
        self._is_running = True

        self._thread = threading.Thread(target=self._typing_worker, daemon=True)
        self._thread.start()
        self._notify_status("typing")
        return True

    def pause(self):
        """暂停输出"""
        if self._is_running and not self.is_paused:
            self._pause_event.clear()
            self._notify_status("paused")

    def resume(self):
        """恢复输出"""
        if self._is_running and self.is_paused:
            self._pause_event.set()
            self._notify_status("typing")

    def toggle_pause(self):
        """切换暂停/继续"""
        if self.is_paused:
            self.resume()
        else:
            self.pause()

    def stop(self):
        """停止输出"""
        if self._is_running:
            self._stop_event.set()
            self._pause_event.set()  # 解除暂停以便线程退出
            self._is_running = False
            self._notify_status("ready")

    def _typing_worker(self):
        """子线程：逐字符输出"""
        self._typing_worker_char()

    def _typing_worker_char(self):
        """子线程：逐字符输出"""
        pair_stack = []
        current_pair_map = self._pair_map

        try:
            with ClipboardGuard() as guard:
                total = len(self._text)
                while self._current_index < total:
                    # 检查停止
                    if self._stop_event.is_set():
                        break

                    # 检查暂停
                    self._pause_event.wait()
                    if self._stop_event.is_set():
                        break

                    char = self._text[self._current_index]

                    # 输出字符
                    if char == "\n":
                        keyboard.send("enter")
                    elif char == "\t":
                        keyboard.send("tab")
                    elif char.isascii() and char.isprintable():
                        if self._suppress_autocomplete:
                            # === 三引号前瞻检测 ===
                            # 连续3个相同引号（""" 或 '''）时直接输入，不走配对逻辑
                            remaining = self._text[self._current_index:]
                            is_triple_quote = (
                                char in ('"', "'")
                                and len(remaining) >= 3
                                and remaining[:3] == char * 3
                            )

                            if is_triple_quote:
                                # 三引号：逐个输入，清掉过程中产生的配对
                                for i in range(3):
                                    keyboard.write(char, delay=0)
                                    time.sleep(0.02)
                                    keyboard.send("escape")
                                    time.sleep(0.01)
                                    # 第1个引号后编辑器会配对出右引号
                                    # 第2个引号会跳过配对的右引号
                                    # 第3个引号编辑器可能再配对
                                # 输入完三引号后，按 delete 清除可能多出的配对字符
                                keyboard.send("delete")
                                time.sleep(0.01)
                                keyboard.send("escape")
                                time.sleep(0.01)
                                # 如果之前栈里有对应的引号配对，也清掉
                                while pair_stack and pair_stack[-1] == char:
                                    pair_stack.pop()
                                self._current_index += 2  # 额外跳过2个（循环末尾还会+1）
                            elif pair_stack and char == pair_stack[-1]:
                                # 编辑器已自动插入了右半字符，按右箭头跳过
                                keyboard.send("right")
                                pair_stack.pop()
                                time.sleep(0.02)
                                keyboard.send("escape")
                                time.sleep(0.01)
                            else:
                                keyboard.write(char, delay=0)
                                if char in current_pair_map:
                                    pair_stack.append(current_pair_map[char])
                                time.sleep(0.02)
                                keyboard.send("escape")
                                time.sleep(0.01)
                        else:
                            keyboard.write(char, delay=0)
                    else:
                        # 非 ASCII 字符（中文等）
                        if self._chinese_mode == CHINESE_MODE_SKIP:
                            pass
                        elif self._chinese_mode == CHINESE_MODE_CLIPBOARD:
                            guard.paste_char(char)
                        else:
                            self._send_unicode_char(char)
                            if self._suppress_autocomplete:
                                time.sleep(0.02)
                                keyboard.send("escape")
                                time.sleep(0.01)

                    self._current_index += 1
                    self._notify_progress(self._current_index, total)
                    time.sleep(self._delay_ms / 1000.0)

        except Exception as e:
            print(f"输出引擎错误: {e}")
        finally:
            self._is_running = False
            if self._current_index >= len(self._text):
                self._notify_status("finished")
            else:
                self._notify_status("ready")

    @staticmethod
    def _send_unicode_char(char):
        """
        使用 Windows SendInput API 发送 Unicode 字符。
        通过 KEYEVENTF_UNICODE 标志直接发送任意 Unicode 字符，
        无需经过剪贴板。
        """
        KEYEVENTF_UNICODE = 0x0004
        KEYEVENTF_KEYUP = 0x0002
        INPUT_KEYBOARD = 1

        class KEYBDINPUT(ctypes.Structure):
            _fields_ = [
                ("wVk", ctypes.c_ushort),
                ("wScan", ctypes.c_ushort),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
            ]

        class INPUT(ctypes.Structure):
            class _INPUT_UNION(ctypes.Union):
                _fields_ = [("ki", KEYBDINPUT), ("padding", ctypes.c_byte * 64)]
            _fields_ = [
                ("type", ctypes.c_ulong),
                ("union", _INPUT_UNION),
            ]

        for code_point in char:
            scan_code = ord(code_point)
            # Key down
            inp_down = INPUT()
            inp_down.type = INPUT_KEYBOARD
            inp_down.union.ki.wVk = 0
            inp_down.union.ki.wScan = scan_code
            inp_down.union.ki.dwFlags = KEYEVENTF_UNICODE
            # Key up
            inp_up = INPUT()
            inp_up.type = INPUT_KEYBOARD
            inp_up.union.ki.wVk = 0
            inp_up.union.ki.wScan = scan_code
            inp_up.union.ki.dwFlags = KEYEVENTF_UNICODE | KEYEVENTF_KEYUP

            inputs = (INPUT * 2)(inp_down, inp_up)
            ctypes.windll.user32.SendInput(2, ctypes.byref(inputs), ctypes.sizeof(INPUT))
            time.sleep(0.01)

    def _notify_status(self, status):
        """通知状态变化"""
        if self._on_status_change:
            try:
                self._on_status_change(status)
            except Exception:
                pass

    def _notify_progress(self, current, total):
        """通知进度"""
        if self._on_progress:
            try:
                self._on_progress(current, total)
            except Exception:
                pass
