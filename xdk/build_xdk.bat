@echo off
rem Compila default.xex. Precisa do Xbox 360 XDK instalado (variavel XEDK).
setlocal
if "%XEDK%"=="" (echo ERRO: XDK nao encontrado. A variavel XEDK nao existe. & exit /b 1)
cd /d "%~dp0.."
if not exist build\xdk mkdir build\xdk
set "PATH=%XEDK%\bin\win32;%PATH%"
set "INCLUDE=%XEDK%\include\xbox"
set "LIB=%XEDK%\lib\xbox"
cl /nologo /O2 /MT /EHsc /W3 /D _XBOX /D NDEBUG /Fobuild\xdk\ src\app.cpp src\net.cpp src\main_xdk.cpp /Febuild\xdk\claude360.exe /link xapilib.lib d3d9.lib d3dx9.lib xgraphics.lib xnet.lib xboxkrnl.lib
if errorlevel 1 exit /b 1
imagexex /nologo /out:build\xdk\default.xex build\xdk\claude360.exe
if errorlevel 1 exit /b 1
copy /y config.example.txt build\xdk\config.txt >nul
echo OK: build\xdk\default.xex
