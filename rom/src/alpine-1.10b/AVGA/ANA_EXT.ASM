	INCLUDE PAGE.INC
	SUBTTL	VGA BIOS Module L
;****************************************************************
;
;	$Workfile:   ana_ext.asm  $
;
;	Contents:
;
;	Modification History:
;	$Log:   M:/vcs/vga/54xx/ana_ext.asv  $
;      
;
;****************************************************************

	.XLIST
	include		config.inc
	include		font.inc
	INCLUDE VGADATA.INC
	.LIST

	%OUT	Assembling ana_ext

cgroup	group	VGA_Segment

VGA_Segment SEGMENT BYTE PUBLIC

	ASSUME	CS:VGA_Segment
	ASSUME	DS:VGA_Segment
	ASSUME	ES:NOTHING
	include options.inc
	include	ana_ext.inc

ifndef ADAPTER
	public	  Mode6845Parameters
	public	  Mode6845CtrlParameters
Mode6845Parameters	label byte
	db 38h,28h,2Dh,0Ah,1Fh,06h,19h,1Ch,02h,07h,06h,07h,00h,00h,00h,00h
	db 71h,50h,5Ah,0Ah,1Fh,06h,19h,1Ch,02h,07h,06h,07h,00h,00h,00h,00h
	db 38h,28h,2Dh,0Ah,7Fh,06h,64h,70h,02h,01h,06h,07h,00h,00h,00h,00h
	db 61h,50h,52h,0Fh,19h,06h,19h,19h,02h,0Dh,0Bh,0Ch,00h,00h,00h,00h
	db 00h,08h,00h,10h,00h,40h,00h,40h
Mode6845CtrlParameters	label byte
	db 2Ch,28h,2Dh,29h,2Ah,2Eh,1Eh,29h
;	db 28h,28h,50h,50h,28h,28h,50h,50h
endif	;ADAPTER

VGA_Segment		ends
		end
