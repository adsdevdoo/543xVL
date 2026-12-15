; Original tests of documented INT 10h contracts, not a replacement video BIOS.
; Cirrus Alpine Technical Reference (1995), PDF pp.340-373.
BIO_COUNT equ 14
kindbios db 'BIOS','$'
bioprefix db 'BIOSCASE,','$'
biorestored db 'BIOSRESTORE,PASS',13,10,'$'
biorestorebad db 'BIOSRESTORE,FAIL',13,10,'$'
bioskipmsg db 'BIOSSKIP,UNSUPPORTED_ROM',13,10,'$'
biodesc dw 0
bionames dw offset bn1,offset bn2,offset bn3,offset bn4,offset bn5,offset bn6,offset bn7
 dw offset bn8,offset bn9,offset bn10,offset bn11,offset bn12,offset bn13,offset bn14
biocalls dw offset bio_mode,offset bio_cursor,offset bio_pages,offset bio_char
 dw offset bio_up,offset bio_down,offset bio_clear,offset bio_tty,offset bio_string
 dw offset bio_dac,offset bio_dacblock,offset bio_font,offset bio_packed,offset bio_planar
bn1 db 'TEXT_MODE','$'
bn2 db 'CURSOR_SHAPE','$'
bn3 db 'CURSOR_PAGES','$'
bn4 db 'CHARACTER_ATTRIBUTE','$'
bn5 db 'SCROLL_UP_GUARDS','$'
bn6 db 'SCROLL_DOWN_GUARDS','$'
bn7 db 'SCROLL_CLEAR_GUARDS','$'
bn8 db 'TELETYPE','$'
bn9 db 'WRITE_STRING','$'
bn10 db 'DAC_SINGLE','$'
bn11 db 'DAC_BLOCK','$'
bn12 db 'FONT_8X16_PLANE2','$'
bn13 db 'PACKED_PIXEL','$'
bn14 db 'PLANAR_PIXEL_XOR','$'
biostring db 'BIOS'
biocolors db 1,17,33,2,18,34,3,19,35
bioreadback db 9 dup(0)
biogcidx db 0
bioseqidx db 0
biogcsave db 3 dup(0)
bioseq4 db 0
bioexpected db 0

biocheck proc near ; AX expected, BX actual; preserve all registers/flags except private counters.
 pushad
 cmp ax,bx
 je biocheckdone
 inc errors
 cmp firstvalid,0
 jne biocheckdone
 mov firstvalid,1
 mov firstexpected,ax
 mov firstactual,bx
biocheckdone:
 popad
 ret
biocheck endp
bio_mode proc near
 mov ax,0003h
 int 10h
 mov ah,0fh
 int 10h
 mov bx,ax
 mov ax,5003h
 call biocheck
 ret
bio_mode endp
bio_cursor proc near
 mov ah,01h
 mov cx,0607h
 int 10h
 mov ah,03h
 xor bx,bx
 int 10h
 mov bx,cx
 mov ax,0607h
 call biocheck
 ret
bio_cursor endp
bio_pages proc near
 mov ah,02h
 xor bx,bx
 mov dx,050ah
 int 10h
 mov ah,02h
 mov bh,1
 mov dx,0304h
 int 10h
 mov ah,03h
 xor bx,bx
 int 10h
 mov bx,dx
 mov ax,050ah
 call biocheck
 mov ah,03h
 mov bh,1
 int 10h
 mov bx,dx
 mov ax,0304h
 call biocheck
 ret
bio_pages endp
bio_char proc near
 mov ah,02h
 xor bx,bx
 mov dx,050ah
 int 10h
 mov ax,094bh
 mov bx,001eh
 mov cx,3
 int 10h
 mov ah,08h
 xor bx,bx
 int 10h
 mov bx,ax
 mov ax,1e4bh
 call biocheck
 mov ax,0b800h
 mov es,ax
 mov di,820
 mov cx,3
biocharloop:
 mov bx,es:[di]
 mov ax,1e4bh
 call biocheck
 add di,2
 loop biocharloop
 mov ah,03h
 xor bx,bx
 int 10h
 mov bx,dx
 mov ax,050ah
 call biocheck
 ret
bio_char endp
bio_textseed proc near
 mov ax,0b800h
 mov es,ax
 xor di,di
biotextfill:
 mov ax,1741h
 mov es:[di],ax
 mov word ptr bltref[di],ax
 add di,2
 cmp di,4000
 jb biotextfill
 ; Rows 4..6, columns 10..14, distinct characters and attributes.
 mov di,660
 mov bx,1141h
 mov dx,3
biotextrow:
 mov cx,5
biotextcell:
 mov es:[di],bx
 mov word ptr bltref[di],bx
 add di,2
 loop biotextcell
 add di,150
 add bx,1101h
 dec dx
 jnz biotextrow
 ret
bio_textseed endp
bio_textcompare proc near
 mov ax,0b800h
 mov es,ax
 xor di,di
biotextcompareloop:
 mov ax,word ptr bltref[di]
 mov bx,es:[di]
 call biocheck
 add di,2
 cmp di,4000
 jb biotextcompareloop
 ret
