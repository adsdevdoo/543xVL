; MK-543xVL diagnostics: original project code, 386+ real-mode DOS.
; INFO is read-only except restoring indexed VGA register selectors.
; TEST/VBE intentionally overwrite video memory and clear the restored screen.
.model tiny
.386
.code
org 100h
start: jmp main

banner db 'DIAG543X 1.0 - MK-543xVL diagnostic utility',13,10,'$'
helpmsg db 'Usage: DIAG543X [INFO | TEST | VBE | PATTERN | AUTO]',13,10
 db 'INFO    ROM header/checksum, VBE memory and Cirrus ID (default)',13,10
 db 'TEST    destructive 64 KiB VGA mode 13h memory test',13,10
 db 'VBE     destructive full reported banked VRAM test (up to 4 MiB)',13,10
 db 'PATTERN RGB/gray ramps; 1..5 fills, G ramps, H grid, Esc restores mode',13,10
 db 'AUTO    INFO + TEST + VBE, no keyboard interaction',13,10
 db 'Run in real DOS. Tests clear the display. No ROM programming.',13,10,'$'
rommsg db 'C000 ROM: $'
badrom db 'invalid/missing 55 AA header or length',13,10,'$'
sizemsg db ' KiB; checksum=0x$'
sumok db ' OK',13,10,'$'
sumbad db ' FAIL',13,10,'$'
nomsg db 'VBE not available',13,10,'$'
vbemsg db 'VBE memory: $'
kbmsg db ' KiB; OEM: $'
chipmsg db 'Cirrus CR27=0x$'
gd30 db ' (GD5430-family; GD5440 needs package-marking check)',13,10,'$'
gd34 db ' (GD5434)',13,10,'$'
chip_unknown db ' (unmapped ID)',13,10,'$'
notcirrus db 'Cirrus ROM signature not found; extended registers not accessed.',13,10,'$'
basicmsg db 'TEST: 64 KiB VGA window, five write/read passes...',13,10,'$'
fullmsg db 'VBE: five write-all/read-all passes; banked memory KiB = $'
passmsg db 'PASS: no mismatching words.',13,10,'$'
failmsg db 'FAIL: mismatching words = $'
skipmsg db 'SKIP: unsupported VBE mode/window/granularity/memory size.',13,10,'$'
bankfail db 'FAIL: VBE bank/mode operation failed.',13,10,'$'
nl db 13,10,'$'
patterns dw 0000h,0ffffh,05555h,0aaaah
errors dd 0
bank dw 0
banks dw 1
stride dw 1
window dw 0a000h
passnum db 0
usevbe db 0
vbeok db 0
fatal db 0
resultcode db 0
autoflag db 0
oldmode db 3
oldvbemode dw 3
oldvbevalid db 0
romblocks db 0
cirrus db 0
seqidx db 0
seq6 db 0
cridx db 0
chip db 0
vbeinfo db 512 dup(0)
modeinfo db 256 dup(0)

puts proc near
 push ax
 mov ah,9
 int 21h
 pop ax
 ret
puts endp
newline proc near
 push dx
 mov dx,offset nl
 call puts
 pop dx
 ret
newline endp
hexbyte proc near
 push ax
 push bx
 push cx
 push dx
 mov bl,al
 mov cx,2
hexloop:
 rol bl,4
 mov dl,bl
 and dl,0fh
 add dl,'0'
 cmp dl,'9'
 jbe hexout
 add dl,7
hexout:
 mov ah,2
 int 21h
 loop hexloop
 pop dx
 pop cx
 pop bx
 pop ax
 ret
hexbyte endp
decimal proc near ; unsigned EAX
 pushad
 xor cx,cx
 mov ebx,10
decloop:
 xor edx,edx
 div ebx
 push dx
 inc cx
 test eax,eax
 jnz decloop
decout:
 pop dx
 add dl,'0'
 mov ah,2
 int 21h
 loop decout
 popad
 ret
decimal endp

