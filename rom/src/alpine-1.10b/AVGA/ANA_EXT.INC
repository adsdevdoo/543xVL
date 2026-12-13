include		struc.inc

ana_ext_sup	label	byte
	public	ana_ext_sup		;5434(12)

;                 <mode,vesa,horz,vert,clrs,xchr,ychr,mdel,misc,refi,parm,3c2h,chip,memr,SC30,SC34,monl,sr07,sr0F,sr0E,sr1E,gr0B,cr19,cr1A,cr1B,3C6h,sr16,sr16>
	supp_struc<014h,000h,1056, 400,004h,008h,010h,000h,00Eh,0FFh,002h,06Fh,007h,004h,03Fh,03Fh,000h,000h,000h,05ah,03eh,000h,000h,000h,000h,000h,001h,001h>
	supp_struc<054h,10ah,1056, 350,004h,008h,008h,000h,00Eh,0FFh,003h,0AFh,007h,004h,03Fh,03Fh,000h,000h,000h,05ah,03eh,000h,000h,000h,000h,000h,001h,001h>
	supp_struc<055h,109h,1056, 350,004h,008h,00Eh,000h,00Eh,0FFh,004h,0AFh,007h,004h,03Fh,03Fh,000h,000h,000h,05ah,03eh,000h,000h,000h,000h,000h,001h,001h>
	supp_struc<05Ch,103h, 800, 600,008h,008h,010h,004h,01Eh,007h,005h,02Fh,007h,008h,03Ah,03Fh,031h,001h,020h,053h,030h,000h,000h,000h,022h,000h,001h,001h>
	supp_struc<05Ch,103h, 800, 600,008h,008h,010h,004h,01Eh,006h,005h,02Fh,007h,008h,03Ah,03Fh,021h,001h,020h,064h,03Ah,000h,000h,000h,022h,000h,001h,001h>
	supp_struc<05Ch,103h, 800, 600,008h,008h,010h,004h,01Eh,005h,005h,02Fh,007h,008h,03Fh,03Fh,011h,001h,020h,051h,03ah,000h,000h,000h,022h,000h,001h,001h>
	supp_struc<05Ch,103h, 800, 600,008h,008h,010h,004h,01Eh,0FFh,005h,0EFh,007h,008h,03Fh,03Fh,001h,001h,020h,07eh,033h,000h,000h,000h,022h,000h,001h,001h>
	supp_struc<05Dh,104h,1024, 768,004h,008h,010h,003h,01Eh,00Bh,006h,0EFh,007h,008h,03Fh,03Fh,042h,000h,000h,02Ch,010h,000h,04Ah,000h,022h,000h,001h,001h>
	supp_struc<05Dh,104h,1024, 768,004h,008h,010h,003h,01Eh,00Ah,006h,0EFh,001h,008h,03Fh,0FFh,032h,000h,000h,061h,024h,000h,04Ah,000h,022h,000h,001h,001h> ;72Hz
	supp_struc<05Dh,104h,1024, 768,004h,008h,010h,003h,01Eh,009h,006h,0EFh,007h,008h,03Fh,03Fh,022h,000h,000h,06eh,02ah,000h,04Ah,000h,022h,000h,001h,001h>
	supp_struc<05Dh,104h,1024, 768,004h,008h,010h,003h,01Eh,008h,006h,0EFh,007h,008h,03Fh,03Fh,012h,000h,000h,03bh,01ah,000h,04Ah,000h,022h,000h,001h,001h>
	supp_struc<05Dh,104h,1024, 768,004h,008h,010h,003h,01Eh,0FFh,006h,02Fh,007h,008h,03Fh,03Fh,002h,000h,000h,055h,036h,000h,04Ah,001h,022h,000h,001h,001h>