bio_textcompare endp
bio_fillrefrow proc near ; DI first cell, AX expected value.
 mov cx,5
biofillrefloop:
 mov word ptr bltref[di],ax
 add di,2
 loop biofillrefloop
 ret
bio_fillrefrow endp
bio_up proc near
 call bio_textseed
 mov ax,0601h
 mov bh,2fh
 mov cx,040ah
 mov dx,060eh
 int 10h
 mov di,660
 mov ax,2242h
 call bio_fillrefrow
 mov di,820
 mov ax,3343h
 call bio_fillrefrow
 mov di,980
 mov ax,2f20h
 call bio_fillrefrow
 call bio_textcompare
 ret
bio_up endp
bio_down proc near
 call bio_textseed
 mov ax,0701h
 mov bh,2fh
 mov cx,040ah
 mov dx,060eh
 int 10h
 mov di,660
 mov ax,2f20h
 call bio_fillrefrow
 mov di,820
 mov ax,1141h
 call bio_fillrefrow
 mov di,980
 mov ax,2242h
 call bio_fillrefrow
 call bio_textcompare
 ret
bio_down endp
bio_clear proc near
 call bio_textseed
 mov ax,0600h
 mov bh,2fh
 mov cx,040ah
 mov dx,060eh
 int 10h
 mov di,660
 mov ax,2f20h
 call bio_fillrefrow
 mov di,820
 call bio_fillrefrow
 mov di,980
 call bio_fillrefrow
 call bio_textcompare
 ret
bio_clear endp
bio_tty proc near
 call bio_textseed
 mov ah,02h
 xor bx,bx
 mov dx,080ah
 int 10h
 mov ax,0e5ah
 mov bx,0007h
 int 10h
 mov ax,0b800h
 mov es,ax
 mov bx,es:[1300]
 mov ax,175ah
 call biocheck
 mov ah,03h
 xor bx,bx
 int 10h
 mov bx,dx
 mov ax,080bh
 call biocheck
 ret
bio_tty endp
bio_string proc near
 push ds
 pop es
 mov bp,offset biostring
 mov ax,1301h
 mov bx,001eh
 mov cx,4
 mov dx,0914h
 int 10h
 mov ax,0b800h
 mov es,ax
 mov si,offset biostring
 mov di,1480
 mov cx,4
biostringloop:
 lodsb
 mov ah,1eh
 mov bx,es:[di]
 call biocheck
 add di,2
 loop biostringloop
 mov ah,03h
 xor bx,bx
 int 10h
 mov bx,dx
 mov ax,0918h
 call biocheck
 ret
bio_string endp
bio_dac proc near
 mov ax,1010h
 mov bx,13
 mov dh,9
 mov cx,111dh
 int 10h
 mov ax,1015h
 mov bx,13
 int 10h
 mov bx,cx
 mov ax,111dh
 call biocheck
 movzx bx,dh
 mov ax,9
 call biocheck
 mov dx,03c7h
 mov al,13
 out dx,al
 mov dx,03c9h
 in al,dx
 movzx bx,al
 mov ax,9
 call biocheck
 in al,dx
 movzx bx,al
 mov ax,17
 call biocheck
 in al,dx
 movzx bx,al
 mov ax,29
 call biocheck
 ret
bio_dac endp
bio_dacblock proc near
 push ds
 pop es
 mov ax,1012h
 mov bx,20
 mov cx,3
 mov dx,offset biocolors
 int 10h
 mov ax,1017h
 mov bx,20
 mov cx,3
 mov dx,offset bioreadback
 int 10h
 xor si,si
 mov cx,9
biodacloop:
 movzx ax,biocolors[si]
 movzx bx,bioreadback[si]
 call biocheck
 inc si
 loop biodacloop
 ret
bio_dacblock endp
bio_map_save proc near
 mov dx,03ceh
 in al,dx
 mov biogcidx,al
 mov si,0
biogcsaveloop:
 mov ax,si
 add al,4
 out dx,al
 inc dx
 in al,dx
 mov biogcsave[si],al
 dec dx
 inc si
 cmp si,3
 jb biogcsaveloop
 mov dx,03c4h
 in al,dx
 mov bioseqidx,al
 mov al,4
 out dx,al
 inc dx
 in al,dx
 mov bioseq4,al
 ret
bio_map_save endp
bio_map_restore proc near
 mov dx,03ceh
 xor si,si
biogcrestoreloop:
 mov ax,si
 add al,4
 mov ah,biogcsave[si]
 out dx,ax
 inc si
 cmp si,3
 jb biogcrestoreloop
 mov al,biogcidx
 out dx,al
 mov dx,03c4h
 mov al,4
 mov ah,bioseq4
 out dx,ax
 mov al,bioseqidx
 out dx,al
 ret
bio_map_restore endp
bio_font proc near
 mov ax,0003h
 int 10h
 mov ax,1114h
 xor bx,bx
 int 10h
 mov ax,1130h
 mov bh,6
 int 10h
 mov bx,cx
 mov ax,16
 call biocheck
 cmp cx,16
 jne biofontbad
 mov ax,es
 cmp ax,0c000h
 jb biofontbad
 cmp bp,0f000h
 ja biofontbad
 xor si,si
 mov cx,4096