queryvbe proc near
 push es
 push ds
 pop es
 mov di,offset vbeinfo
 mov dword ptr [di],32454256h ; VBE2, accepts a VESA 1.x response too
 mov ax,4f00h
 int 10h
 mov vbeok,0
 cmp ax,004fh
 jne vbedone
 cmp dword ptr vbeinfo,41534556h ; VESA
 jne vbedone
 mov vbeok,1
vbedone:
 pop es
 ret
queryvbe endp

info proc near
 mov dx,offset rommsg
 call puts
 push es
 mov ax,0c000h
 mov es,ax
 cmp word ptr es:[0],0aa55h
 jne invalidrom
 mov al,es:[2]
 cmp al,0
 je invalidrom
 cmp al,128
 ja invalidrom
 mov romblocks,al
 movzx eax,al
 shr eax,1
 call decimal
 mov dx,offset sizemsg
 call puts
 movzx cx,romblocks
 shl cx,9
 xor si,si
 xor bl,bl
sumloop:
 add bl,es:[si]
 inc si
 loop sumloop
 mov al,bl
 call hexbyte
 mov dx,offset sumok
 test bl,bl
 jz printsum
 mov dx,offset sumbad
 mov resultcode,1
printsum:
 call puts
 ; Search the declared image only, allowing six bytes for "Cirrus".
 movzx ecx,romblocks
 shl ecx,9
 sub ecx,5
 xor si,si
scanrom:
 mov al,es:[si]
 or al,20h
 cmp al,'c'
 jne nextsig
 mov eax,es:[si+1]
 or eax,20202020h
 cmp eax,75727269h ; irru
 jne nextsig
 mov al,es:[si+5]
 or al,20h
 cmp al,'s'
 jne nextsig
 mov cirrus,1
 jmp romdone
nextsig:
 inc si
 dec ecx
 jnz scanrom
 jmp romdone
invalidrom:
 mov dx,offset badrom
 call puts
 mov resultcode,1
romdone:
 pop es
 call queryvbe
 cmp vbeok,1
 jne novbe
 mov dx,offset vbemsg
 call puts
 movzx eax,word ptr vbeinfo+18
 shl eax,6
 call decimal
 mov dx,offset kbmsg
 call puts
 push es
 les si,dword ptr vbeinfo+6
 mov cx,128
oemloop:
 mov dl,es:[si]
 test dl,dl
 jz oemdone
 cmp dl,32
 jb oemdone
 cmp dl,126
 ja oemdone
 mov ah,2
 int 21h
 inc si
 loop oemloop
oemdone:
 pop es
 call newline
 jmp getchip
novbe:
 mov dx,offset nomsg
 call puts
getchip:
 cmp cirrus,1
 je cirrusid
 mov dx,offset notcirrus
 call puts
 ret
cirrusid:
 ; Preserve the SR6 unlock value and both index selectors.
 mov dx,03c4h
 in al,dx
 mov seqidx,al
 mov al,6
 out dx,al
 inc dx
 in al,dx
 mov seq6,al
 mov al,12h
 out dx,al
 mov dx,03cch
 in al,dx
 and al,1
 mov dx,03b4h
 jz crtcport
 mov dx,03d4h
crtcport:
 in al,dx
 mov cridx,al
 mov al,27h
 out dx,al
 inc dx
 in al,dx
 mov chip,al
 dec dx
 mov al,cridx
 out dx,al
 mov dx,03c4h
 mov al,6
 out dx,al
 inc dx
 mov al,seq6
 out dx,al
 dec dx
 mov al,seqidx
 out dx,al
 mov dx,offset chipmsg
 call puts
 mov al,chip
 call hexbyte
 and al,0fch
 mov dx,offset gd30
 cmp al,0a0h
 je chipprint
 mov dx,offset gd34
 cmp al,0a8h
 je chipprint
 mov dx,offset chip_unknown
chipprint:
 call puts
 ret
info endp

savemode proc near
 mov ah,0fh
 int 10h
 and al,7fh
 mov oldmode,al
 mov oldvbevalid,0
 mov ax,4f03h
 int 10h
 cmp ax,004fh
 jne saveret
 mov oldvbevalid,1
 and bx,3fffh
 mov oldvbemode,bx
