	INCLUDE PAGE.INC
	SUBTTL	VGA BIOS Module M
;****************************************************************
;
;	$Workfile:   vgam.asm  $
; 
; 	Copyright 1989, 1990 Quadtel Corporation.
; 	All rights reserved.
; 
;	Contents:
;	This module contains the end label and '0' filler code
;
; 	Modification History:
; 	$Log:   H:/vcs/vga/vgam.asv  $
;      
;         Rev 1.0   07 Aug 1991 08:53:14   jime
;      Initial check in to VCS.
;      
;
;****************************************************************

	.XLIST
	INCLUDE VGADATA.INC
	.LIST

	%OUT	Assembling VGA BIOS Module M

VGA_Segment SEGMENT PUBLIC BYTE

	PUBLIC	Module_End
	PUBLIC	Module_Stop

	ASSUME	CS:VGA_Segment
	ASSUME	DS:NOTHING
	ASSUME	ES:NOTHING

;****************************************************************

Module_Stop	LABEL	BYTE

	DB	100 DUP (00H)			;Allocate space for font growth

Module_End	LABEL	BYTE

VGA_Segment ENDS

	END

