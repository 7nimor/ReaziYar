# -*- mode: python ; coding: utf-8 -*-
import os

root = os.path.abspath('.')

a = Analysis(
    ['main.py'],
    pathex=[root],
    binaries=[],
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
    ],
    hiddenimports=[
        'arabic_reshaper',
        'bidi',
    ],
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
