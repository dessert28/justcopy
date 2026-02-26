# -*- coding: utf-8 -*-
"""
JustCopy - GUI 界面模块
基于 tkinter 构建主窗口
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
from config import (
    WINDOW_TITLE, WINDOW_WIDTH, WINDOW_HEIGHT,
    WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT,
    DEFAULT_DELAY_MS, MIN_DELAY_MS, MAX_DELAY_MS,
    STATUS_READY, STATUS_TYPING, STATUS_PAUSED,
    STATUS_FINISHED, STATUS_NO_TEXT,
    DEFAULT_CHINESE_MODE,
    CHINESE_MODE_UNICODE, CHINESE_MODE_CLIPBOARD, CHINESE_MODE_SKIP,
    DEFAULT_SUPPRESS_AUTOCOMPLETE,
    PAIR_PRESETS, DEFAULT_PAIR_PRESET,
)
from typer_engine import TyperEngine
from hotkey_manager import HotkeyManager


class MainWindow:
    """主窗口"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.root.attributes("-topmost", True)

        # 引擎和热键管理器
        self.engine = TyperEngine()
        self.hotkey_mgr = HotkeyManager()

        # 构建 UI
        self._build_ui()

        # 绑定回调
        self.engine.set_callbacks(
            on_status_change=self._on_status_change,
            on_progress=self._on_progress,
        )
        self.hotkey_mgr.set_callbacks(
            on_toggle=self._on_toggle,
            on_stop=self._on_stop,
        )
        self.hotkey_mgr.register()

        # 窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ===================== UI 构建 =====================

    def _build_ui(self):
        """构建所有 UI 组件"""
        # ---------- 顶部工具栏 ----------
        toolbar = ttk.Frame(self.root, padding=5)
        toolbar.pack(fill=tk.X)

        # 速度标签与滑块
        ttk.Label(toolbar, text="速度(ms):").pack(side=tk.LEFT)

        self.delay_var = tk.IntVar(value=DEFAULT_DELAY_MS)
        self.delay_slider = ttk.Scale(
            toolbar,
            from_=MIN_DELAY_MS,
            to=MAX_DELAY_MS,
            orient=tk.HORIZONTAL,
            variable=self.delay_var,
            command=self._on_delay_change,
            length=200,
        )
        self.delay_slider.pack(side=tk.LEFT, padx=(5, 5))

        self.delay_label = ttk.Label(toolbar, text=f"{DEFAULT_DELAY_MS} ms")
        self.delay_label.pack(side=tk.LEFT)

        # 分隔符
        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, padx=10, fill=tk.Y)

        # 抑制自动补全
        self.suppress_var = tk.BooleanVar(value=DEFAULT_SUPPRESS_AUTOCOMPLETE)
        self.suppress_check = ttk.Checkbutton(
            toolbar,
            text="抑制自动补全(编辑器)",
            variable=self.suppress_var,
            command=self._on_suppress_change,
        )
        self.suppress_check.pack(side=tk.LEFT)

        # ---------- 第二行工具栏：配对预设 + 中文模式 ----------
        toolbar2 = ttk.Frame(self.root, padding=(5, 0, 5, 5))
        toolbar2.pack(fill=tk.X)

        # 配对预设下拉框
        ttk.Label(toolbar2, text="配对预设:").pack(side=tk.LEFT)
        self.pair_preset_var = tk.StringVar(value=DEFAULT_PAIR_PRESET)
        preset_names = list(PAIR_PRESETS.keys())
        self.pair_combo = ttk.Combobox(
            toolbar2,
            textvariable=self.pair_preset_var,
            values=preset_names,
            state="readonly",
            width=10,
        )
        self.pair_combo.pack(side=tk.LEFT, padx=(5, 0))
        self.pair_combo.bind("<<ComboboxSelected>>", self._on_pair_preset_change)

        # 自定义配对编辑
        ttk.Label(toolbar2, text="自定义:").pack(side=tk.LEFT, padx=(10, 0))
        self.pair_custom_var = tk.StringVar(
            value=self._pair_map_to_str(PAIR_PRESETS[DEFAULT_PAIR_PRESET])
        )
        self.pair_custom_entry = ttk.Entry(
            toolbar2,
            textvariable=self.pair_custom_var,
            width=28,
        )
        self.pair_custom_entry.pack(side=tk.LEFT, padx=(5, 0))
        self.pair_custom_entry.bind("<Return>", self._on_pair_custom_apply)

        self.pair_apply_btn = ttk.Button(
            toolbar2, text="应用", width=4,
            command=lambda: self._on_pair_custom_apply(None),
        )
        self.pair_apply_btn.pack(side=tk.LEFT, padx=(3, 0))

        # 置顶按钮
        self.topmost_var = tk.BooleanVar(value=True)
        self.topmost_check = ttk.Checkbutton(
            toolbar2,
            text="窗口置顶",
            variable=self.topmost_var,
            command=self._on_topmost_toggle,
        )
        self.topmost_check.pack(side=tk.RIGHT)

        # ---------- 第三行工具栏：中文模式 ----------
        toolbar3 = ttk.Frame(self.root, padding=(5, 0, 5, 5))
        toolbar3.pack(fill=tk.X)

        ttk.Label(toolbar3, text="中文处理:").pack(side=tk.LEFT)

        self.chinese_mode_var = tk.StringVar(value=DEFAULT_CHINESE_MODE)
        modes = [
            ("Unicode输入(推荐)", CHINESE_MODE_UNICODE),
            ("剪贴板粘贴", CHINESE_MODE_CLIPBOARD),
            ("跳过中文", CHINESE_MODE_SKIP),
        ]
        for text, value in modes:
            rb = ttk.Radiobutton(
                toolbar3,
                text=text,
                variable=self.chinese_mode_var,
                value=value,
                command=self._on_chinese_mode_change,
            )
            rb.pack(side=tk.LEFT, padx=(8, 0))

        # ---------- 文本输入区 ----------
        text_frame = ttk.LabelFrame(self.root, text="输入文本（粘贴或手动输入）", padding=5)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=(0, 5))

        self.text_area = scrolledtext.ScrolledText(
            text_frame,
            wrap=tk.WORD,
            font=("Microsoft YaHei UI", 11),
            undo=True,
        )
        self.text_area.pack(fill=tk.BOTH, expand=True)

        # ---------- 按钮区 ----------
        btn_frame = ttk.Frame(self.root, padding=5)
        btn_frame.pack(fill=tk.X)

        self.btn_start = ttk.Button(btn_frame, text="▶ 开始 (F9)", command=self._on_toggle)
        self.btn_start.pack(side=tk.LEFT, padx=(0, 5))

        self.btn_stop = ttk.Button(btn_frame, text="■ 停止 (F10)", command=self._on_stop)
        self.btn_stop.pack(side=tk.LEFT, padx=(0, 5))

        self.btn_clear = ttk.Button(btn_frame, text="清空文本", command=self._on_clear)
        self.btn_clear.pack(side=tk.LEFT)

        # 进度条
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(
            btn_frame,
            variable=self.progress_var,
            maximum=100,
            length=150,
        )
        self.progress_bar.pack(side=tk.RIGHT, padx=(5, 0))

        ttk.Label(btn_frame, text="进度:").pack(side=tk.RIGHT)

        # ---------- 状态栏 ----------
        status_frame = ttk.Frame(self.root, padding=(5, 2))
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)

        self.status_var = tk.StringVar(value=STATUS_READY)
        self.status_label = ttk.Label(
            status_frame,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W,
        )
        self.status_label.pack(fill=tk.X)

    # ===================== 事件处理 =====================

    def _on_toggle(self):
        """F9 按下 / 点击开始按钮"""
        if not self.engine.is_running:
            text = self.text_area.get("1.0", tk.END).rstrip("\n")
            # 启动前给一个短延迟，让用户切换窗口
            self.status_var.set("将在 1 秒后开始输出，请切换到目标窗口...")
            self.root.update()
            self.root.after(1000, lambda: self.engine.start(text))
        else:
            self.engine.toggle_pause()

    def _on_stop(self):
        """Esc 按下 / 点击停止按钮"""
        self.engine.stop()

    def _on_clear(self):
        """清空文本"""
        self.text_area.delete("1.0", tk.END)
        self.progress_var.set(0)

    def _on_delay_change(self, value):
        """速度滑块变化"""
        delay = int(float(value))
        self.engine.delay_ms = delay
        self.delay_label.config(text=f"{delay} ms")

    def _on_chinese_mode_change(self):
        """切换中文处理模式"""
        self.engine.chinese_mode = self.chinese_mode_var.get()

    def _on_suppress_change(self):
        """切换抑制自动补全"""
        self.engine.suppress_autocomplete = self.suppress_var.get()

    def _on_pair_preset_change(self, event=None):
        """切换配对预设"""
        preset_name = self.pair_preset_var.get()
        self.engine.set_pair_preset(preset_name)
        # 同步更新自定义框
        self.pair_custom_var.set(
            self._pair_map_to_str(PAIR_PRESETS.get(preset_name, {}))
        )

    def _on_pair_custom_apply(self, event):
        """应用自定义配对设置"""
        text = self.pair_custom_var.get().strip()
        pair_map = self._str_to_pair_map(text)
        self.engine.pair_map = pair_map
        # 切换预设为“自定义”状态
        self.pair_preset_var.set("")

    @staticmethod
    def _pair_map_to_str(pair_map):
        """配对映射转为显示字符串，如  \":\"  ':' (:) \"\"\":\"\"\"  """
        parts = []
        for left, right in pair_map.items():
            parts.append(f"{left}:{right}")
        return " ".join(parts)

    @staticmethod
    def _str_to_pair_map(text):
        """
        解析配对字符串，支持单字符和多字符配对。
        格式：左:右  用空格分隔
        例如：\":\" ':' (:) {:} \"\"\":\"\"\" ''':'''
        """
        pair_map = {}
        for item in text.split():
            item = item.strip()
            if not item:
                continue
            # 找到分隔符 : 的位置（从第一个字符之后找）
            colon_pos = item.find(':', 1)
            if colon_pos > 0 and colon_pos < len(item) - 0:
                left = item[:colon_pos]
                right = item[colon_pos + 1:]
                if left and right:
                    pair_map[left] = right
        return pair_map

    def _on_topmost_toggle(self):
        """切换窗口置顶"""
        self.root.attributes("-topmost", self.topmost_var.get())

    def _on_status_change(self, status):
        """引擎状态变化回调（可能在子线程中调用）"""
        status_map = {
            "ready": STATUS_READY,
            "typing": STATUS_TYPING,
            "paused": STATUS_PAUSED,
            "finished": STATUS_FINISHED,
            "no_text": STATUS_NO_TEXT,
        }
        text = status_map.get(status, STATUS_READY)
        self.root.after(0, lambda: self.status_var.set(text))

    def _on_progress(self, current, total):
        """引擎进度回调（可能在子线程中调用）"""
        if total > 0:
            pct = (current / total) * 100
            self.root.after(0, lambda: self.progress_var.set(pct))

    def _on_close(self):
        """窗口关闭"""
        self.engine.stop()
        self.hotkey_mgr.unregister()
        self.root.destroy()

    # ===================== 启动 =====================

    def run(self):
        """启动主循环"""
        self.root.mainloop()
