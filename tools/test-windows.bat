@echo off
title HYDRA TV - prueba en Windows (cierra esta ventana para detener)
cd /d "%~dp0..\config\includes.chroot"
set HYDRATV_APPS=%~dp0apps.windows.json
set HYDRATV_THEME=%CD%\etc\hydratv\theme.json
set HYDRATV_THEME_DIR=%CD%\etc\hydratv\theme
set HYDRATV_STORE=%CD%\etc\hydratv\store.json
set HYDRATV_WEB=%CD%\usr\share\hydratv\launcher
set PY=python
where python >nul 2>&1 || set PY=py
start "" cmd /c "timeout /t 2 >nul & start http://127.0.0.1:8765"
echo Servidor en http://127.0.0.1:8765  (no hagas clic dentro de esta ventana)
%PY% usr\local\lib\hydratv\shelld.py
pause
