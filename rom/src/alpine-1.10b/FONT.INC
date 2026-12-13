;
; Font Equates and Conditionals 
;
   font_ctl	struc
	font_off	dw	?	; font offset
	font_seg	dw	?	; font segment
   font_ctl	ends

			cnt = 0
N8x14		equ	cnt*(type font_ctl)
			cnt = cnt + 1
N8x8		equ	cnt*(type font_ctl)
			cnt = cnt + 1
N8x8H		equ	cnt*(type font_ctl)
			cnt = cnt + 1
N8x14S		equ	cnt*(type font_ctl)
			cnt = cnt + 1
N8x16		equ	cnt*(type font_ctl)
			cnt = cnt + 1
N8x16S		equ	cnt*(type font_ctl)
			cnt = cnt + 1

if BOLD_Text eq YES
B8x16		equ	cnt*(type font_ctl)
			cnt = cnt + 1
endif

NUM_FONTS	equ	cnt

N8x19		equ	cnt*(type font_ctl)
			cnt = cnt + 1
B8x19		equ	cnt*(type font_ctl)
			cnt = cnt + 1
