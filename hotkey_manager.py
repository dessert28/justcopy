# -*- coding: utf-8 -*-
"""
JustCopy - 全局热键管理模块
负责注册和注销全局热键
"""

import keyboard
from config import HOTKEY_START_STOP, HOTKEY_EMERGENCY_STOP


class HotkeyManager:
    """全局热键管理器"""

    def __init__(self):
        self._hooks = []
        self._on_toggle = None       # F9 回调：切换开始/暂停/继续
        self._on_stop = None         # Esc 回调：紧急停止

    def set_callbacks(self, on_toggle=None, on_stop=None):
        """
        设置热键回调函数
        :param on_toggle: F9 按下时调用
        :param on_stop: Esc 按下时调用
        """
        self._on_toggle = on_toggle
        self._on_stop = on_stop

    def register(self):
        """注册全局热键"""
        self.unregister()  # 先清理

        if self._on_toggle:
            hook1 = keyboard.on_press_key(
                HOTKEY_START_STOP,
                lambda e: self._on_toggle(),
                suppress=False
            )
            self._hooks.append(hook1)

        if self._on_stop:
            hook2 = keyboard.on_press_key(
                HOTKEY_EMERGENCY_STOP,
                lambda e: self._on_stop(),
                suppress=False
            )
            self._hooks.append(hook2)

    def unregister(self):
        """注销所有已注册的热键"""
        for hook in self._hooks:
            try:
                keyboard.unhook(hook)
            except Exception:
                pass
        self._hooks.clear()

    def __del__(self):
        self.unregister()
