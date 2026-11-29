# -*- mode: python ; coding: utf-8 -*-
import os
from PyInstaller.utils.hooks import collect_all

root = os.path.abspath('.')
ctk_datas, ctk_binaries, ctk_hidden = collect_all('customtkinter')

a = Analysis(
    ['main.py'],
    pathex=[root],
    binaries=ctk_binaries,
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
    ] + ctk_datas,
    hiddenimports=[
        'arabic_reshaper',
        'bidi',
        'PIL._tkinter_finder',
        'customtkinter',
    ] + ctk_hidden,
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
    a.binaries,
    a.datas,
    [],
    name='Riaziyar',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    icon='assets/app.ico',
    version='file_version_info.txt',
)