saveret: ret
savemode endp
restoremode proc near
 cmp oldvbevalid,1
 jne restorelegacy
 mov ax,4f02h
 mov bx,oldvbemode
 int 10h
 cmp ax,004fh
 je restored
restorelegacy:
 xor ah,ah
 mov al,oldmode
 int 10h
restored: ret
restoremode endp
setbank proc near
 cmp usevbe,0
 je bankready
 push bx
 push cx
 push si
 push di
 push bp
 mov ax,bank
 mul stride
 mov dx,ax
 xor bx,bx ; window A, set bank
 mov ax,4f05h
 int 10h
 cmp ax,004fh
 je bankpop
 mov fatal,1
bankpop:
 pop bp
 pop di
 pop si
 pop cx
 pop bx
bankready:
 mov ax,window
 mov es,ax
 ret
setbank endp
wordpattern proc near
 mov ax,di
 xor ax,bank
 cmp passnum,0
 je patret
 xor bx,bx
 mov bl,passnum
 dec bx
 shl bx,1
 mov ax,patterns[bx]
patret: ret
wordpattern endp
memorytest proc near
 mov errors,0
 mov fatal,0
 mov passnum,0
passloop:
 mov bank,0
writebank:
 call setbank
 cmp fatal,0
 jne memret
 xor di,di
writeword:
 call wordpattern
 stosw
 test di,di
 jnz writeword
 inc bank
 mov ax,bank
 cmp ax,banks
 jb writebank
 ; Verify only AFTER writing every bank, to catch mirrored/aliased banks.
 mov bank,0
readbank:
 call setbank
 cmp fatal,0
 jne memret
 IFDEF INJECT_ERROR
 xor word ptr es:[0],1 ; Test-only build: verify that failures are reported.
 ENDIF
 xor di,di
readword:
 call wordpattern
 cmp ax,es:[di]
 je wordok
 inc errors
wordok:
 add di,2
 jnz readword
 inc bank
 mov ax,bank
 cmp ax,banks
 jb readbank
 inc passnum
 cmp passnum,5
 jb passloop
memret:
 push ds
 pop es
 ret
memorytest endp
reporttest proc near
 cmp fatal,0
 jne reportfatal
 cmp errors,0
 jne reportbad
 mov dx,offset passmsg
 call puts
 ret
reportbad:
 mov resultcode,1
 mov dx,offset failmsg
 call puts
 mov eax,errors
 call decimal
 call newline
 ret
reportfatal:
 mov resultcode,3
 mov dx,offset bankfail
 call puts
 ret
reporttest endp
testvga proc near
 mov dx,offset basicmsg
 call puts
 call savemode
 mov ax,13h
 int 10h
 mov usevbe,0
 mov banks,1
 mov window,0a000h
 call memorytest
 call restoremode
 call reporttest
 ret
testvga endp
testvbe proc near
 call queryvbe
 cmp vbeok,1
 jne unsupported
 mov ax,word ptr vbeinfo+18
 cmp ax,1
 jb unsupported
 cmp ax,64
 ja unsupported
 mov banks,ax
 push ds
 pop es
 mov di,offset modeinfo
 mov ax,4f01h
 mov cx,101h ; standard 640x480x8 banked packed-pixel mode
 int 10h
 cmp ax,004fh
 jne unsupported
 test word ptr modeinfo,1
 jz unsupported
 mov al,modeinfo+2
 and al,7
 cmp al,7 ; supported, readable and writable window A
 jne unsupported
 cmp word ptr modeinfo+6,64
 jne unsupported
 cmp byte ptr modeinfo+24,1
 jne unsupported
 cmp byte ptr modeinfo+25,8
 jne unsupported
 cmp byte ptr modeinfo+27,4
 jne unsupported
 mov bx,word ptr modeinfo+4
 test bx,bx
 jz unsupported
 cmp bx,64
 ja unsupported
 mov ax,64
 xor dx,dx
 div bx
 test dx,dx
 jnz unsupported
 mov stride,ax
 mov ax,word ptr modeinfo+8
 cmp ax,0a000h
 jne unsupported
 mov window,ax
 mov dx,offset fullmsg
 call puts
 movzx eax,banks
 shl eax,6
 call decimal
 call newline
 call savemode
 mov ax,4f02h
 mov bx,101h
 int 10h
 cmp ax,004fh
 jne modefailed
 mov usevbe,1
 call memorytest
 call restoremode
 call reporttest
 ret
