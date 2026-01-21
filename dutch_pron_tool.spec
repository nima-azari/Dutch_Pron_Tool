# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for Dutch Pronunciation Tool
This creates a standalone Windows executable with all dependencies bundled.
"""

import sys
import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Collect all data files from streamlit
streamlit_datas = collect_data_files('streamlit')
altair_datas = collect_data_files('altair')
plotly_datas = collect_data_files('plotly')

# Collect hidden imports for Streamlit and audio libraries
hidden_imports = [
    'streamlit',
    'streamlit.runtime.scriptrunner.magic_funcs',
    'streamlit.components.v1',
    'audio_recorder_streamlit',
    'whisper',
    'faster_whisper',
    'gtts',
    'pydub',
    'numpy',
    'soundfile',
    'rapidfuzz',
    'dotenv',
    'audioop_lts',
    'parselmouth',
    'fastdtw',
    'matplotlib',
    'scipy',
    'PIL',
    'pytz',
    'validators',
    'watchdog',
    'packaging',
    'altair',
    'pandas',
    'tornado',
    'click',
    'toml',
    'blinker',
    'cachetools',
    'gitpython',
    'protobuf',
    'pyarrow',
    'requests',
    'urllib3',
]

# Optionally include transformers/torch if using Wav2Vec2
# Uncomment if you have these dependencies enabled:
# hidden_imports += collect_submodules('transformers')
# hidden_imports += collect_submodules('torch')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        # Include all project modules
        ('logic', 'logic'),
        ('utils', 'utils'),
        ('assets', 'assets'),
        # Include streamlit data files
        *streamlit_datas,
        *altair_datas,
        *plotly_datas,
    ],
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Exclude unnecessary packages to reduce size
        'matplotlib.tests',
        'numpy.tests',
        'scipy.tests',
        'PIL.tests',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='DutchPronunciationTool',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,  # Compress executable (optional, can disable if causing issues)
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # Keep console for Streamlit server logs
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # Add icon path here if you have one: 'assets/icon.ico'
)