biofontcopy:
 mov al,es:[bp]
 mov bltref[si],al
 inc bp
 inc si
 loop biofontcopy
 call bio_map_save
 mov dx,03c4h
 mov ax,0604h
 out dx,ax
 mov dx,03ceh
 mov ax,0204h
 out dx,ax
 mov ax,0005h
 out dx,ax
 mov ax,0406h
 out dx,ax
 mov ax,0a000h
 mov es,ax
 xor si,si
 xor di,di
 mov bp,256
biofontglyph:
 mov cx,16
biofontrow:
 movzx ax,bltref[si]
 movzx bx,byte ptr es:[di]
 call biocheck
 inc si
 inc di
 loop biofontrow
 add di,16
 dec bp
 jnz biofontglyph
 call bio_map_restore
 ret
biofontbad:
 mov ax,16
 xor bx,bx
 call biocheck
 ret
bio_font endp
bio_packed proc near
 mov ax,0013h
 int 10h
 mov reportedmode,13h
 mov ax,0c2ah
 xor bx,bx
 mov cx,17
 mov dx,23
 int 10h
 mov ah,0dh
 xor bx,bx
 mov cx,17
 mov dx,23
 int 10h
 movzx bx,al
 mov ax,2ah
 call biocheck
 mov ax,0a000h
 mov es,ax
 movzx bx,byte ptr es:[7377]
 mov ax,2ah
 call biocheck
 movzx bx,byte ptr es:[7376]
 xor ax,ax
 call biocheck
 ret
bio_packed endp
bio_planecheck proc near
 call bio_map_save
 mov dx,03ceh
 mov ax,0005h
 out dx,ax
 mov ax,0a000h
 mov es,ax
 xor si,si
bioplaneloop:
 mov ax,si
 mov ah,al
 mov al,4
 out dx,ax
 mov al,es:[1842]
 and al,40h
 movzx bx,al
 mov cx,si
 mov al,bioexpected
 shr al,cl
 and ax,1
 shl ax,6
 call biocheck
 inc si
 cmp si,4
 jb bioplaneloop
 call bio_map_restore
 ret
bio_planecheck endp
bio_planar proc near
 mov ax,0012h
 int 10h
 mov reportedmode,12h
 mov ax,0c0dh
 xor bx,bx
 mov cx,17
 mov dx,23
 int 10h
 mov ah,0dh
 xor bx,bx
 mov cx,17
 mov dx,23
 int 10h
 movzx bx,al
 mov ax,0dh
 call biocheck
 mov bioexpected,0dh
 call bio_planecheck
 mov ax,0c8fh
 xor bx,bx
 mov cx,17
 mov dx,23
 int 10h
 mov ah,0dh
 xor bx,bx
 mov cx,17
 mov dx,23
 int 10h
 movzx bx,al
 mov ax,2
 call biocheck
 mov bioexpected,2
 call bio_planecheck
 ret
bio_planar endp
testbios proc near
 call info
 cmp resultcode,0
 jne bioskip
 cmp cirrus,1
 jne bioskip
 mov al,chip
 and al,0fch
 cmp al,0a0h
 je bioguardok
 cmp al,0a8h
 jne bioskip
bioguardok:
 call savemode
 mov testname,offset kindbios
 mov reportedmode,3
 mov cycle,1
 mov biodesc,0
biocaseloop:
 call pollabort
 cmp aborted,0
 jne bioabort
 mov errors,0
 mov firstvalid,0
 mov firstbank,0
 mov firstoffset,0
 mov firstexpected,0
 mov firstactual,0
 mov dx,offset bioprefix
 call puts
 movzx eax,cycle
 call decimal
 mov dx,offset regcomma
 call puts
 mov si,biodesc
 mov dx,bionames[si]
 call puts
 call newline
 mov si,biodesc
 call word ptr biocalls[si]
 IFDEF INJECT_VGA_ERROR
 mov ax,1
 xor bx,bx
 call biocheck
 ENDIF
 call reporttest
 cmp resultcode,0
 jne biocleanup
 inc completed
 add biodesc,2
 inc cycle
 cmp cycle,BIO_COUNT+1
 jb biocaseloop
 jmp biocleanup
bioabort:
 call reporttest
biocleanup:
 call restoremode
 cmp oldvbevalid,0
 je biochecklegacy
 mov ax,4f03h
 int 10h
 cmp ax,004fh
 jne biobadrestore
 and bx,3fffh
 cmp bx,oldvbemode
 jne biobadrestore
 jmp biogoodrestore
biochecklegacy:
 mov ah,0fh
 int 10h
 and al,7fh
 cmp al,oldmode
 jne biobadrestore
biogoodrestore:
 mov dx,offset biorestored
 call puts
 ret
biobadrestore:
 mov resultcode,3
 mov dx,offset biorestorebad
 call puts
 ret
bioskip:
 cmp resultcode,0
 jne bioskipkeep
 mov resultcode,2
bioskipkeep:
 mov dx,offset bioskipmsg
 call puts
 ret
testbios endp
