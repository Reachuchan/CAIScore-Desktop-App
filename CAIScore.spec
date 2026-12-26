# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['caiscore_desktop_app.py'],
    pathex=[],
    binaries=[],
    datas=[('caiscore_source', 'caiscore_source'), ('sample_data', 'sample_data'), ('assets', 'assets'), ('caiscore_predict_cli.R', '.')],
    hiddenimports=[],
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
    name='CAIScore',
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
    icon=['assets\\liver_icon.ico'],
)

