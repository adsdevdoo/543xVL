@echo off
if "%1." == "." goto error
@echo Spliting %1 into 256K.LEO and 128K.ODD
call split %1
del 256k.leo
del 128k.odd
copy /b tempevn + tempodd 256k.leo
ren tempodd 128k.odd
del tempevn
del temp
goto end
:error
@echo Command line parameters please!
@echo .
@echo Usage: MK5422 orginal-bin-file-name  [Enter]
:end

