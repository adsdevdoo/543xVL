	INCLUDE PAGE.INC
	SUBTTL	VGA BIOS Module 8x14
;****************************************************************
;
;	$Workfile:   vga8x14.asm  $
;
;	Copyright 1989, 1990 Quadtel Corporation.
;	All rights reserved.
;
;	Contents:
;	This module contains the VGA BIOS 8x14 character font
;
;	Modification History:
;	$Log:   M:/vcs/vga/vga8x14.asv  $
;      
;         Rev 1.0   13 Jul 1991 12:30:16   dale
;      Initial revision.
;****************************************************************

	.XLIST
	INCLUDE VGADATA.INC
	.LIST

	%OUT	Assembling VGA BIOS Module 8x14

VGA_Segment SEGMENT PUBLIC BYTE

	PUBLIC	C8x14_Character_Set

	ASSUME	CS:VGA_Segment
	ASSUME	DS:NOTHING
	ASSUME	ES:NOTHING

BEGIN = $
;****************************************************************
;   This is the 8x14 bit character set
;****************************************************************

comment %
IF ($-BEGIN) MOD 16
	ORG	($-BEGIN)+16-(($-BEGIN) MOD 16) + F8x14
ELSE
	ORG	($-BEGIN) + F8x14
ENDIF
%

C8x14_Character_Set LABEL WORD
	INCLUDE C8x14SET.INC

;****************************************************************

VGA_Segment ENDS

	END
