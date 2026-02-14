@echo off
cd /d "%~dp0"
echo Starting file system watcher...
python -c "from watchers.filesystem_watcher import start_watcher_dog; start_watcher_dog()"
pause