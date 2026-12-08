@echo off
setlocal EnableDelayedExpansion

set "PROJECT_ROOT=%~dp0"
if "%PROJECT_ROOT:~-1%"=="\" set "PROJECT_ROOT=%PROJECT_ROOT:~0,-1%"
cd /d "%PROJECT_ROOT%"

echo =============================================
echo   KisanLeaf AI - Crop Disease Detection
echo =============================================

REM --- 1. Locate Node.js / npm.cmd ---
set "NODE_DIR="
where npm.cmd >nul 2>&1
if %errorlevel%==0 (
    for /f "delims=" %%I in ('where npm.cmd') do (
        if not defined NODE_DIR set "NODE_DIR=%%~dpI"
    )
)
if not defined NODE_DIR if exist "C:\Program Files\nodejs\npm.cmd" set "NODE_DIR=C:\Program Files\nodejs"
if not defined NODE_DIR if exist "C:\Program Files (x86)\nodejs\npm.cmd" set "NODE_DIR=C:\Program Files (x86)\nodejs"
if not defined NODE_DIR if exist "%LOCALAPPDATA%\Programs\nodejs\npm.cmd" set "NODE_DIR=%LOCALAPPDATA%\Programs\nodejs"
if not defined NODE_DIR (
    for /d %%D in ("%USERPROFILE%\nodejs-dist\node-*") do (
        if exist "%%~fD\npm.cmd" set "NODE_DIR=%%~fD"
    )
)

if not defined NODE_DIR (
    where winget >nul 2>&1
    if %errorlevel%==0 (
        echo [1/4] Node.js not found. Installing Node.js LTS via winget...
        winget install -e --id OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements
        if exist "C:\Program Files\nodejs\npm.cmd" set "NODE_DIR=C:\Program Files\nodejs"
    )
)

if not defined NODE_DIR (
    echo [ERROR] Node.js was not found.
    echo Please install Node.js LTS from https://nodejs.org/ and run run_app.bat again.
    pause
    exit /b 1
)

if "%NODE_DIR:~-1%"=="\" set "NODE_DIR=%NODE_DIR:~0,-1%"
set "PATH=%NODE_DIR%;%PATH%"
echo [OK] Node.js: "%NODE_DIR%"

REM --- 2. Locate Python 3.10 - 3.12 (preferred for TensorFlow) ---
set "PY_EXE="
where py >nul 2>&1
if %errorlevel%==0 (
    for %%V in (-3.12 -3.11 -3.10) do (
        if not defined PY_EXE (
            for /f "delims=" %%P in ('py %%V -c "import sys; print(sys.executable)" 2^>nul') do (
                set "PY_EXE=%%P"
            )
        )
    )
)

if not defined PY_EXE (
    for %%D in (
        "%LOCALAPPDATA%\Programs\Python\Python312"
        "%LOCALAPPDATA%\Programs\Python\Python311"
        "%LOCALAPPDATA%\Programs\Python\Python310"
        "C:\Program Files\Python312"
        "C:\Program Files\Python311"
        "C:\Program Files\Python310"
        "C:\Python312"
        "C:\Python311"
        "C:\Python310"
    ) do (
        if not defined PY_EXE if exist "%%~fD\python.exe" set "PY_EXE=%%~fD\python.exe"
    )
)

if not defined PY_EXE (
    where python >nul 2>&1
    if %errorlevel%==0 (
        for /f "delims=" %%P in ('python -c "import sys; v=(sys.version_info.major,sys.version_info.minor); print(sys.executable if v in ((3,10),(3,11),(3,12)) else '')" 2^>nul') do (
            if not "%%P"=="" set "PY_EXE=%%P"
        )
    )
)

REM --- Auto-install Python 3.11.9 if not found ---
if not defined PY_EXE (
    where winget >nul 2>&1
    if %errorlevel%==0 (
        echo [2/4] Installing Python 3.11 via winget...
        winget install -e --id Python.Python.3.11 --accept-source-agreements --accept-package-agreements
        if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
        if not defined PY_EXE if exist "C:\Program Files\Python311\python.exe" set "PY_EXE=C:\Program Files\Python311\python.exe"
    )
)