;                 <mode,vesa,horz,vert,clrs,xchr,ychr,mdel,misc,refi,parm,3c2h,chip,memr,SC30,SC34,monl,sr07,sr0F,sr0E,sr1E,gr0B,cr19,cr1A,cr1B,3C6h,sr16,sr16>
	supp_struc<05Eh,100h, 640, 400,008h,008h,010h,004h,01Eh,0FFh,008h,0E3h,007h,004h,03Fh,03Fh,000h,001h,020h,07eh,033h,000h,000h,000h,022h,000h,001h,001h>
	supp_struc<05Fh,101h, 640, 480,008h,008h,010h,004h,01Eh,0FFh,000h,0E3h,007h,008h,03Fh,03Fh,000h,001h,020h,07eh,033h,000h,000h,000h,022h,000h,001h,001h>
	supp_struc<060h,105h,1024, 768,008h,008h,010h,004h,01Eh,00Bh,006h,0EFh,007h,010h,02Ah,03Fh,042h,001h,020h,02Ch,010h,000h,04Ah,000h,022h,000h,001h,001h>
	supp_struc<060h,105h,1024, 768,008h,008h,010h,004h,01Eh,00Ah,006h,0EFh,001h,010h,02Ah,0FFh,032h,001h,020h,061h,024h,000h,04Ah,000h,022h,000h,001h,001h> ;72Hz
	supp_struc<060h,105h,1024, 768,008h,008h,010h,004h,01Eh,009h,006h,0EFh,007h,010h,02Ah,03Fh,022h,001h,020h,06eh,02ah,000h,04Ah,000h,022h,000h,001h,001h>
	supp_struc<060h,105h,1024, 768,008h,008h,010h,004h,01Eh,008h,006h,0EFh,007h,010h,02Ah,03Fh,012h,001h,020h,03bh,01ah,000h,04Ah,000h,022h,000h,001h,001h>
	supp_struc<060h,105h,1024, 768,008h,008h,010h,004h,01Eh,0FFh,006h,02Fh,007h,010h,02Ah,03Fh,002h,001h,020h,055h,036h,000h,04Ah,001h,022h,000h,001h,001h>
;v1.11B1supp_struc<064h,111h, 640, 480,010h,008h,010h,006h,01Ah,001h,000h,0E3h,007h,010h,02Ah,03Fh,000h,007h,020h,065h,03ah,000h,000h,000h,022h,0E1h,001h,001h>
	supp_struc<064h,111h, 640, 480,010h,008h,010h,006h,01Ah,014h,000h,0EFh,007h,010h,02Ah,03Fh,000h,003h,020h,065h,03ah,000h,000h,000h,002h,0E1h,001h,001h>
	supp_struc<065h,114h, 800, 600,010h,008h,010h,006h,01Ah,007h,005h,02Fh,006h,010h,0FFh,02Ah,031h,007h,020h,053h,030h,000h,000h,000h,022h,0E1h,001h,001h>
	supp_struc<065h,114h, 800, 600,010h,008h,010h,006h,01Ah,006h,005h,02Fh,007h,010h,020h,02Ah,021h,007h,020h,064h,03Ah,000h,000h,000h,022h,0E1h,001h,001h>
;v1.10B5supp_struc<065h,114h, 800, 600,010h,008h,010h,006h,01Ah,005h,005h,02Fh,007h,010h,02Ah,03Fh,011h,007h,020h,051h,03Ah,000h,000h,000h,022h,0E1h,001h,001h>
	supp_struc<065h,114h, 800, 600,010h,008h,010h,006h,01Ah,013h,005h,02Fh,007h,010h,02Ah,03Fh,011h,003h,020h,05Fh,022h,000h,000h,000h,022h,0E1h,001h,001h>
	supp_struc<065h,114h, 800, 600,010h,008h,010h,006h,01Ah,0FFh,005h,0EFh,007h,010h,02Ah,03Fh,001h,003h,020h,07Eh,032h,000h,000h,000h,022h,0E1h,001h,001h>

;	          <mode,vesa,horz,vert,clrs,xchr,ychr,mdel,misc,refi,parm,3c2h,chip,memr,SC30,SC34,monl,sr07,sr0F,sr0E,sr1E,gr0B,cr19,cr1A,cr1B,3C6h,sr16,sr16>
;v1.11B1supp_struc<066h,110h, 640, 480,00Fh,008h,010h,006h,01Ah,001h,000h,0E3h,007h,010h,02Ah,03Fh,000h,007h,020h,04Ah,02Bh,000h,000h,000h,022h,0F0h,001h,001h>
	supp_struc<066h,110h, 640, 480,00Fh,008h,010h,006h,01Ah,014h,000h,0EFh,007h,010h,02Ah,03Fh,000h,003h,020h,065h,03ah,000h,000h,000h,002h,0F0h,001h,001h>
	supp_struc<067h,113h, 800, 600,00Fh,008h,010h,006h,01Ah,007h,005h,02Fh,006h,010h,0FFh,02Ah,031h,007h,020h,053h,030h,000h,000h,000h,022h,0F0h,001h,001h>
	supp_struc<067h,113h, 800, 600,00Fh,008h,010h,006h,01Ah,006h,005h,02Fh,007h,010h,020h,02Ah,021h,007h,020h,064h,03Ah,000h,000h,000h,022h,0F0h,001h,001h>
