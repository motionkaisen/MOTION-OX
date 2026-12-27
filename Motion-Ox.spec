# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['motion_ox_desktop.py'],
    pathex=[],
    binaries=[],
    datas=[('Motion-Ox.py', '.'), ('motion-ox-brand.png', '.'), ('motion-ox-icon.png', '.'), ('motion-ox-icon.ico', '.')],
    hiddenimports=[
        'base64', 'ctypes', 'html', 'io', 'json', 'os', 'pathlib', 're',
        'subprocess', 'sys', 'threading', 'time', 'urllib.error', 'urllib.parse',
        'urllib.request', 'uuid', 'wave', 'winsound',
    ],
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
    name='MOTION-OX',
    icon='motion-ox-icon.ico',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir='D:/Motion-Ox/Temp',
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
