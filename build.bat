@echo off
echo Building standalone executable...
cd /d "%~dp0"

:: Check if pyinstaller is available, if not install it
where pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

:: Create spec file if not exists
if not exist analise-contratos.spec (
    echo Creating spec file...
    (
        echo # -*- mode: python ; coding: utf-8 -*-
        echo block_cipher = None
        echo a = Analysis(
        echo     ['backend\main.py'],
        echo     pathex=['.'],
        echo     binaries=[],
        echo     datas=[
        echo         ('backend\database\clausulas.json', 'database'),
        echo         ('backend\pdf_reader\extractor.py', 'pdf_reader'),
        echo         ('backend\ia\resumo.py', 'ia'),
        echo         ('backend\ia\analise_clausulas.py', 'ia'),
        echo         ('frontend\templates\index.html', 'templates'),
        echo         ('frontend\static\style.css', 'static'),
        echo     ],
        echo     hiddenimports=[],
        echo     hookspath=[],
        echo     runtime_hooks=[],
        echo     excludes=[],
        echo     win_no_prefer_redirects=False,
        echo     win_private_assemblies=False,
        echo     cipher=block_cipher,
        echo )
        echo pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
        echo exe = EXE(
        echo     pyz,
        echo     a.scripts,
        echo     [],
        echo     exclude_binaries=True,
        echo     name='analise-contratos',
        echo     debug=False,
        echo     bootloader_ignore_signals=False,
        echo     strip=False,
        echo     upx=True,
        echo     console=False,  // Set to True if you want console window
        echo     disable_windowed_traceback=False,
        echo     target_arch=None,
        echo     codesign_identity=None,
        echo     entitlements_file=None,
        echo )
        echo coll = COLLECT(
        echo     exe,
        echo     a.binaries,
        echo     a.zipfiles,
        echo     a.datas,
        echo     strip=False,
        echo     upx=True,
        echo     name='analise-contratos',
        echo )
    ) > analise-contratos.spec
)

:: Build the executable
pyinstaller --clean analise-contratos.spec

echo.
echo Build complete! Executable is in dist\analise-contratos\analise-contratos.exe
echo.
pause