;v1.10B5supp_struc<067h,113h, 800, 600,00Fh,008h,010h,006h,01Ah,005h,005h,02Fh,007h,010h,02Ah,03Fh,011h,007h,020h,051h,03Ah,000h,000h,000h,022h,0F0h,001h,001h>
	supp_struc<067h,113h, 800, 600,00Fh,008h,010h,006h,01Ah,013h,005h,02Fh,007h,010h,02Ah,03Fh,011h,003h,020h,05Fh,022h,000h,000h,000h,022h,0F0h,001h,001h>
	supp_struc<067h,113h, 800, 600,00Fh,008h,010h,006h,01Ah,0FFh,005h,0EFh,007h,010h,02Ah,03Fh,001h,003h,020h,07Eh,032h,000h,000h,000h,022h,0F0h,001h,001h>
	supp_struc<068h,116h,1024, 768,00Fh,008h,010h,006h,01Ah,00Bh,006h,0EFh,006h,020h,0FFh,02Ah,042h,007h,020h,02Ch,010h,020h,000h,000h,032h,0F0h,00Ah,00Ah>
;72Hz	supp_struc<068h,116h,1024, 768,00Fh,008h,010h,006h,01Ah,00Ah,006h,0EFh,006h,020h,0FFh,0FFh,032h,007h,020h,061h,024h,020h,000h,000h,032h,0F0h,001h,001h>
	supp_struc<068h,116h,1024, 768,00Fh,008h,010h,006h,01Ah,009h,006h,0EFh,006h,020h,0FFh,02Ah,022h,007h,020h,06eh,02ah,020h,000h,000h,032h,0F0h,00Ah,00Ah>
	supp_struc<068h,116h,1024, 768,00Fh,008h,010h,006h,01Ah,008h,006h,0EFh,006h,020h,0FFh,02Ah,012h,007h,020h,03bh,01ah,020h,000h,000h,032h,0F0h,00Ah,00Ah>
	supp_struc<068h,116h,1024, 768,00Fh,008h,010h,006h,01Ah,0FFh,006h,02Fh,007h,020h,028h,02Ah,002h,007h,020h,055h,036h,020h,04Ah,001h,032h,0F0h,00Ah,00Ah>
	supp_struc<069h,119h,1280,1024,00Fh,008h,010h,006h,01Ah,00Dh,007h,02Fh,006h,030h,0FFh,02Ah,003h,007h,020h,06eh,02ah,020h,060h,001h,032h,0F0h,00Ah,00Ah>

;	          <mode,vesa,horz,vert,clrs,xchr,ychr,mdel,misc,refi,parm,3c2h,chip,memr,SC30,SC34,monl,sr07,sr0F,sr0E,sr1E,gr0B,cr19,cr1A,cr1B,3C6h,sr16,sr16>
	supp_struc<06Ah,102h, 800, 600,004h,008h,010h,003h,01Eh,007h,005h,02Fh,007h,008h,03Fh,03Fh,031h,000h,000h,053h,030h,000h,000h,000h,022h,000h,001h,001h>
	supp_struc<06Ah,102h, 800, 600,004h,008h,010h,003h,01Eh,006h,005h,02Fh,007h,008h,03Fh,03Fh,021h,000h,000h,064h,03ah,000h,000h,000h,022h,000h,001h,001h>
	supp_struc<06Ah,102h, 800, 600,004h,008h,010h,003h,01Eh,005h,005h,02Fh,007h,008h,03Fh,03Fh,011h,000h,000h,051h,03ah,000h,000h,000h,022h,000h,001h,001h>
	supp_struc<06Ah,102h, 800, 600,004h,008h,010h,003h,01Eh,0FFh,005h,0EFh,007h,008h,03Fh,03Fh,001h,000h,000h,07Eh,033h,000h,000h,000h,022h,000h,001h,001h>
