# -*- mode: python ; coding: utf-8 -*-
import os
from PyInstaller.utils.hooks import collect_all

root = os.path.abspath('.')
qt_datas, qt_binaries, qt_hidden = collect_all('PySide6')

a = Analysis(
    ['main.py'],
    pathex=[root],
    binaries=qt_binaries,
    datas=[
        ('app/data/curriculum.json', 'app/data'),
        ('app/data/questions.json', 'app/data'),
        ('app/data/sample_students.json', 'app/data'),
        ('assets/fonts/Vazirmatn-Regular.ttf', 'assets/fonts'),
        ('assets/fonts/Vazirmatn-Bold.ttf', 'assets/fonts'),
        ('assets/fonts/Vazirmatn.ttf', 'assets/fonts'),
        ('assets/stickers/star.png', 'assets/stickers'),
        ('assets/stickers/rocket.png', 'assets/stickers'),
        ('assets/stickers/trophy.png', 'assets/stickers'),
        ('assets/stickers/target.png', 'assets/stickers'),
        ('assets/stickers/books.png', 'assets/stickers'),
        ('assets/stickers/spark.png', 'assets/stickers'),
        ('assets/logo.png', 'assets'),
        ('assets/app.ico', 'assets'),
    ] + qt_datas,
    hiddenimports=[
        'arabic_reshaper',
        'bidi',
        'PySide6.QtWebEngineCore',
        'PySide6.QtWebEngineWidgets',
    ] + qt_hidden,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    [],
    name='Riaziyar',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon='assets/app.ico',
    version='file_version_info.txt',
    exclude_binaries=True,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name='Riaziyar',
)
