import os
import sys

import customtkinter as ctk
from customtkinter import FontManager

from app.helper import BASE_DIR, WRITE_DIR, fa, to_fa_digits


COLORS = {
    'bg': '#E8F6F8',
    'card': '#FFFFFF',
    'primary': '#0E8A8A',
    'primary_dark': '#0A6B6B',
    'accent': '#F4A261',
    'accent2': '#2A9D8F',
    'danger': '#E76F51',
    'success': '#2A9D8F',
    'warn': '#E9C46A',
    'text': '#1D3557',
    'muted': '#5C6B7A',
    'weak': '#E76F51',
    'mid': '#E9C46A',
    'strong': '#2A9D8F',
    'bar_bg': '#D7EEF0',
}

FONT_FAMILY = 'Vazirmatn'
_FONT_READY = False


def _font_candidates():
    names = (
        'Vazirmatn-Regular.ttf',
        'Vazirmatn-Bold.ttf',
        'Vazirmatn.ttf',
    )
    dirs = [
        os.path.join(BASE_DIR, 'assets', 'fonts'),
        os.path.join(WRITE_DIR, 'fonts'),
        os.path.join(WRITE_DIR, 'assets', 'fonts'),
    ]
    if getattr(sys, 'frozen', False):
        dirs.append(os.path.join(os.path.dirname(sys.executable), 'fonts'))
    if sys.platform == 'win32':
        local = os.environ.get('LOCALAPPDATA', '')
        if local:
            dirs.append(os.path.join(local, 'Microsoft', 'Windows', 'Fonts'))
    paths = []
    seen = set()
    for folder in dirs:
        if not folder or not os.path.isdir(folder):
            continue
        for name in names:
            path = os.path.join(folder, name)
            if os.path.exists(path) and path not in seen:
                seen.add(path)
                paths.append(path)
    return paths


def _register_windows_font(path):
    if sys.platform != 'win32' or not os.path.exists(path):
        return
    try:
        import ctypes
        ctypes.windll.gdi32.AddFontResourceExW(os.path.abspath(path), 0x10, 0)
    except Exception:
        pass


def setup_theme():
    global _FONT_READY
    ctk.set_appearance_mode('light')
    ctk.set_default_color_theme('green')
    FontManager.init_font_manager()
    loaded = False
    for path in _font_candidates():
        try:
            FontManager.load_font(path)
            loaded = True
        except Exception:
            pass
        _register_windows_font(path)
    _FONT_READY = loaded


def font(size=18, weight='normal'):
    families = [FONT_FAMILY, 'Vazirmatn', 'Tahoma', 'Segoe UI', 'Arial']
    for family in families:
        try:
            return ctk.CTkFont(family=family, size=size, weight=weight)
        except Exception:
            continue
    return ctk.CTkFont(size=size, weight=weight)


def t(text):
    return fa(text)


def tn(value):
    return fa(to_fa_digits(value))


def fa_lines(text):
    if text is None:
        return ''
    return '\n'.join(fa(line) if line.strip() else line for line in str(text).split('\n'))


def label_color(label):
    if label == 'ضعیف':
        return COLORS['weak']
    if label == 'متوسط':
        return COLORS['mid']
    return COLORS['strong']