;60Hz	supp_struc<06Ch,106h,1280,1024,004h,008h,010h,003h,01Eh,00Eh,007h,0EFh,006h,010h,0FFh,0FFh,013h,000h,000h,07bh,020h,000h,000h,000h,022h,000h,001h,001h>
	supp_struc<06Ch,106h,1280,1024,004h,008h,010h,003h,01Eh,0FFh,007h,0EFh,007h,010h,02Ah,03Fh,003h,000h,000h,06eh,02ah,000h,060h,001h,022h,000h,001h,001h>
	supp_struc<06Dh,107h,1280,1024,008h,008h,010h,004h,01Eh,011h,007h,0EFh,004h,020h,0FFh,03Fh,033h,007h,020h,042h,00Eh,020h,000h,000h,022h,04Ah,008h,008h> ;75Hz CK
	supp_struc<06Dh,107h,1280,1024,008h,008h,010h,004h,01Eh,010h,007h,0EFh,006h,020h,0FFh,03Fh,023h,007h,020h,06Ah,018h,020h,000h,000h,022h,04Ah,008h,008h> ;71.18Hz
	supp_struc<06Dh,107h,1280,1024,008h,008h,010h,004h,01Eh,00Fh,007h,0EFh,006h,020h,0FFh,02Ah,013h,007h,020h,053h,016h,020h,000h,000h,022h,04Ah,008h,008h>
	supp_struc<06Dh,107h,1280,1024,008h,008h,010h,004h,01Eh,0FFh,007h,0EFh,007h,020h,02Ah,02Ah,003h,001h,020h,06eh,02ah,020h,060h,001h,022h,000h,008h,008h>
;cth	supp_struc<070h,10Fh, 320, 200,018h,008h,008h,006h,01Ah,0FFh,008h,06Fh,007h,004h,0FFh,0FFh,000h,005h,020h,01dh,016h,000h,000h,000h,032h,0E5h,001h,001h>
	supp_struc<071h,112h, 640, 480,018h,008h,010h,006h,01Ah,004h,000h,0EFh,007h,010h,02Ah,03Fh,000h,005h,020h,03ah,016h,000h,000h,000h,032h,0E5h,001h,001h>
	supp_struc<072h,115h, 800, 600,018h,008h,010h,006h,01Ah,005h,005h,02Fh,006h,020h,0FFh,02Ah,011h,009h,020h,051h,03Ah,020h,000h,000h,022h,0E5h,001h,001h>
	supp_struc<072h,115h, 800, 600,018h,008h,010h,006h,01Ah,0FFh,005h,0EFh,006h,020h,0FFh,02Ah,001h,009h,020h,07Eh,033h,020h,000h,000h,022h,0E5h,001h,001h>

;	          <mode,vesa,horz,vert,clrs,xchr,ychr,mdel,misc,refi,parm,3c2h,chip,memr,SC30,SC34,monl,sr07,sr0F,sr0E,sr1E,gr0B,cr19,cr1A,cr1B,3C6h,sr16,sr16>
	supp_struc<073h,118h,1024, 768,018h,008h,010h,006h,01Ah,0FFh,006h,02Fh,006h,040h,0FFh,028h,002h,009h,020h,055h,036h,020h,04Ah,001h,032h,0E5h,00Ah,00Ah>
	supp_struc<074h,117h,1024, 768,010h,008h,010h,006h,01Ah,00Bh,006h,0EFh,006h,020h,0FFh,02Ah,042h,007h,020h,02Ch,010h,020h,000h,000h,032h,0E1h,00Ah,00Ah>
