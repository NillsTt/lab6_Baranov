#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Конфигурационный файл для файлового менеджера
"""

import os
from pathlib import Path

BASE_DIRECTORY = os.path.expanduser("~/FileManagerWorkspace")

MAX_READ_SIZE = 10 * 1024 * 1024

SUPPORTED_ENCODINGS = ['utf-8', 'cp1251', 'cp866', 'latin-1']

BINARY_EXTENSIONS = {'.exe', '.bin', '.dat', '.jpg', '.png', '.pdf', '.zip', '.tar', '.gz'}

SHOW_HIDDEN_FILES = False
CONFIRM_DELETE = True
PAGE_SIZE = 20

if not os.path.exists(BASE_DIRECTORY):
    os.makedirs(BASE_DIRECTORY, exist_ok=True)