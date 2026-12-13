	INCLUDE PAGE.INC
	SUBTTL	VGA BIOS Module L
;****************************************************************
;
;	$Workfile:   vgal.asm  $
;
;	Copyright 1989, 1990 Quadtel Corporation.
;	All rights reserved.
;
;	Contents:
;	This module contains the end label and '0' filler code
;
;	Modification History:
;	$Log:   M:/vcs/vga/vgal.asv  $
;      
;         Rev 1.1   23 Jul 1991 20:52:36   dale
;      The fill zero size was changed to 8192 and a new
;      label was added.
;
;	  Rev 1.0   21 Dec 1990 11:01:00   Darryl
;      Initial checkin to VCS.
;
;	01/08/90  105 bytes were allocated before module end to
;		  allow growth for fonts.
;
;	07/08/89  Speed optimizations made to the core VGA BIOS.
;		  No code changes to this module.
;
;****************************************************************

	.XLIST
	INCLUDE VGADATA.INC
	include	config.inc
	.LIST

	%OUT	Assembling VGA BIOS Module L

VGA_Segment SEGMENT BYTE common

	PUBLIC	Module_End
	PUBLIC	Module_Stop

	ASSUME	CS:VGA_Segment
	ASSUME	DS:NOTHING
	ASSUME	ES:NOTHING

;****************************************************************

	org	07fffh				; 32767 bytes for c000 BIOS

      if BIOS_Len eq 0c000h
		org	0bfffh
      else
		org	07fffh 
      endif

Module_Stop	LABEL	BYTE

Module_End	LABEL	BYTE

VGA_Segment ENDS

	END


