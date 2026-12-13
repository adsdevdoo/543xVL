;
; Module <options.inc>
;

%LIST
 
	SCRIDX	equ	03c4h		; index port for scratch pad regs

;
;scratch pads
;
SCR_START	equ	009h		; first scratch pad
SCR_LEN		equ	2		; number of scratch pad registers

; scratch pad options
SP_OPT1		equ	009h
SP_OPT2		equ	00Ah
SP_OPT3		equ	014h
SP_OPT4		equ	015h

optcount = 0

;FORCE8_R	equ	SP_OPT2		; 1 bit	[0]
;FORCE8_M	equ	001h
;FORCE8_S	equ	000h
;FORCE8		=	optcount
;optcount = optcount+1

	ifdef (ALP_NEW)
MONTYPE_R	equ	SP_OPT4		; 3 bits [6:4]
MONTYPE_M	equ	070h
MONTYPE_S	equ	4
MONTYPE		=	optcount
optcount = optcount+1
	else	; (ALP_NEW)
MONTYPE_R	equ	SP_OPT1		; 3 bits [4:2]
MONTYPE_M	equ	01Ch
MONTYPE_S	equ	2
MONTYPE		=	optcount
optcount = optcount+1
	endif	; (ALP_NEW)

if (HIGHREFRESHVGA eq YES)
	ifdef (ALP_NEW)
HIGHREF_R	equ	SP_OPT2
HIGHREF_M	equ	001h   		; 1 bit [0]
HIGHREF_S	equ	0
HIGHREF		=	optcount
optcount = optcount+1
	else	; (ALP_NEW)
HIGHREF_R	equ	SP_OPT2
HIGHREF_M	equ	040h   		; 1 bit [6]
HIGHREF_S	equ	6
HIGHREF		=	optcount
optcount = optcount+1
	endif	; (ALP_NEW)
endif	;(HIGHREFRESHVGA eq YES)

ifdef	(ADD_NEW_MONTYPE)
	ifdef (ALP_NEW)

MONTYPE_VERT_R	equ	SP_OPT1		; 6 bits [7:2]
MONTYPE_VERT_M	equ	0FCh
MONTYPE_VERT_S	equ	002h
MONTYPE_VERT	=	optcount
optcount = optcount+1

MONTYPE_VERT1_R	equ	SP_OPT2		; 8 bits [7:0]
MONTYPE_VERT1_M	equ	0FFh
MONTYPE_VERT1_S	equ	000h
MONTYPE_VERT1	=	optcount
optcount = optcount+1

MEM_SIZE_R	EQU	SP_OPT4
MEM_SIZE_M	EQU	00FH
MEM_SIZE_S	EQU	0

	else	; (ALP_NEW)

MONTYPE_VERT_R	equ	SP_OPT1		; 6 bits [7:2]
MONTYPE_VERT_M	equ	0FCh
MONTYPE_VERT_S	equ	002h
MONTYPE_VERT	=	optcount
optcount = optcount+1
	endif	; (ALP_NEW)
endif	;(ADD_NEW_MONTYPE)

%NOLIST

