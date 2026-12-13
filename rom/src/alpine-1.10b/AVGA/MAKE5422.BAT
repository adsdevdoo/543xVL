md \release
del \release
rem md \release\5422
rem md \release\5422\0
rem md \release\5422\0\release
rem md \release\5422\0\release\bin
rem md \release\5422\0\release\source
rem md \release\5422\0\beta
rem md \release\5422\0\beta\bin
rem md \release\5422\0\beta\source

cd 5422-046
del *.obj
make makefile
copy vga.* \release\5422\0\beta\bin\1001046e.*
copy vga.* \release\5422-046.*
cd ..

cd 5422-0mb
del *.obj
make makefile
copy vga.* \release\5422\0\beta\bin\10010mbd.*
copy vga.* \release\5422-0mb.*
cd ..

cd ..
pkzip -aPr \release\clbios.zip *.* -X*.zip -X*.obj -X*.map -X*.sym -X*.rom -X*.exe -X*.bin cltools\*.*
copy \release\clbios.zip \release\5422\0\beta\source\10010.zip


