# -*- coding: utf-8 -*-
"""
JustCopy - 程序入口
将文本粘贴进去，按 F9 即可逐字符输出到目标窗口
"""

import sys
import os

# 确保项目目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui import MainWindow


def main():
    app = MainWindow()
    app.run()


if __name__ == "__main__":
    main()