;72Hz	supp_struc<074h,117h,1024, 768,010h,008h,010h,006h,01Ah,00Ah,006h,0EFh,006h,020h,0FFh,0FFh,032h,007h,020h,061h,024h,020h,000h,000h,032h,0E1h,001h,001h>
	supp_struc<074h,117h,1024, 768,010h,008h,010h,006h,01Ah,009h,006h,0EFh,006h,020h,0FFh,02Ah,022h,007h,020h,06eh,02ah,020h,000h,000h,032h,0E1h,00Ah,00Ah>
	supp_struc<074h,117h,1024, 768,010h,008h,010h,006h,01Ah,008h,006h,0EFh,006h,020h,0FFh,02Ah,012h,007h,020h,03bh,01ah,020h,000h,000h,032h,0E1h,00Ah,00Ah>
	supp_struc<074h,117h,1024, 768,010h,008h,010h,006h,01Ah,00Ch,006h,02Fh,007h,020h,028h,02Ah,002h,007h,020h,055h,036h,020h,04Ah,001h,032h,0E1h,00Ah,00Ah>
	supp_struc<075h,11Ah,1280,1024,010h,008h,010h,006h,01Ah,0FFh,007h,02Fh,006h,030h,0FFh,02Ah,003h,007h,020h,06eh,02ah,020h,060h,001h,032h,0E1h,00Ah,00Ah>
	supp_struc<076h,000h, 640, 480,018h,008h,010h,006h,01Ah,002h,000h,0E3h,006h,020h,0FFh,02Ah,000h,009h,020h,02Ch,032h,020h,000h,000h,022h,0E5h,001h,001h>
;	          <mode,vesa,horz,vert,clrs,xchr,ychr,mdel,misc,refi,parm,3c2h,chip,memr,SC30,SC34,monl,sr07,sr0F,sr0E,sr1E,gr0B,cr19,cr1A,cr1B,3C6h,sr16,sr16>


X_MODES	equ (($ - offset ana_ext_sup)/SIZE supp_struc)
	public	X_MODES

ana_ext_std	label	byte
		public	ana_ext_std

;--------------------------------------------------------------------------
;132x25  8x16  Text
;Clock:41.535MHz   HFreq:31.466kHz(1.25%)        VFreq:70.1Hz(1.12%)
;     Total        Disp         SBlank-EBlank    SRetr-ERetr      FPorch BPorch
;Horz:0A5h(31.8us) 083h(25.4us) 084h-0A3h(6.0us) 08Ah-09Eh(3.9us) 0.6us  1.9us
;Vert:1C1h(14.3ms) 18Fh(12.7ms) 195h-1BAh(1.2ms) 19Ch-19Eh(0.1ms) 0.4ms  1.1ms
;WARNING: Extended clock select bits not set. They are required.
;--------------------------------------------------------------------------

CL132x25c8x16f31:
	db 132				;Columns
	db 25-1				;Rows-1
	db 16				;Font
	dw 02000h			;Regen Len

	db 001h,003h,000h,002h		;Sequ[01..04]
	db 06bh				;MISC (compatible with AVGA1)
	db 0A0h,083h,084h,083h,08Ah	;Crtc[00..04]
	db 09Eh,0BFh,01Fh,000h,04Fh	;Crtc[05..09]
	db 00Dh,00Eh,000h,000h,000h	;Crtc[0A..0E]
	db 000h,09Ch,08Eh,08Fh,042h	;Crtc[0F..13]
	db 01Fh,095h,0BAh,0A3h,0FFh	;Crtc[14..18]

	db 000h,001h,002h,003h,004h	;Attr[00..04]
	db 005h,014h,007h,038h,039h	;Attr[05..09]
	db 03Ah,03Bh,03Ch,03Dh,03Eh	;Attr[0A..0E]
	db 03Fh,008h,000h,00Fh,000h	;Attr[0F..13]

	db 000h,000h,000h,000h,000h	;Grfx[00..04]
	db 010h,00Eh,000h,0FFh		;Grfx[05..08]

;--------------------------------------------------------------------------
;132x43  8x8  Text
;Clock:41.535MHz   HFreq:31.466kHz(1.25%)        VFreq:70.1Hz(1.28%)
;     Total        Disp         SBlank-EBlank    SRetr-ERetr      FPorch BPorch
;Horz:0A5h(31.8us) 083h(25.4us) 084h-0A3h(6.0us) 08Ah-09Eh(3.9us) 0.6us  1.9us
;Vert:1C1h(14.3ms) 15Dh(11.1ms) 163h-1BAh(2.8ms) 16Ah-16Ch(0.1ms) 0.4ms  2.7ms
;WARNING: Extended clock select bits not set. They are required.
;--------------------------------------------------------------------------

