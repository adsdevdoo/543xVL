word_regs	struc
	w_ds	dw	?		; di
	w_es	dw	?		; si
	w_bp	dw	?		; bp
	w_di	dw	?		; sp
	w_si	dw	?		; bx
	w_dx	dw	?		; dx
	w_cx	dw	?		; cx
	w_bx	dw	?		; ax
	w_ax	dw	?		; ax
	w_csip	dd	?		; return cs:ip
	w_flags dw	?		; pushed flags
word_regs	ends

byte_regs	struc
	b_ds	dw	?		; di
	b_es	dw	?		; si
	b_bp	dw	?		; bp
	b_di	dw	?		; bp
	b_si	dw	?		; sp
	b_dl	db	?		; bl
	b_dh	db	?		; bh
	b_cl	db	?		; dl
	b_ch	db	?		; dh
	b_bl	db	?		; dl
	b_bh	db	?		; dh
	b_al	db	?		; cl
	b_ah	db	?		; ch
	b_csip	dd	?
	b_flags dw	?
byte_regs	ends
