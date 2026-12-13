@echo off
if "%1." == "." goto error
copy %1 temp
romsplit
goto end
:error
@echo Command line parameters please!
@echo .
@echo Usage: split [path]VGAfile.bin [Enter]
:end
