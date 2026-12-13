	INCLUDE PAGE.INC
	SUBTTL	Font Load Module

;****************************************************************
;
;	$Workfile:   font.asm  $
;
;	Contents:
;
;	Modification History:
;	$Log:   M:/vcs/vga/64xx/font.asv  $
;      
;
;****************************************************************

cgroup		group	VGA_Segment

	.XLIST
	include		config.inc
	include		biosdata.inc
	include		options.inc
	include		font.inc
	INCLUDE VGADATA.INC
	.LIST

	%OUT	Assembling FONT

VGA_Segment SEGMENT PUBLIC BYTE

	ASSUME	CS:VGA_Segment
	ASSUME	DS:bios_data
	ASSUME	ES:NOTHING


		public	font_ptr	; in all cases
if BIOS eq RAM
		public	ptr_hidd_font

font_ptr	font_ctl <0ffffh,0ffffh>		; 0,  8x14
		font_ctl <0ffffh,0ffffh>		; 1,  double dot
ptr_hidd_font	font_ctl <0ffffh,0ffffh>		; 2,  double dot hi
		font_ctl <0ffffh,0ffffh>		; 3,  8x14 supplement
		font_ctl <0ffffh,0ffffh>		; 4,  8x16
		font_ctl <0ffffh,0ffffh>		; 5,  8x16 supplement
		font_ctl <0ffffh,0ffffh>		; 6,  8x16 bold
		font_ctl <0ffffh,0ffffh>		; 7,  8x19 
		font_ctl <0ffffh,0ffffh>		; 8,  8x19 bold
elseif BIOS eq ROM
		extrn	C8x8_Character_Set	:word			; 0,  8x14
		extrn	C8x8_Character_Set_High	:word			; 1,  double dot
		extrn	C8x14_Character_Set	:byte			; 2,  double dot hi
		extrn	MONO_9x14_Characters:byte			; 3,  8x14 supplement
		extrn	C8x16_Character_Set	:byte			; 4,  8x16
		extrn	MONO_9x16_Characters:byte			; 5,  8x16 supplement
;khu
if TSRFONT eq NO
		extrn	bold_16	:byte					; 6,  8x16 bold
endif

font_ptr	font_ctl <offset cgroup:C8x14_Character_Set ,0c000h> 	; 0,  8x14
		font_ctl <offset cgroup:C8x8_Character_Set  ,0c000h> 	; 1,  dbl dot
		font_ctl <offset cgroup:C8x8_Character_Set_High ,0c000h>; 2,  dbldot hi
		font_ctl <offset cgroup:MONO_9x14_Characters,0c000h> 	; 3,  8x14 sup
		font_ctl <offset cgroup:C8x16_Character_Set ,0c000h> 	; 4,  8x16
		font_ctl <offset cgroup:MONO_9x16_Characters,0c000h> 	; 5,  8x16 sup

      if TSRFONT eq YES
		font_ctl <0ffffh,0ffffh>		  		; 6,  8x16 bold
      else
		font_ctl <offset cgroup:bold_16 ,0c000h> 		; 6,  8x16 bold	
      endif
		font_ctl <0ffffh,0ffffh>		  		; 7,  8x19
		font_ctl <0ffffh,0ffffh>		  		; 8,  8x19 bold

endif		; BIOS eq ROM

		extrn	getreg		:near

;
; This font load routine is not used by VGA3
;

VGA_Segment		ends
		end