if not defined PY_EXE (
    set "PY_ARCH=amd64"
    if /i "%PROCESSOR_ARCHITECTURE%"=="ARM64" set "PY_ARCH=arm64"
    set "PY_URL=https://www.python.org/ftp/python/3.11.9/python-3.11.9-!PY_ARCH!.exe"
    set "PY_INSTALLER=%TEMP%\python-3.11.9-!PY_ARCH!.exe"
    echo [2/4] Downloading Python 3.11.9 from python.org...
    "%SystemRoot%\System32\curl.exe" -fSL --retry 3 -o "!PY_INSTALLER!" "!PY_URL!"
    if exist "!PY_INSTALLER!" (
        echo [2/4] Installing Python 3.11.9 ^(please wait ~30 seconds^)...
        start /wait "" "!PY_INSTALLER!" /passive InstallAllUsers=0 PrependPath=1 Include_test=0
        if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" set "PY_EXE=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
        if not defined PY_EXE if exist "C:\Program Files\Python311\python.exe" set "PY_EXE=C:\Program Files\Python311\python.exe"
    )
)

REM --- Fallback: check Python 3.13+ if still not found (web backend works without TF) ---
set "PY_CORE_ONLY=0"
if not defined PY_EXE (
    for %%D in (
        "%LOCALAPPDATA%\Programs\Python\Python313"
        "%LOCALAPPDATA%\Programs\Python\Python314"
        "C:\Program Files\Python313"
        "C:\Program Files\Python314"
    ) do (
        if not defined PY_EXE if exist "%%~fD\python.exe" (
            set "PY_EXE=%%~fD\python.exe"
            set "PY_CORE_ONLY=1"
        )
    )
)
if not defined PY_EXE (
    where python >nul 2>&1
    if %errorlevel%==0 (
        for /f "delims=" %%P in ('python -c "import sys; print(sys.executable)" 2^>nul') do (
            if not "%%P"=="" (
                set "PY_EXE=%%P"
                set "PY_CORE_ONLY=1"
            )
        )
    )
)

if not defined PY_EXE (
    echo [ERROR] Python could not be located or installed automatically.
    echo Please install Python 3.11 from https://www.python.org/downloads/ and check "Add python.exe to PATH".
    pause
    exit /b 1
)

echo [OK] Python: "%PY_EXE%"

REM --- 3. Virtual environment & backend dependencies ---
if not exist "%PROJECT_ROOT%\.venv\Scripts\python.exe" (
    echo [2/4] Creating Python virtual environment...
    "%PY_EXE%" -m venv "%PROJECT_ROOT%\.venv"
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)

if "%PY_CORE_ONLY%"=="1" (
    "%PROJECT_ROOT%\.venv\Scripts\python.exe" -c "import fastapi, uvicorn, PIL, numpy, pytest, httpx" >nul 2>&1
    if errorlevel 1 (
        echo [2/4] Installing core FastAPI backend packages...
        "%PROJECT_ROOT%\.venv\Scripts\python.exe" -m pip install fastapi "uvicorn[standard]" python-multipart pydantic python-dotenv pillow numpy pytest httpx
        if errorlevel 1 (
            echo [ERROR] pip install failed.
            pause
            exit /b 1
        )
    )
) else (
    "%PROJECT_ROOT%\.venv\Scripts\python.exe" -c "import fastapi, uvicorn, PIL, numpy, tensorflow" >nul 2>&1
    if errorlevel 1 (
        echo [2/4] Installing backend + TensorFlow packages ^(first run may take a few minutes^)...
        "%PROJECT_ROOT%\.venv\Scripts\python.exe" -m pip install -r "%PROJECT_ROOT%\backend\requirements.txt"
        if errorlevel 1 (
            echo [WARN] Full install failed ^(possibly TensorFlow wheel unavailable^); installing core FastAPI backend packages...
            "%PROJECT_ROOT%\.venv\Scripts\python.exe" -m pip install fastapi "uvicorn[standard]" python-multipart pydantic python-dotenv pillow numpy pytest httpx
            if errorlevel 1 (
                echo [ERROR] pip install failed. Check your internet connection and output above.
                pause
                exit /b 1
            )
        )
    )
)

REM --- 4. Frontend dependencies ---
if not exist "%PROJECT_ROOT%\frontend\node_modules" (
    echo [3/4] Installing React frontend packages...
    pushd "%PROJECT_ROOT%\frontend"
    call npm.cmd install
    set "NPM_ERR=%errorlevel%"
    popd
    if not "%NPM_ERR%"=="0" (
        echo [ERROR] npm install failed.
        pause
        exit /b 1
    )
)

REM --- 5. Launch Backend & Frontend ---
echo [4/4] Starting Backend (port 8000) and Frontend (port 5173)...
start "KisanLeaf Backend" /D "%PROJECT_ROOT%" cmd /k ".\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000"
start "KisanLeaf Frontend" /D "%PROJECT_ROOT%\frontend" cmd /k "npm.cmd run dev"

echo Waiting for frontend server...
timeout /t 4 /nobreak >nul
start "" "http://localhost:5173"
echo Opened http://localhost:5173
