# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['pet\\main.py'],
    pathex=['c:\\Users\\roxyr\\.gemini\\antigravity-ide\\scratch\\project-paws'],
    binaries=[],
    datas=[('pet/data', 'pet/data')],
    hiddenimports=['pet', 'pet.core', 'pet.core.pet', 'pet.core.brain', 'pet.core.stats', 'pet.core.save', 'pet.core.animation', 'pet.ui', 'pet.ui.desktop', 'pet.ui.bubble', 'pet.ui.menu'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='ProjectPaws',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['pet\\data\\app_icon.ico'],
)
