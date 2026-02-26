# -*- coding: utf-8 -*-
"""
JustCopy - 全局配置文件
"""

# ==================== 热键配置 ====================
HOTKEY_START_STOP = "F9"       # 开始/停止输出的热键
HOTKEY_EMERGENCY_STOP = "F10"  # 紧急停止热键

# ==================== 输出配置 ====================
DEFAULT_DELAY_MS = 50          # 默认每个字符之间的延迟（毫秒）
MIN_DELAY_MS = 10              # 最小延迟
MAX_DELAY_MS = 500             # 最大延迟

# ==================== 抑制自动补全 ====================
# 开启后，每输出一个字符后自动按 Esc 关闭编辑器自动补全弹窗
# 对配对字符，输出左半后编辑器会自动插入右半
# 当后续遇到对应的右半字符时，按右箭头跳过而非重复输入
DEFAULT_SUPPRESS_AUTOCOMPLETE = False

# ==================== 配对字符预设 ====================
PAIR_PRESETS = {
    "通用": {
        '"': '"', "'": "'", '(': ')', '{': '}', '[': ']', '`': '`',
    },
    "C/C++": {
        '"': '"', "'": "'", '(': ')', '{': '}', '[': ']', '<': '>',
    },
    "HTML/XML": {
        '"': '"', "'": "'", '(': ')', '{': '}', '[': ']', '<': '>', '`': '`',
    },
    "Python": {
        '"': '"', "'": "'", '(': ')', '{': '}', '[': ']',
    },
    "Markdown": {
        '"': '"', "'": "'", '(': ')', '{': '}', '[': ']', '`': '`', '*': '*', '_': '_', '~': '~',
    },
    "无配对": {},
}
DEFAULT_PAIR_PRESET = "通用"

# 默认配对映射（从预设取）
AUTO_PAIR_MAP = PAIR_PRESETS[DEFAULT_PAIR_PRESET].copy()
AUTO_PAIR_RIGHT_CHARS = set(AUTO_PAIR_MAP.values())

# ==================== 中文处理模式 ====================
# "unicode"   - 使用 SendInput UNICODE 方式输入（推荐，大多数程序支持）
# "clipboard" - 通过剪贴板逐字粘贴（兼容性更好，但会占用剪贴板）
# "skip"      - 跳过非 ASCII 字符
CHINESE_MODE_UNICODE = "unicode"
CHINESE_MODE_CLIPBOARD = "clipboard"
CHINESE_MODE_SKIP = "skip"
DEFAULT_CHINESE_MODE = CHINESE_MODE_UNICODE

# ==================== 窗口配置 ====================
WINDOW_TITLE = "JustCopy - 逐字符输出工具"
WINDOW_WIDTH = 500
WINDOW_HEIGHT = 400
WINDOW_MIN_WIDTH = 400
WINDOW_MIN_HEIGHT = 300

# ==================== 状态文本 ====================
STATUS_READY = "就绪 - 按 F9 开始输出"
STATUS_TYPING = "输出中... 按 F9 暂停 / F10 停止"
STATUS_PAUSED = "已暂停 - 按 F9 继续"
STATUS_FINISHED = "输出完成"
STATUS_NO_TEXT = "请先输入或粘贴文本"