CL132x43c8x8f31:
	db 132				;Columns
	db 43-1				;Rows-1
	db  8				;Font
	dw 03000h			;Regen Len

	db 001h,003h,000h,002h		;Sequ[01..04]
	db 0abh				;MISC (compatibble with AVGA1)
	db 0A0h,083h,084h,083h,08Ah	;Crtc[00..04]
	db 09Eh,0BFh,01Fh,000h,047h	;Crtc[05..09]
	db 005h,006h,000h,000h,000h	;Crtc[0A..0E]
	db 000h,083h,085h,05Dh,042h	;Crtc[0F..13]
	db 01Fh,063h,0BAh,0A3h,0FFh	;Crtc[14..18]

	db 000h,001h,002h,003h,004h	;Attr[00..04]
	db 005h,014h,007h,038h,039h	;Attr[05..09]
	db 03Ah,03Bh,03Ch,03Dh,03Eh	;Attr[0A..0E]
	db 03Fh,008h,000h,00Fh,000h	;Attr[0F..13]

	db 000h,000h,000h,000h,000h	;Grfx[00..04]
	db 010h,00Eh,000h,0FFh		;Grfx[05..08]

;--------------------------------------------------------------------------
;132x25  8x14  Text
;Clock:41.535MHz   HFreq:31.466kHz(1.25%)        VFreq:70.1Hz(1.28%)
;     Total        Disp         SBlank-EBlank    SRetr-ERetr      FPorch BPorch
;Horz:0A5h(31.8us) 083h(25.4us) 084h-0A3h(6.0us) 08Ah-09Eh(3.9us) 0.6us  1.9us
;Vert:1C1h(14.3ms) 15Dh(11.1ms) 163h-1BAh(2.8ms) 16Ah-16Ch(0.1ms) 0.4ms  2.7ms
;WARNING: Extended clock select bits not set. They are required.
;--------------------------------------------------------------------------

CL132x25c8x14f31:
	db 132				;Columns
	db 25-1				;Rows-1
	db 14				;Font
	dw 02000h			;Regen Len

	db 001h,003h,000h,002h		;Sequ[01..04]
	db 0abh				;MISC (compatibble with AVGA1)
	db 0A0h,083h,084h,083h,08Ah	;Crtc[00..04]
	db 09Eh,0BFh,01Fh,000h,04Dh	;Crtc[05..09]
	db 00Bh,00Ch,000h,000h,000h	;Crtc[0A..0E]
	db 000h,083h,085h,05Dh,042h	;Crtc[0F..13]
	db 01Fh,063h,0BAh,0A3h,0FFh	;Crtc[14..18]

	db 000h,001h,002h,003h,004h	;Attr[00..04]
	db 005h,014h,007h,038h,039h	;Attr[05..09]
	db 03Ah,03Bh,03Ch,03Dh,03Eh	;Attr[0A..0E]
	db 03Fh,008h,000h,00Fh,000h	;Attr[0F..13]

	db 000h,000h,000h,000h,000h	;Grfx[00..04]
	db 010h,00Eh,000h,0FFh		;Grfx[05..08]

;--------------------------------------------------------------------------
;800x600  8x16  Grfx16
;Clock:35.156MHz   HFreq:35.156kHz(1.25%)        VFreq:56.2Hz(1.04%)
;     Total        Disp         SBlank-EBlank    SRetr-ERetr      FPorch BPorch
;Horz:07Dh(28.4us) 063h(22.8us) 064h-07Bh(5.2us) 069h-072h(2.0us) 0.7us  3.0us
;Vert:271h(17.8ms) 257h(17.1ms) 258h-26Fh(0.7ms) 258h-25Ah(0.1ms) 0.0ms  0.7ms
;WARNING: Extended clock select bits not set. They are required.
;--------------------------------------------------------------------------

CL800x600x4c8x16f35:
	db 100				;Columns
	db 37-1				;Rows-1
	db 16				;Font
	dw 0F000h			;Regen Len

	db 001h,00Fh,000h,006h		;Sequ[01..04]
	db 02Fh				;Misc (compatible with VESA standard)
	db 07Bh,063h,064h,09Eh,069h	;Crtc[00..04]
	db 092h,06Fh,0F0h,000h,060h	;Crtc[05..09]
	db 000h,000h,000h,000h,000h	;Crtc[0A..0E]
	db 000h,058h,08Ah,057h,032h	;Crtc[0F..13]
	db 000h,058h,06Fh,0E3h,0FFh	;Crtc[14..18]

	db 000h,001h,002h,003h,004h	;Attr[00..04]
	db 005h,014h,007h,038h,039h	;Attr[05..09]
	db 03Ah,03Bh,03Ch,03Dh,03Eh	;Attr[0A..0E]
	db 03Fh,001h,000h,00Fh,000h	;Attr[0F..13]

	db 000h,000h,000h,000h,000h	;Grfx[00..04]
	db 000h,005h,00Fh,0FFh		;Grfx[05..08]

