# -*- mode: python ; coding: utf-8 -*-
import os

root = os.path.abspath('.')

a = Analysis(
    ['setup_main.py'],
    pathex=[root],
    binaries=[],
    datas=[
        ('dist/Riaziyar.exe', '.'),
        ('assets/app.ico', '.'),
        ('assets/logo.png', '.'),
    ],
    hiddenimports=[],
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
    name='Riaziyar-Setup',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    icon='assets/app.ico',
    version='file_version_info.txt',
)
