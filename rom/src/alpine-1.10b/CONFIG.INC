NOWARN PDC			; no warnings for pass dependent code

; BIOS CONFIGURATION FILE
NO		equ	0
YES		equ	1

IOMEM		equ	NO

RAM		equ	0		; bios types
ROM		equ	1

;
; Miscellaneous Options
;
DEBUG		equ	NO		; print int 10 calls to com port

;
; option values
;
On_Byte		equ	1		; alignment boundaries
On_Word		equ	2
On_DWord	equ	4


include		oemdef.inc

WARN					; enable warning level 2

