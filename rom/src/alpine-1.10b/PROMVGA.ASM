	INCLUDE PAGE.INC
	SUBTTL	VGA BIOS Start Module
;****************************************************************
;
;	$Workfile:   promvga.asm  $
; 
; 	Copyright 1989, 1990 Quadtel Corporation.
; 	All rights reserved.
; 
;	Contents:
;	Sets starting address for ROM image.
;
; 	Modification History:
;      
;
;****************************************************************

	.XLIST
	INCLUDE VGADATA.INC
	.LIST

	%OUT	Assembling VGA BIOS Module PROMVGA

VGA_Segment SEGMENT PUBLIC BYTE

	ASSUME	CS:VGA_Segment
	ASSUME	DS:NOTHING
	ASSUME	ES:NOTHING

root_bgn	proc	near
		public	root_bgn

		org	0000h		; for rom images

root_bgn	endp
VGA_Segment 	ENDS
		end	root_bgn
