@echo off
REM ====================================================
REM 3D Fashion Model System - Windows Startup Script
REM ====================================================
REM Run this file to start everything!
REM ====================================================

title 3D Fashion Model System

echo.
echo ====================================================
echo   3D FASHION MODEL SYSTEM - STARTING UP
echo ====================================================
echo.

REM Check if mannequin_base.blend exists
if not exist "blender\assets\models\mannequin_base.blend" (
    echo [!] Base model not found!
    echo.
    echo First-time setup required:
    echo   1. Open Blender
    echo   2. File - Open - blender\scripts\setup_everything.py
    echo   3. Press Alt+P to run
    echo   4. Close Blender and run this script again
    echo.
    pause
    exit /b
)

echo [1/4] Creating directories...
if not exist "blender\assets\textures\uploaded" mkdir "blender\assets\textures\uploaded"
if not exist "blender\output\images" mkdir "blender\output\images"
if not exist "blender\output\videos" mkdir "blender\output\videos"

echo [2/4] Checking dependencies...

REM Check if node_modules exists
if not exist "server\node_modules" (
    echo      Installing server dependencies...
    cd server
    call npm install
    cd ..
)

if not exist "client\node_modules" (
    echo      Installing client dependencies...
    cd client
    call npm install
    cd ..
)

echo [3/4] Starting backend server...
start "Backend Server" cmd /k "cd server && npm run dev"

REM Wait a moment for server to start
timeout /t 3 /nobreak > nul

echo [4/4] Starting frontend dashboard...
start "Frontend Dashboard" cmd /k "cd client && npm run dev"

echo.
echo ====================================================
echo   SYSTEM STARTED!
echo ====================================================
echo.
echo   Dashboard: http://localhost:5173
echo   API:       http://localhost:5000
echo.
echo   How to use:
echo   1. Open http://localhost:5173 in your browser
echo   2. Upload fabric texture images
echo   3. Pick colors for each piece
echo   4. Select pose and drape
echo   5. Click "Generate Render"
echo   6. Download your image/video!
echo.
echo   Press any key to open the dashboard...
echo ====================================================

pause > nul
start http://localhost:5173
