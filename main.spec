# -*- mode: python ; coding: utf-8 -*-
block_cipher = None

import os

datas = []
for carpeta, subcarpetas, archivos in os.walk('assets'):
    for archivo in archivos:
        ruta_origen = os.path.join(carpeta, archivo)
        ruta_destino = carpeta  # mantiene subcarpetas
        datas.append((ruta_origen, ruta_destino))

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=datas,
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Pomodoro',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name='Pomodoro'
)