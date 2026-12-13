rem syntax= wildcard path1 path2 path3 path4 path5 path6 path7 path8
if "%1"=="" goto wilderror
if "%2"=="" goto end
  dir %2\%1 > %2\match.$$$
if "%3"=="" goto end
  dir %3\%1 > %3\match.$$$
if "%4"=="" goto end
  dir %4\%1 > %4\match.$$$
if "%5"=="" goto end
  dir %5\%1 > %5\match.$$$
if "%6"=="" goto end
  dir %6\%1 > %6\match.$$$
if "%7"=="" goto end
  dir %7\%1 > %7\match.$$$
if "%8"=="" goto end
  dir %8\%1 > %8\match.$$$
if "%9"=="" goto end
  dir %9\%1 > %9\match.$$$
goto end
:wilderror
  echo DOS wildcard must be included.
goto abort
:end
matchws %1 %2 %3 %4 %5 %6 %7 %8 %9
goto done
:abort
  echo Batch file aborted.
:done
