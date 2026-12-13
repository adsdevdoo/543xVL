md \release
del \release

cd 5422-046
del *.obj
make makefile
copy vga.* \release\5422-046.*
del *.obj
cd ..

cd 5422-0mb
del *.obj
make makefile
copy vga.* \release\5422-0mb.*
del *.obj
cd ..

cd 6205aa3c
del *.obj
make makefile
copy vga.* \release\6502aa3c.*
del *.obj
cd ..

cd ..
pkzip -aPr \release\clbios.zip *.* -X*.zip -X*.obj -X*.map -X*.sym -X*.rom -X*.exe -X*.bin cltools\*.*

