page		60,132
title		Template for .COM Programs
;		Keith H. Uhlin 

_text		segment	byte public 'code'
		assume	cs:_text,ds:_text,ss:_text	; and tell the assembler
		org	100h		; .coms start at 100h

xxxxx		proc	near
		public	xxxxx

		jmp	start		; skip over data

charset2	label	near
		include	cp850819.cst
start: 		
		
		mov	ah,19		; byte per character
		mov	al,0		; block to load
		mov	cx,255		; count of characters
		mov	dx,0		; starting character
		mov	bx,ax		; bytes and block
		push	ds
		pop	es
		lea	bp,charset2
		mov	ax,1110h	; user alpha font load
		int	10h

exit:  		mov	ax,4c00h    	; exit with errorlevel 0
		int	21h		; DOS call
xxxxx		endp
_text		ends
		end	xxxxx		; main entry point


