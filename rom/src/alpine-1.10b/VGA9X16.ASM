	INCLUDE PAGE.INC
	SUBTTL	VGA BIOS Module 9x16
;****************************************************************
;
;	$Workfile:   vga9x16.asm  $
;
;	Copyright 1989, 1990 Quadtel Corporation.
;	All rights reserved.
;
;	Contents:
;	This module contains the VGA BIOS 9x16 update character
;	font.
;
;	Modification History:
;	$Log:   M:/vcs/vga/vga9x16.asv  $
;      
;         Rev 1.0   23 Jul 1991 20:48:06   dale
;      Initial revision.
;****************************************************************

	.XLIST
	INCLUDE VGADATA.INC
	include	config.inc
	.LIST

	%OUT	Assembling VGA BIOS Module 9x16

VGA_Segment SEGMENT PUBLIC BYTE

	PUBLIC	Mono_9x16_Characters

	ASSUME	CS:VGA_Segment
	ASSUME	DS:NOTHING
	ASSUME	ES:NOTHING

BEGIN = $
;****************************************************************
;    This is the 9x16 bit character set update table.
;****************************************************************
comment %
IF ($-BEGIN) MOD 16
	ORG	($-BEGIN)+16-(($-BEGIN) MOD 16) + F9x16
ELSE
	ORG	($-BEGIN) + F9x16
ENDIF
%
Mono_9x16_Characters LABEL WORD
	INCLUDE C9x16SET.INC
	DB	00

;****************************************************************

		public	bold_16
bold_16		label	byte

if TSRFONT eq NO
	%OUT	Assembling BOLD_16 Font
	include	bold_16.fnt
endif

VGA_Segment ENDS

	END