modefailed:
 mov fatal,1
 call restoremode
 call reporttest
 ret
unsupported:
 mov dx,offset skipmsg
 call puts
 cmp resultcode,0
 jne skipret
 mov resultcode,2
skipret: ret
testvbe endp

palette proc near
 mov dx,03c8h
 xor al,al
 out dx,al
 inc dx
 xor bx,bx
palentry:
 mov cx,3
 xor si,si
palcomponent:
 mov al,bl
 and al,63
 mov ah,bl
 shr ah,6
 cmp ah,3
 je palout
 cmp ah,byte ptr cs:component[si]
 je palout
 xor al,al
palout:
 out dx,al
 inc si
 loop palcomponent
 inc bx
 cmp bx,256
 jb palentry
 ret
component db 0,1,2
palette endp
ramps proc near
 mov ax,0a000h
 mov es,ax
 xor di,di
 xor bp,bp ; y
ramprow:
 xor si,si ; x
ramppixel:
 mov ax,bp
 mov bx,50
 xor dx,dx
 div bx
 shl ax,6
 mov cl,al
 mov ax,si
 xor dx,dx
 mov bx,5
 div bx
 add al,cl
 stosb
 inc si
 cmp si,320
 jb ramppixel
 inc bp
 cmp bp,200
 jb ramprow
 ret
ramps endp
grid proc near
 mov ax,0a000h
 mov es,ax
 xor di,di
 xor bp,bp
gridrow:
 xor si,si
gridpixel:
 xor al,al
 test si,15
 jz gridwhite
 test bp,15
 jnz gridwrite
gridwhite: mov al,255
gridwrite:
 stosb
 inc si
 cmp si,320
 jb gridpixel
 inc bp
 cmp bp,200
 jb gridrow
 ret
grid endp
visual proc near
 call savemode
 mov ax,13h
 int 10h
 call palette
 call ramps
 cmp autoflag,1
 je visdone
viskey:
 xor ah,ah
 int 16h
 cmp al,27
 je visdone
 or al,20h
 cmp al,'g'
 je visramp
 cmp al,'h'
 je visgrid
 cmp al,'1'
 jb viskey
 cmp al,'5'
 ja viskey
 sub al,'1'
 cmp al,4
 je blackfill
 shl al,6
 add al,63
 jmp fillcolor
blackfill: xor al,al
fillcolor:
 mov ah,al
 mov bx,ax
 mov ax,0a000h
 mov es,ax
 mov ax,bx
 xor di,di
 mov cx,32000
 rep stosw
 jmp viskey
visramp:
 call ramps
 jmp viskey
visgrid:
 call grid
 jmp viskey
visdone:
 call restoremode
 push ds
 pop es
 ret
visual endp

main:
 cld
 push cs
 pop ds
 push cs
 pop es
 mov dx,offset banner
 call puts
 mov si,81h
 xor cx,cx
 mov cl,ds:[80h]
skipspace:
 jcxz doinfo
 lodsb
 dec cx
 cmp al,' '
 je skipspace
 cmp al,'/'
 je skipspace
 cmp al,'-'
 je skipspace
 and al,0dfh
 cmp al,'I'
 je doinfo
 cmp al,'T'
 je dotest
 cmp al,'V'
 je dovbe
 cmp al,'P'
 je dopattern
 cmp al,'A'
 je doauto
 mov dx,offset helpmsg
 call puts
 jmp quit
doinfo: call info
 jmp quit
dotest: call testvga
 jmp quit
dovbe: call testvbe
 jmp quit
dopattern:
 mov dx,offset helpmsg
 call puts
 call visual
 jmp quit
doauto:
 mov autoflag,1
 call info
 call testvga
 call testvbe
 call visual
quit:
 mov ah,4ch
 mov al,resultcode
 int 21h
end start
