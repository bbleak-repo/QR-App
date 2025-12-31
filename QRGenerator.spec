# -*- mode: python ; coding: utf-8 -*-

import sys
import os
from pathlib import Path

# Increase recursion limit for complex imports
sys.setrecursionlimit(5000)

block_cipher = None

a = Analysis(
    ['qr_app.py'],
    pathex=[os.getcwd()],
    binaries=[],
    datas=[],
    hiddenimports=[
        'PySide6',
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
        'PIL',
        'PIL.Image',
        'qrcode',
        'qrcode.image.pil',
        'qr_engine'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib',
        'scipy',
        'jupyter',
        'IPython',
        'notebook',
        'pandas',
        'numpy',
        'sklearn'
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(
    a.pure,
    a.zipped_data,
    cipher=block_cipher
)

# Platform-specific options
if sys.platform == 'darwin':
    # macOS
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name='QRGenerator',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,  # UPX not recommended on macOS
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=None  # Add icon path if available
    )

    app = BUNDLE(
        exe,
        name='QRGenerator.app',
        icon=None,  # Add icon path if available
        bundle_identifier='com.qrapp.generator',
        info_plist={
            'CFBundleName': 'QRGenerator',
            'CFBundleDisplayName': 'QR Code Generator',
            'CFBundleVersion': '1.0.0',
            'CFBundleShortVersionString': '1.0.0',
            'NSHighResolutionCapable': True,
            'NSRequiresAquaSystemAppearance': False,  # Support dark mode
        }
    )

elif sys.platform == 'win32':
    # Windows
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name='QRGenerator',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=['vcruntime140.dll', 'python3.dll', 'Qt6Core.dll', 'Qt6Gui.dll', 'Qt6Widgets.dll'],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=None,  # Add icon path if available
        version_file=None  # Add version file if needed
    )

else:
    # Linux and other platforms
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name='QRGenerator',
        debug=False,
        bootloader_ignore_signals=False,
        strip=True,
        upx=True,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=None  # Add icon path if available
    )