;--------------------------------------------------------------------------
;1024x384  8x16  Grfx16
;Clock:45.469MHz   HFreq:35.523kHz(1.25%)        VFreq:87.1Hz(1.06%)
;     Total        Disp         SBlank-EBlank    SRetr-ERetr      FPorch BPorch
;Horz:0A0h(28.2us) 07Fh(22.5us) 080h-09Eh(5.3us) 083h-099h(3.9us) 0.2us  1.6us
;Vert:198h(11.5ms) 17Fh(10.8ms) 180h-196h(0.6ms) 17Fh-187h(0.2ms) 0.0ms  0.5ms
;WARNING: Extended clock select bits not set. They are required.
;--------------------------------------------------------------------------

CL1024x384x4c8x16f35:
	db 128				;Columns
	db 48-1				;Rows-1
	db 16				;Font
	dw 0C000h			;Regen Len

	db 001h,00Fh,000h,006h		;Sequ[01..04]
;***	db 0AFh				;Misc
	db 02Fh				;Misc - compatible with VESA spec
	db 099h,07Fh,080h,09ch,083h	;Crtc[00..04]
	db 019h,096h,01Fh,000h,040h	;Crtc[05..09]
	db 000h,000h,000h,000h,000h	;Crtc[0A..0E]
	db 000h,080h,084h,07Fh,040h	;Crtc[0F..13]
	db 000h,080h,096h,0E3h,0FFh	;Crtc[14..18]

	db 000h,001h,002h,003h,004h	;Attr[00..04]
	db 005h,014h,007h,038h,039h	;Attr[05..09]
	db 03Ah,03Bh,03Ch,03Dh,03Eh	;Attr[0A..0E]
	db 03Fh,001h,000h,00Fh,000h	;Attr[0F..13]

	db 000h,000h,000h,000h,000h	;Grfx[00..04]
	db 000h,005h,00Fh,0FFh		;Grfx[05..08]

;--------------------------------------------------------------------------
;1280x1024  8x16  Grfx16
;Clock:80.022MHz   HFreq:48.090kHz(1.30%)        VFreq:87.0Hz(1.08%)
;     Total        Disp         SBlank-EBlank    SRetr-ERetr      FPorch BPorch
;Horz:0D0h(20.8us) 09Fh(16.0us) 0A0h-0CEh(4.6us) 0ADh-0C5h(2.4us) 1.1us  1.3us
;Vert:229h(11.5ms) 1FFh(10.6ms) 200h-227h(0.8ms) 22Ch-233h(0.1ms) 0.9ms  -0.2ms
;WARNING: Extended clock select bits not set. They are required.
;--------------------------------------------------------------------------

CL1280x1024x4c8x16f48:
	db 160				;Columns
	db 64-1				;Rows-1
	db 16				;Font
	dw 08000h			;Regen Len

	db 001h,00Fh,000h,006h		;Sequ[01..04]
	db 0EFh				;Misc
ifdef (SPECIAL_1280_MODE)
	db 0C4h,09Fh,0A0h,080h,0ABh	;Crtc[00..04]
	db 01Fh,02Ah,0B2h,000h,060h	;Crtc[05..09]
else  ;(SPECIAL_1280_MODE)
	db 0bdh,09Fh,0A0h,080h,0A4h	;Crtc[00..04]
	db 019h,02Ah,0B2h,000h,060h	;Crtc[05..09]
endif ;(SPECIAL_1280_MODE)
	db 000h,000h,000h,000h,000h	;Crtc[0A..0E]
	db 000h,00Bh,080h,0FFh,050h	;Crtc[0F..13]
	db 000h,000h,02Ah,0E3h,0FFh	;Crtc[14..18]

	db 000h,001h,002h,003h,004h	;Attr[00..04]
	db 005h,014h,007h,038h,039h	;Attr[05..09]
	db 03Ah,03Bh,03Ch,03Dh,03Eh	;Attr[0A..0E]
	db 03Fh,001h,000h,00Fh,000h	;Attr[0F..13]

	db 000h,000h,000h,000h,000h	;Grfx[00..04]
	db 000h,005h,00Fh,0FFh		;Grfx[05..08]

