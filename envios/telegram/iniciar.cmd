@echo off
setlocal
pushd "%~dp0..\.." || exit /b 1
python -B -u -m envios.telegram atender --asistente %*
set "resultado=%errorlevel%"
popd
exit /b %resultado%
