	INCLUDE PAGE.INC
	SUBTTL	VGA BIOS Module 9x14
;****************************************************************
;
;	$Workfile:   vga9x14.asm  $
;
;	Copyright 1989, 1990 Quadtel Corporation.
;	All rights reserved.
;
;	Contents:
;	This module contains the VGA 9x14 update character
;	font.
;
;	Modification History:
;	$Log:   M:/vcs/vga/vga9x14.asv  $
;      
;         Rev 1.0   23 Jul 1991 21:03:34   dale
;      Initial revision.
;****************************************************************

	.XLIST
	INCLUDE VGADATA.INC
	.LIST

	%OUT	Assembling VGA BIOS Module 9x14

VGA_Segment SEGMENT PUBLIC BYTE

	PUBLIC	Mono_9x14_Characters

	ASSUME	CS:VGA_Segment
	ASSUME	DS:NOTHING
	ASSUME	ES:NOTHING

BEGIN = $

;****************************************************************
;    This is the 9x14 bit character set update table.
;****************************************************************
comment %
IF ($-BEGIN) MOD 16
	ORG	($-BEGIN)+16-(($-BEGIN) MOD 16) + F9x14
ELSE
	ORG	($-BEGIN) + F9x14
ENDIF
%
Mono_9x14_Characters LABEL WORD
	INCLUDE C9x14SET.INC
	DB	00

;****************************************************************

VGA_Segment ENDS

	END