;--------------------------------------------------------------------------
;640x400  8x16  Grfx16
;Clock:25.172MHz   HFreq:31.465kHz(1.25%)        VFreq:70.1Hz(1.12%)
;     Total        Disp         SBlank-EBlank    SRetr-ERetr      FPorch BPorch
;Horz:064h(31.8us) 04Fh(25.4us) 050h-062h(5.7us) 054h-060h(3.8us) 0.6us  1.9us
;Horz:0C8h(31.8us) 09Fh(25.4us) 0A0h-0C6h(6.0us) 0A4h-0B0h(1.9us) 0.3us  4.1us
;Vert:1C1h(14.3ms) 18Fh(12.7ms) 197h-1B8h(1.0ms) 19Ch-19Eh(0.1ms) 0.4ms  1.1ms
;--------------------------------------------------------------------------

CL640x400x8c8x16f31:
	db 80				;Columns
	db 25-1				;Rows-1
	db 16				;Font
	dw 08000h			;Regen Len

	db 001h,00Fh,000h,006h		;Sequ[01..04]
	db 063h				;Misc
	db 060h,04Fh,050h,082h,054h	;Crtc[00..04]
	db 080h,0BFh,01Fh,000h,040h	;Crtc[05..09]
	db 000h,000h,000h,000h,000h	;Crtc[0A..0E]
	db 000h,09Ch,0AEh,08Fh,028h	;Crtc[0F..13]
	db 000h,097h,0B8h,0E3h,0FFh	;Crtc[14..18]

	db 000h,001h,002h,003h,004h	;Attr[00..04]
	db 005h,006h,007h,008h,009h	;Attr[05..09]
	db 00Ah,00Bh,00Ch,00Dh,00Eh	;Attr[0A..0E]
	db 00Fh,001h,000h,00Fh,000h	;Attr[0F..13]

	db 000h,000h,000h,000h,000h	;Grfx[00..04]
	db 000h,005h,00Fh,0FFh		;Grfx[05..08]

if 0
;--------------------------------------------------------------------------
;320x200  8x8  Grfx16M
;Clock:37.759MHz   HFreq:31.466kHz(1.25%)        VFreq:70.1Hz(1.12%)
;     Total        Disp         SBlank-EBlank    SRetr-ERetr      FPorch BPorch
;Horz:032h(3.5us) 027h(2.8us) 027h-031h(0.7us) 02Dh-03Fh(1.3us) 0.2us  577.8us
;Vert:1C1h(14.3ms) 18Fh(12.7ms) 197h-1B8h(1.0ms) 19Ch-19Eh(0.1ms) 0.4ms  1.1ms
;WARNING: Extended clock select bits not set. They are required.
;--------------------------------------------------------------------------

CL320x200c8x8f31:
	db 40				;Columns
	db 25-1				;Rows-1
	db 8				;Font
	dw 02000h			;Regen Len

	db 001h,00Fh,000h,00Eh		;Sequ[01..04]
	db 06Fh				;Misc
	db 02Dh,027h,027h,091h,02Ah	;Crtc[00..04]
	db 090h,0BFh,01Fh,000h,0C0h	;Crtc[05..09]
	db 000h,000h,000h,000h,000h	;Crtc[0A..0E]
	db 000h,09Ch,08Eh,08Fh,000h	;Crtc[0F..13]
	db 000h,097h,0B8h,0E3h,0FFh	;Crtc[14..18]

	db 000h,001h,002h,003h,004h	;Attr[00..04]
	db 005h,006h,007h,008h,009h	;Attr[05..09]
	db 00Ah,00Bh,00Ch,00Dh,00Eh	;Attr[0A..0E]
	db 00Fh,041h,000h,00Fh,000h	;Attr[0F..13]

	db 000h,000h,000h,000h,000h	;Grfx[00..04]
	db 000h,005h,00Fh,0FFh		;Grfx[05..08]
endif	; 0

	public	OPTIM_X_MODES
OPTIM_X_MODES  equ (($ - offset ana_ext_std)/040h)

