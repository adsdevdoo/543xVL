	INCLUDE PAGE.INC
	SUBTTL	VGA BIOS Module 8x8
;****************************************************************
;
;	$Workfile:   vga8x8.asm  $
;
;	Copyright 1989, 1990 Quadtel Corporation.
;	All rights reserved.
;
;	Contents:
;	This module contains the VGA BIOS 8x8 character font.
;
;	Modification History:
;	$Log:   M:/vcs/vga/vga8x8.asv  $
;      
;         Rev 1.0   13 Jul 1991 12:30:14   dale
;      Initial revision.
;****************************************************************

	.XLIST
	INCLUDE VGADATA.INC
	.LIST

	%OUT	Assembling VGA BIOS Module 8x8

VGA_Segment SEGMENT PUBLIC BYTE

	PUBLIC	C8x8_Character_Set
	PUBLIC	C8x8_Character_Set_High

	ASSUME	CS:VGA_Segment
	ASSUME	DS:NOTHING
	ASSUME	ES:NOTHING

BEGIN = $
;****************************************************************
;   This is the 8x8 bit character set
;****************************************************************
comment %
IF ($-BEGIN) MOD 16
	ORG	($-BEGIN)+16-(($-BEGIN) MOD 16) + F8x8
ELSE
	ORG	($-BEGIN) + F8x8
ENDIF
%

C8x8_Character_Set LABEL WORD
C8x8_Character_Set_High EQU WORD PTR $ + 1024
	INCLUDE C8x8SET.INC

;****************************************************************

VGA_Segment ENDS

	END
