@if %1==p goto mkPCI
@if %1==P goto mkPCI
set p=%path%
set path=c:\sice;%path%
erase vcp.obj
make makefile
@goto end

:mkPCI
set p=%path%
set path=c:\sice;%path%
erase vcp.obj
make OPT0=PCI CHTYPE=_PCI makefile

:end
set path=%p%
set p=
