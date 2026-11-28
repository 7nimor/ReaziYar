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
        ('assets/logo.png', 'assets'),
        ('assets/app.ico', 'assets'),
        ('webapp.py', '.'),
    ],
    hiddenimports=[
        'arabic_reshaper',
        'bidi',
        'flask',
        'jinja2',
        'werkzeug',
        'werkzeug.serving',
        'click',
        'itsdangerous',
        'markupsafe',
        'webapp',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['customtkinter'],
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
