@echo off
set BSK_AUTO_START=1
"C:\Users\Admin\.local\bin\bsk.exe" daemon start --foreground > "C:\Users\Admin\.dsh\bsk-daemon.log" 2>&1
exit /b %ERRORLEVEL%
