; MK-543xVL diagnostics: original project code, 386+ real-mode DOS.
; INFO is read-only except restoring indexed VGA register selectors.
; TEST/VBE intentionally overwrite video memory and clear the restored screen.
.model tiny
.386
.code
org 100h
start: jmp main

banner db 'DIAG543X 1.6 - MK-543xVL diagnostic utility',13,10,'$'
helpmsg db 'BLT tests ten hardware BitBLT operations against CPU reference; destroys scratch VRAM.',13,10
 db 'Usage: DIAG543X [INFO | REGS | BLT | BLTEXT | BIOS | TEST | VBE | PATTERN | AUTO | BURN n | MODES | MODETEST | WALK | RANDOM | MARCH | DEEP]',13,10
 db 'INFO    ROM header/checksum, VBE memory and Cirrus ID (default)',13,10
 db 'REGS    guarded read-only Cirrus register snapshot; restores selectors',13,10
 db 'BLTEXT  64 seeded BitBLTs, 128 KiB reference/guards, overlap and bank edges',13,10
 db 'BIOS    14 text/cursor/scroll/font/palette/pixel cases; clears display',13,10
 db 'TEST    destructive 64 KiB VGA mode 13h memory test',13,10
 db 'VBE     destructive full reported banked VRAM test (up to 4 MiB)',13,10
 db 'PATTERN RGB/gray ramps; 1..5 fills, G ramps, H grid, Esc restores mode',13,10
 db 'AUTO    INFO + TEST + VBE, no keyboard interaction',13,10
 db 'BURN n  repeat TEST + VBE 1..9999 times (default 10); Esc aborts',13,10
 db 'MODES   list BIOS-reported VBE modes; MODETEST sets/checks graphics modes',13,10
 db 'WALK/RANDOM/MARCH full banked VRAM; DEEP runs all three, stops on error',13,10
 db 'RESULT/MODE/SUMMARY CSV lines can be converted with report.py',13,10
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
fullmsg db 'Banked VRAM test; reported memory KiB = $'
passmsg db 'PASS: no mismatching words.',13,10,'$'
failmsg db 'FAIL: mismatching words = $'
skipmsg db 'SKIP: unsupported VBE mode/window/granularity/memory size.',13,10,'$'
bankfail db 'FAIL: VBE bank/mode operation failed.',13,10,'$'
nl db 13,10,'$'
algorithm db 0 ; 0=legacy, 1=walking bits, 2=xorshift32, 3=word March C-
passlimit db 5
rngstate dd 0
marchstep db 0
bankerrors dd 64 dup(0)
biterrors dd 16 dup(0)
samplecount dw 0
samples dw 256 dup(0) ; first 64 events: bank, byte offset, expected, actual
kindwalk db 'WALK','$'
kindrandom db 'RANDOM','$'
kindmarch db 'MARCH','$'
cmdwalk db 'WALK',0
cmdrandom db 'RANDOM',0
cmdmarch db 'MARCH',0
cmddeep db 'DEEP',0
bankprefix db 'BANK,','$'
bitprefix db 'BIT,','$'
errorprefix db 'ERROR,','$'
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
firstbank dw 0
firstoffset dw 0
firstexpected dw 0
firstactual dw 0
firstvalid db 0
aborted db 0
cycle dw 1
completed dw 0
requested dw 10
totalerrors dd 0
startticks dd 0
reportedmode dw 13h
testname dw offset kindtest
csvstatus dw offset statuspass
kindtest db 'TEST','$'
kindvbe db 'VBE','$'
kindmode db 'MODETEST','$'
statuspass db 'PASS','$'
statusfail db 'FAIL','$'
statusskip db 'SKIP','$'
statuserror db 'ERROR','$'
statusabort db 'ABORT','$'
resultprefix db 'RESULT,','$'
summaryprefix db 'SUMMARY,','$'
modeprefix db 'MODE,','$'
modequerybad db 'QUERY_FAILED',13,10,'$'
modeavailable db 'AVAILABLE',13,10,'$'
modeunsupported db 'UNSUPPORTED',13,10,'$'
firstmsg db 'First mismatch: bank/offset/expected/actual = $'
abortmsg db 'ABORT: Escape requested; previous mode restored.',13,10,'$'
listbad db 'FAIL: invalid or unterminated VBE mode list.',13,10,'$'
cyclesmsg db 'BURN: requested cycles = $'
cmdinfo db 'INFO',0
cmdregs db 'REGS',0
cmdblt db 'BLT',0
cmdbltext db 'BLTEXT',0
cmdbios db 'BIOS',0
bltext db 0
kindbltext db 'BLTEXT','$'
xtsuite db 'BLTSUITE,EXTENDED,64,1412534279',13,10,'$'
xtmsg db 'BLTEXT: 128 KiB scratch; 64 reproducible CPU-reference cases.',13,10,'$'
xtmemfail db 'BLTERROR,REFERENCE_ALLOCATION',13,10,'$'
xtrefseg dw 0
xtstride dw 0
xtbank dw 0
xtwanted dw 0
xtdesc dw 0
xtsrc dd 0
xtdst dd 0
xtstep dd 1
xtrow dw 0
include BLTEXT.INC
kindblt db 'BLT','$'
bltmsg db 'BLT: destructive 8 KiB scratch, ten CPU-reference cases; 8-bit pixels.',13,10,'$'
bltskipmsg db 'BLTSKIP,UNSUPPORTED_CHIP_OR_MODE',13,10,'$'
bltfailmsg dw offset blttimeoutmsg
xtbankfail db 'BLTERROR,BANK',13,10,'$'
blttimeoutmsg db 'BLTERROR,TIMEOUT',13,10,'$'
bltcaseprefix db 'BLTCASE,','$'
bltrestoreok db 'BLTRESTORE,PASS',13,10,'$'
bltrestorebad db 'BLTRESTORE,FAIL',13,10,'$'
bltidx db 0
bltseqidx db 0
bltseq6 db 0
bltregs db 20h,21h,22h,23h,24h,25h,26h,27h,28h,29h,2ah,2ch,2dh,2eh,30h,32h
bltsaved db 16 dup(0)
bltmask db 0
bltdesc dw 0
bltrow dw 0
bltstep dw 1
blttick dd 0
bltstarted db 0
bltref db 8192 dup(0)
; src,dest,width,height,pitch, mode,ROP: pitches <=255 satisfy early 5434 restrictions.
bltcases label byte
 dw 0100h,1000h,32,8,128
 db 0,0dh
 dw 0100h,1000h,31,7,128
 db 0,59h
 dw 0100h,1000h,33,6,128
 db 0,05h
 dw 0100h,1000h,29,5,128
 db 0,6dh
 dw 0100h,1000h,32,8,128
 db 0,0d0h
 dw 0100h,1000h,32,8,128
 db 0,00h
 dw 0100h,1000h,32,8,128
 db 0,0eh
 dw 0320h,0300h,48,4,128
 db 0,0dh
 dw 04afh,04cfh,48,4,128
 db 1,0dh
 dw 0080h,1000h,29,7,128
 db 40h,0dh
regstart db 'REGDUMP,1',13,10,'$'
regdone db 'REGEND,RESTORED',13,10,'$'
regskip db 'REGSKIP,UNSUPPORTED_CHIP',13,10,'$'
regsr db 'REG,SR,','$'
regcr db 'REG,CR,','$'
reggr db 'REG,GR,','$'
regcomma db ',','$'
regindices db 0fh,16h,1eh,1fh
regvalues db 4 dup(0)
regcr11 db 0
reggr18 db 0
reggridx db 0
regcrport dw 0
cmdtest db 'TEST',0
cmdvbe db 'VBE',0
cmdpattern db 'PATTERN',0
cmdauto db 'AUTO',0
cmdburn db 'BURN',0
cmdmodes db 'MODES',0
cmdmodetest db 'MODETEST',0
command db 12 dup(0)
argsleft dw 0
argsptr dw 0
modetestflag db 0
modetested dw 0
modecount dw 0
modeindex dw 0
modelist dw 256 dup(0)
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

; A bounded snapshot, not a register editor. Only documented SR/CR registers
; are read, plus GR18 on the A0 family where that register is implemented.
; No timing/mode/clock register is written. The SR6 unlock and selectors are
; restored before interrupts or DOS output resume.
registers proc near
 call info
 cmp cirrus,1
 jne regunsupported
 mov al,chip
 and al,0fch
 cmp al,0a0h
 je regcapture
 cmp al,0a8h
 jne regunsupported
regcapture:
 pushf
 cli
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
 xor si,si
regreadsr:
 mov dx,03c4h
 mov al,regindices[si]
 out dx,al
 inc dx
 in al,dx
 mov regvalues[si],al
 inc si
 cmp si,4
 jb regreadsr
 mov dx,03cch
 in al,dx
 and al,1
 mov dx,03b4h
 jz regcrready
 mov dx,03d4h
regcrready:
 mov regcrport,dx
 in al,dx
 mov cridx,al
 mov al,11h
 out dx,al
 inc dx
 in al,dx
 mov regcr11,al
 dec dx
 mov al,cridx
 out dx,al
 mov al,chip
 and al,0fch
 cmp al,0a0h
 jne regrestore
 mov dx,03ceh
 in al,dx
 mov reggridx,al
 mov al,18h
 out dx,al
 inc dx
 in al,dx
 mov reggr18,al
 dec dx
 mov al,reggridx
 out dx,al
regrestore:
 mov dx,03c4h
 mov al,6
 out dx,al
 inc dx
 mov al,seq6
 out dx,al
 dec dx
 mov al,seqidx
 out dx,al
 popf
 mov dx,offset regstart
 call puts
 xor si,si
regprintsr:
 mov dx,offset regsr
 call puts
 mov al,regindices[si]
 call hexbyte
 mov dx,offset regcomma
 call puts
 mov al,regvalues[si]
 call hexbyte
 call newline
 inc si
 cmp si,4
 jb regprintsr
 mov dx,offset regcr
 call puts
 mov al,27h
 call hexbyte
 mov dx,offset regcomma
 call puts
 mov al,chip
 call hexbyte
 call newline
 mov dx,offset regcr
 call puts
 mov al,11h
 call hexbyte
 mov dx,offset regcomma
 call puts
 mov al,regcr11
 call hexbyte
 call newline
 mov al,chip
 and al,0fch
 cmp al,0a0h
 jne regfinish
 mov dx,offset reggr
 call puts
 mov al,18h
 call hexbyte
 mov dx,offset regcomma
 call puts
 mov al,reggr18
 call hexbyte
 call newline
regfinish:
 mov dx,offset regdone
 call puts
 ret
regunsupported:
 mov dx,offset regskip
 call puts
 mov resultcode,2
 ret
registers endp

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
 push dx ; requested 16-bit VBE bank, not only DL
 xor bx,bx ; window A, set bank
 mov ax,4f05h
 int 10h
 cmp ax,004fh
 jne banksetfailed
 mov bx,0100h ; window A, get bank: reject silent truncation/aliasing
 mov ax,4f05h
 int 10h
 pop cx
 cmp ax,004fh
 jne bankinvalid
 IFDEF INJECT_BANK_WRAP
 xor dx,1
 ENDIF
 IFDEF INJECT_FIRST_MODE_WRAP
 cmp reportedmode,101h
 jne banknotinjected
 xor dx,1
banknotinjected:
 ENDIF
 cmp dx,cx
 je bankpop
 jmp bankinvalid
banksetfailed:
 pop cx
bankinvalid:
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
seedrandom proc near
 movzx eax,bank
 shl eax,16
 xor eax,0543a005h
 mov rngstate,eax
 ret
seedrandom endp
wordpattern proc near
 cmp algorithm,1
 je walkingpattern
 cmp algorithm,2
 je randompattern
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
walkingpattern:
 push cx
 mov cl,passnum
 and cl,15
 mov ax,1
 shl ax,cl
 cmp passnum,16
 jb walkready
 not ax
walkready:
 pop cx
 ret
randompattern:
 push edx
 mov eax,rngstate
 mov edx,eax
 shl edx,13
 xor eax,edx
 mov edx,eax
 shr edx,17
 xor eax,edx
 mov edx,eax
 shl edx,5
 xor eax,edx
 mov rngstate,eax
 pop edx
 ret

; AX expected, ES:[DI] actual. Count every mismatching word and XOR bit.
recorderror proc near
 pushad
 inc errors
 mov bx,bank
 shl bx,2
 inc dword ptr bankerrors[bx]
 mov bx,ax
 xor bx,es:[di]
 xor si,si
 mov cx,16
bitcount:
 shr bx,1
 jnc bitnext
 inc dword ptr biterrors[si]
bitnext:
 add si,4
 loop bitcount
 cmp firstvalid,0
 jne firstsaved
 mov firstvalid,1
 mov firstexpected,ax
 mov bx,es:[di]
 mov firstactual,bx
 mov firstoffset,di
 mov bx,bank
 mov firstbank,bx
firstsaved:
 cmp samplecount,64
 jae sampleready
 mov si,samplecount
 shl si,3
 mov bx,bank
 mov samples[si],bx
 mov samples[si+2],di
 mov samples[si+4],ax
 mov bx,es:[di]
 mov samples[si+6],bx
 inc samplecount
sampleready:
 popad
 ret
recorderror endp

histogram proc near
 pushad
 xor si,si
histbank:
 cmp dword ptr bankerrors[si],0
 je histbanknext
 mov dx,offset bankprefix
 call puts
 mov dx,testname
 call puts
 call comma
 mov ax,si
 shr ax,2
 call hexword
 call comma
 mov eax,bankerrors[si]
 call decimal
 call newline
histbanknext:
 add si,4
 cmp si,256
 jb histbank
 xor si,si
histbit:
 cmp dword ptr biterrors[si],0
 je histbitnext
 mov dx,offset bitprefix
 call puts
 mov dx,testname
 call puts
 call comma
 movzx eax,si
 shr eax,2
 call decimal
 call comma
 mov eax,biterrors[si]
 call decimal
 call newline
histbitnext:
 add si,4
 cmp si,64
 jb histbit
 xor si,si
 xor bp,bp
histsample:
 cmp bp,samplecount
 jae histdone
 mov dx,offset errorprefix
 call puts
 mov dx,testname
 call puts
 mov cx,4
histfield:
 call comma
 mov ax,samples[si]
 call hexword
 add si,2
 loop histfield
 call newline
 inc bp
 jmp histsample
histdone:
 popad
 ret
histogram endp

memorytest proc near
 mov errors,0
 mov firstvalid,0
 mov firstbank,0
 mov firstoffset,0
 mov firstexpected,0
 mov firstactual,0
 mov fatal,0
 mov passnum,0
 mov samplecount,0
 push es
 push ds
 pop es
 mov di,offset bankerrors
 mov cx,80
 xor eax,eax
 rep stosd
 pop es
 cmp algorithm,3
 je marchstart
passloop:
 mov bank,0
writebank:
 call setbank
 cmp fatal,0
 jne memret
 call seedrandom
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
 call seedrandom
 xor di,di
readword:
 call wordpattern
 cmp ax,es:[di]
 je wordok
 call recorderror
wordok:
 add di,2
 jnz readword
 call pollabort
 cmp aborted,0
 jne memret
 inc bank
 mov ax,bank
 cmp ax,banks
 jb readbank
 inc passnum
 mov al,passlimit
 cmp passnum,al
 jb passloop
memret:
 push ds
 pop es
 ret
memorytest endp

; Word-oriented March C- over the entire banked address space:
; up(w0), up(r0,w1), up(r1,w0), down(r0,w1), down(r1,w0), up(r0).
marchstart:
 mov marchstep,0
marchpass:
 mov bank,0
 cmp marchstep,3
 jb marchbank
 cmp marchstep,4
 ja marchbank
 mov ax,banks
 dec ax
 mov bank,ax
marchbank:
 call setbank
 cmp fatal,0
 jne memret
 IFDEF INJECT_ERROR
 cmp marchstep,0
 je marchnoinject
 xor word ptr es:[0],1
marchnoinject:
 ENDIF
 xor di,di
 cmp marchstep,3
 jb marchword
 cmp marchstep,4
 ja marchword
 mov di,0fffeh
marchword:
 xor ax,ax
 cmp marchstep,2
 je marchexpectone
 cmp marchstep,4
 jne marchcheck
marchexpectone:
 not ax
marchcheck:
 cmp marchstep,0
 je marchwritezero
 cmp ax,es:[di]
 je marchmatched
 call recorderror
marchmatched:
 cmp marchstep,5
 je marchadvance
 not ax
marchwritezero:
 mov es:[di],ax
marchadvance:
 cmp marchstep,3
 jb marchup
 cmp marchstep,4
 ja marchup
 sub di,2
 cmp di,0fffeh
 jne marchword
 call pollabort
 cmp aborted,0
 jne memret
 dec bank
 cmp bank,0ffffh
 jne marchbank
 jmp marchnextpass
marchup:
 add di,2
 jnz marchword
 call pollabort
 cmp aborted,0
 jne memret
 inc bank
 mov ax,bank
 cmp ax,banks
 jb marchbank
marchnextpass:
 inc marchstep
 cmp marchstep,6
 jb marchpass
 jmp memret

reporttest proc near
 call histogram
 mov eax,errors
 add totalerrors,eax
 jnc totalsok
 mov totalerrors,0ffffffffh ; saturate rather than wrap
 totalsok:
 mov csvstatus,offset statuspass
 cmp aborted,0
 jne reportabort
 cmp fatal,0
 jne reportfatal
 cmp errors,0
 jne reportbad
 mov dx,offset passmsg
 call puts
 jmp csvresult
reportbad:
 mov resultcode,1
 mov csvstatus,offset statusfail
 mov dx,offset failmsg
 call puts
 mov eax,errors
 call decimal
 call newline
 mov dx,offset firstmsg
 call puts
 mov ax,firstbank
 call hexword
 call comma
 mov ax,firstoffset
 call hexword
 call comma
 mov ax,firstexpected
 call hexword
 call comma
 mov ax,firstactual
 call hexword
 call newline
 jmp csvresult
reportfatal:
 mov resultcode,3
 mov csvstatus,offset statuserror
 mov dx,offset bankfail
 call puts
 jmp csvresult
reportabort:
 mov resultcode,5
 mov csvstatus,offset statusabort
 mov dx,offset abortmsg
 call puts
 jmp csvresult
reporttest endp
testvga proc near
 mov testname,offset kindtest
 mov reportedmode,13h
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
 mov testname,offset kindvbe
 mov passlimit,5
 cmp algorithm,0
 je vbeselected
 mov testname,offset kindwalk
 mov passlimit,32
 cmp algorithm,1
 je vbeselected
 mov testname,offset kindrandom
 mov passlimit,1
 cmp algorithm,2
 je vbeselected
 mov testname,offset kindmarch
vbeselected:
 mov reportedmode,101h
 mov errors,0
 mov firstvalid,0
 mov firstbank,0
 mov firstoffset,0
 mov firstexpected,0
 mov firstactual,0
 call queryvbe
 cmp vbeok,1
 jne unsupported
 mov ax,word ptr vbeinfo+18
 cmp ax,1
 jb unsupported
 cmp ax,64
 ja unsupported
 mov banks,ax
querytestmode:
 mov fatal,0
 push ds
 pop es
 mov di,offset modeinfo
 mov ax,4f01h
 mov cx,reportedmode ; try 640x480x8, then 1280x1024x8 if bank range is truncated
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
 mov bx,reportedmode
 int 10h
 IFDEF INJECT_BIOS_ERROR
 xor ax,ax
 ENDIF
 cmp ax,004fh
 jne modefailed
 mov usevbe,1
 ; Alpine 1.10B mode 101h uses an 8-bit 4 KiB bank register (1 MiB).
 ; Mode 107h has 16 KiB granularity. Probe the last bank before writing
 ; memory, and fall back only when the first mode cannot select it.
 mov ax,banks
 dec ax
 mov bank,ax
 call setbank
 cmp fatal,0
 je bankrangeok
 cmp reportedmode,101h
 jne modefailed
 call restoremode
 mov reportedmode,107h
 jmp querytestmode
bankrangeok:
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
skipret:
 mov csvstatus,offset statusskip
 call csvresult
 ret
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

comma proc near
 push ax
 push dx
 mov dl,','
 mov ah,2
 int 21h
 pop dx
 pop ax
 ret
comma endp
hexword proc near
 push ax
 mov al,ah
 call hexbyte
 pop ax
 call hexbyte
 ret
hexword endp
csvresult proc near
 mov dx,offset resultprefix
 call puts
 mov dx,testname
 call puts
 call comma
 movzx eax,cycle
 call decimal
 call comma
 mov ax,reportedmode
 call hexword
 call comma
 mov ax,firstbank
 call hexword
 call comma
 mov ax,firstoffset
 call hexword
 call comma
 mov ax,firstexpected
 call hexword
 call comma
 mov ax,firstactual
 call hexword
 call comma
 mov eax,errors
 call decimal
 call comma
 mov dx,csvstatus
 call puts
 call newline
 ret
csvresult endp
gettick proc near
 push es
 mov ax,40h
 mov es,ax
 mov eax,es:[6ch]
 pop es
 ret
gettick endp
updatetime proc near
 pushad
 call gettick
 mov ebx,eax
 sub eax,startticks
 jnc timeforward
 add eax,1800b0h ; BIOS midnight wrap; sampled at least once per bank
 timeforward:
 mov startticks,ebx
 add elapsedticks,eax
 jnc timeok
 mov elapsedticks,0ffffffffh
 timeok:
 popad
 ret
updatetime endp
elapsedticks dd 0
pollabort proc near
 push ax
 call updatetime
 IFDEF INJECT_ABORT
 mov aborted,1
 ENDIF
 mov ah,1
 int 16h
 jz noabortkey
 xor ah,ah
 int 16h
 cmp al,27
 jne noabortkey
 mov aborted,1
noabortkey:
 pop ax
 ret
pollabort endp
summary proc near
 call updatetime
 mov dx,offset summaryprefix
 call puts
 movzx eax,completed
 call decimal
 call comma
 mov eax,totalerrors
 call decimal
 call comma
 mov eax,elapsedticks
 call decimal
 call comma
 movzx eax,resultcode
 call decimal
 call newline
 ret
summary endp
iscommand proc near ; DX -> NUL-terminated candidate; ZF indicates exact match
 push si
 push di
 mov si,offset command
 mov di,dx
comparecmd:
 lodsb
 cmp al,[di]
 jne cmddone
 inc di
 test al,al
 jnz comparecmd
cmddone:
 pop di
 pop si
 ret
iscommand endp
modes proc near
 mov modetested,0
 call queryvbe
 cmp vbeok,1
 jne modesunsupported
 mov modecount,0
 push es
 les si,dword ptr vbeinfo+14
 xor bx,bx
copylist:
 cmp si,0fffdh
 ja badlistpop
 mov ax,es:[si]
 cmp ax,0ffffh
 je listready
 cmp bx,512
 jae badlistpop
 mov modelist[bx],ax
 add bx,2
 add si,2
 inc modecount
 jmp copylist
badlistpop:
 pop es
 mov dx,offset listbad
 call puts
 mov resultcode,3
 ret
listready:
 pop es
 cmp modecount,0
 je modesunsupported
 mov modeindex,0
nextmode:
 mov bx,modeindex
 shl bx,1
 mov cx,modelist[bx]
 mov reportedmode,cx
 push ds
 pop es
 mov di,offset modeinfo
 mov ax,4f01h
 int 10h
 cmp ax,004fh
 jne querybad
 IFDEF INJECT_NO_GRAPHICS
 and word ptr modeinfo,0ffefh
 ENDIF
 mov dx,offset modeprefix
 call puts
 mov ax,reportedmode
 call hexword
 call comma
 movzx eax,word ptr modeinfo+18
 call decimal
 call comma
 movzx eax,word ptr modeinfo+20
 call decimal
 call comma
 movzx eax,byte ptr modeinfo+25
 call decimal
 call comma
 mov ax,word ptr modeinfo
 call hexword
 call comma
 mov dx,offset modeavailable
 test word ptr modeinfo,1
 jnz printmode
 mov dx,offset modeunsupported
printmode:
 call puts
 cmp modetestflag,0
 je advance_mode
 mov ax,word ptr modeinfo
 and ax,11h ; supported graphics mode
 cmp ax,11h
 jne advance_mode
 cmp reportedmode,100h
 jb advance_mode
 cmp reportedmode,3fffh ; no mode-setting flag bits in BIOS mode IDs
 ja advance_mode
 inc modetested
 mov testname,offset kindmode
 mov errors,0
 mov firstbank,0
 mov firstoffset,0
 mov firstexpected,0
 mov firstactual,0
 mov csvstatus,offset statuspass
 call savemode
 mov bx,reportedmode
 mov ax,4f02h
 int 10h
 cmp ax,004fh
 jne modecheckbad
 mov ax,4f03h
 int 10h
 cmp ax,004fh
 jne modecheckbad
 and bx,3fffh
 cmp bx,reportedmode
 je modecheckdone
modecheckbad:
 mov resultcode,3
 mov csvstatus,offset statuserror
modecheckdone:
 call restoremode
 call csvresult
 call pollabort
 cmp aborted,0
 je advance_mode
 mov resultcode,5
 ret
querybad:
 mov dx,offset modeprefix
 call puts
 mov ax,reportedmode
 call hexword
 mov dx,offset querybadfields
 call puts
 mov resultcode,3
advance_mode:
 inc modeindex
 mov ax,modeindex
 cmp ax,modecount
 jb nextmode
 cmp modetestflag,0
 je modesreturn
 cmp modetested,0
 jne modesreturn
modesunsupported:
 mov dx,offset skipmsg
 call puts
 cmp resultcode,0
 jne modesreturn
 mov resultcode,2
modesreturn: ret
querybadfields db ',0,0,0,0000,QUERY_FAILED',13,10,'$'
modes endp


; BLT register I/O is only reached after checksum/signature/CR27/VBE guards.
bltwrite proc near ; AL=index AH=value; preserves DX
 push dx
 mov dx,03ceh
 out dx,ax
 pop dx
 ret
bltwrite endp
bltread proc near ; AL=index -> AL=value; preserves DX
 push dx
 mov dx,03ceh
 out dx,al
 inc dx
 in al,dx
 pop dx
 ret
bltread endp
bltword proc near ; AL=low register, BX=word
 mov ah,bl
 call bltwrite
 inc al
 mov ah,bh
 call bltwrite
 ret
bltword endp
bltwait proc near
 pushad
 call gettick
 mov blttick,eax
 mov ecx,1000000
bltwaitloop:
 mov al,31h
 call bltread
 IFDEF INJECT_BLT_TIMEOUT
 cmp bltstarted,0
 je bltnoforcedtimeout
 or al,9
bltnoforcedtimeout:
 ENDIF
 test al,9
 jz bltwaitdone
 call gettick
 sub eax,blttick
 jnc bltclockok
 add eax,1800b0h
bltclockok:
 cmp eax,36
 jae blttimeout
 dec ecx
 jnz bltwaitloop
blttimeout:
 mov fatal,1
 mov ax,0431h
 call bltwrite
 mov ax,0031h
 call bltwrite
bltwaitdone:
 popad
 ret
bltwait endp
bltseed proc near
 mov ax,0a000h
 mov es,ax
 xor di,di
bltseedloop:
 mov ax,di
 xor al,ah
 xor al,0a5h
 mov bltref[di],al
 mov es:[di],al
 inc di
 cmp di,8192
 jb bltseedloop
 ; An aligned constant 8x8 pattern for the pattern-fill case.
 mov di,80h
 mov cx,64
bltpatternseed:
 mov byte ptr bltref[di],05ah
 mov byte ptr es:[di],05ah
 inc di
 loop bltpatternseed
 ; A read drains posted writes before programming the BLT registers.
 mov al,es:[0]
 ret
bltseed endp
bltreference proc near
 mov bp,bltdesc
 mov si,[bp]
 mov di,[bp+2]
 mov bltstep,1
 test byte ptr [bp+10],1
 jz bltrefstart
 mov bltstep,-1
bltrefstart:
 mov ax,[bp+6]
 mov bltrow,ax
bltrefrow:
 mov cx,[bp+4]
bltrefpixel:
 mov al,bltref[si]
 test byte ptr [bp+10],40h
 jz bltrefrop
 mov al,05ah
bltrefrop:
 mov ah,bltref[di]
 mov dl,[bp+11]
 cmp dl,0dh
 je bltrefstore
 cmp dl,59h
 jne bltrefand
 xor al,ah
 jmp bltrefstore
bltrefand:
 cmp dl,05h
 jne bltrefor
 and al,ah
 jmp bltrefstore
bltrefor:
 cmp dl,6dh
 jne bltrefnot
 or al,ah
 jmp bltrefstore
bltrefnot:
 cmp dl,0d0h
 jne bltrefblack
 not al
 jmp bltrefstore
bltrefblack:
 xor al,al
 cmp dl,00h
 je bltrefstore
 mov al,0ffh
bltrefstore:
 mov bltref[di],al
 add si,bltstep
 add di,bltstep
 loop bltrefpixel
 mov ax,[bp+8]
 sub ax,[bp+4]
 cmp bltstep,1
 je bltrefnext
 neg ax
bltrefnext:
 add si,ax
 add di,ax
 dec bltrow
 jnz bltrefrow
 ret
bltreference endp
bltlaunch proc near
 mov bp,bltdesc
 mov bx,[bp+4]
 dec bx
 mov al,20h
 call bltword
 mov bx,[bp+6]
 dec bx
 mov al,22h
 call bltword
 mov bx,[bp+8]
 mov al,24h
 call bltword
 mov al,26h
 call bltword
 mov bx,[bp+2]
 mov al,28h
 call bltword
 mov ax,002ah
 call bltwrite
 mov bx,[bp]
 mov al,2ch
 call bltword
 mov ax,002eh
 call bltwrite
 mov al,30h
 mov ah,[bp+10]
 call bltwrite
 mov al,32h
 mov ah,[bp+11]
 call bltwrite
 mov ax,0231h
 call bltwrite
 mov bltstarted,1
 call bltwait
 ret
bltlaunch endp
bltcompare proc near
 mov ax,0a000h
 mov es,ax
 IFDEF INJECT_BLT_ERROR
 xor word ptr es:[1000h],1
 ENDIF
 xor di,di
bltcompareloop:
 mov ax,word ptr bltref[di]
 mov bx,es:[di]
 cmp ax,bx
 je bltcompnext
 inc errors
 cmp firstvalid,0
 jne bltcompnext
 mov firstvalid,1
 mov firstoffset,di
 mov firstexpected,ax
 mov firstactual,bx
bltcompnext:
 add di,2
 cmp di,8192
 jb bltcompareloop
 ret
bltcompare endp
bltsave proc near
 mov dx,03c4h
 in al,dx
 mov bltseqidx,al
 mov al,6
 out dx,al
 inc dx
 in al,dx
 mov bltseq6,al
 mov al,12h
 out dx,al
 mov dx,03ceh
 in al,dx
 mov bltidx,al
 xor si,si
bltsaveloop:
 mov al,bltregs[si]
 call bltread
 mov bltsaved[si],al
 inc si
 cmp si,16
 jb bltsaveloop
 mov al,chip
 and al,0fch
 cmp al,0a0h
 jne bltsavedone
 mov al,2fh
 call bltread
 mov bltmask,al
 mov ax,002fh
 call bltwrite
bltsavedone:
 ret
bltsave endp
bltunsave proc near
 mov ax,0031h
 call bltwrite
 xor si,si
bltunsaveloop:
 mov al,bltregs[si]
 mov ah,bltsaved[si]
 call bltwrite
 inc si
 cmp si,16
 jb bltunsaveloop
 mov al,chip
 and al,0fch
 cmp al,0a0h
 jne bltrestoreidx
 mov al,2fh
 mov ah,bltmask
 call bltwrite
bltrestoreidx:
 mov dx,03ceh
 mov al,bltidx
 out dx,al
 mov dx,03c4h
 mov al,6
 mov ah,bltseq6
 out dx,ax
 mov al,bltseqidx
 out dx,al
 ret
bltunsave endp
testblt proc near
 mov testname,offset kindblt
 cmp bltext,0
 je bltnameok
 mov testname,offset kindbltext
bltnameok:
 mov reportedmode,101h
 call info
 cmp resultcode,0
 jne bltskip
 cmp cirrus,1
 jne bltskip
 mov al,chip
 and al,0fch
 cmp al,0a0h
 je bltguardmode
 cmp al,0a8h
 jne bltskip
bltguardmode:
 cmp vbeok,1
 jne bltskip
 push ds
 pop es
 mov di,offset modeinfo
 mov ax,4f01h
 mov cx,101h
 int 10h
 cmp ax,004fh
 jne bltskip
 test word ptr modeinfo,1
 jz bltskip
 mov al,modeinfo+2
 and al,7
 cmp al,7
 jne bltskip
 cmp word ptr modeinfo+6,64
 jne bltskip
 cmp word ptr modeinfo+8,0a000h
 jne bltskip
 cmp byte ptr modeinfo+24,1
 jne bltskip
 cmp byte ptr modeinfo+25,8
 jne bltskip
 cmp byte ptr modeinfo+27,4
 jne bltskip
 cmp bltext,0
 je bltallocationok
 mov bx,word ptr modeinfo+4
 test bx,bx
 jz bltskip
 cmp bx,64
 ja bltskip
 mov ax,64
 xor dx,dx
 div bx
 test dx,dx
 jnz bltskip
 mov xtstride,ax
 call xtalloc
 jnc bltallocationok
 mov resultcode,3
 mov dx,offset xtmemfail
 call puts
 ret
bltallocationok:
 call savemode
 mov ax,4f02h
 mov bx,101h
 int 10h
 cmp ax,004fh
 jne bltmodeerror
 xor bx,bx
 xor dx,dx
 mov ax,4f05h
 int 10h
 cmp ax,004fh
 jne bltmodeerror
 mov bx,0100h
 mov ax,4f05h
 int 10h
 cmp ax,004fh
 jne bltmodeerror
 test dx,dx
 jnz bltmodeerror
 mov dx,offset bltmsg
 cmp bltext,0
 je bltshowmsg
 mov dx,offset xtmsg
bltshowmsg:
 call puts
 call bltsave
 call bltwait
 cmp fatal,0
 jne bltcleanup
 cmp bltext,0
 je bltbasecases
 call xtcasesrun
 jmp bltcleanup
bltbasecases:
 mov bltdesc,offset bltcases
 mov cycle,1
bltcaseloop:
 call pollabort
 cmp aborted,0
 jne bltcleanup
 mov errors,0
 mov firstvalid,0
 mov firstbank,0
 mov firstoffset,0
 mov firstexpected,0
 mov firstactual,0
 mov dx,offset bltcaseprefix
 call puts
 movzx eax,cycle
 call decimal
 call newline
 call bltseed
 call bltreference
 call bltlaunch
 cmp fatal,0
 jne bltcleanup
 call bltcompare
 call reporttest
 cmp resultcode,0
 jne bltcleanup
 inc completed
 add bltdesc,12
 inc cycle
 cmp cycle,11
 jb bltcaseloop
bltcleanup:
 cmp fatal,0
 je bltcleanupabort
 mov dx,bltfailmsg
 call puts
 call reporttest
bltcleanupabort:
 cmp aborted,0
 je bltcleanuprestore
 call reporttest
bltcleanuprestore:
 call bltunsave
 call restoremode
 mov ax,4f03h
 int 10h
 cmp ax,004fh
 jne bltchecklegacy
 cmp oldvbevalid,0
 je bltchecklegacy
 and bx,3fffh
 cmp bx,oldvbemode
 jne bltwrongmode
 jmp bltgoodmode
bltchecklegacy:
 mov ah,0fh
 int 10h
 and al,7fh
 cmp al,oldmode
 jne bltwrongmode
bltgoodmode:
 call xtfree
 mov dx,offset bltrestoreok
 call puts
 ret
bltwrongmode:
 call xtfree
 mov resultcode,3
 mov dx,offset bltrestorebad
 call puts
 ret
bltmodeerror:
 call xtfree
 mov fatal,1
 call restoremode
 call reporttest
 ret
bltskip:
 cmp resultcode,0
 jne bltskipretain
 mov resultcode,2
bltskipretain:
 mov dx,offset bltskipmsg
 call puts
 mov csvstatus,offset statusskip
 call csvresult
 ret
testblt endp

include BLTEXT.ASM
include BIOSCHK.ASM

main:
 cld
 push cs
 pop ds
 push cs
 pop es
 call gettick
 mov startticks,eax
 mov dx,offset banner
 call puts
 mov si,81h
 xor cx,cx
 mov cl,ds:[80h]
 mov di,offset command
 xor bx,bx
leading:
 test cx,cx
 jz doinfo
 cmp byte ptr [si],' '
 jne token
 inc si
 dec cx
 jmp leading
token:
 test cx,cx
 jz parsed
 lodsb
 dec cx
 cmp al,' '
 je parsed
 cmp bx,11
 jae badcommand
 cmp al,'a'
 jb storechar
 cmp al,'z'
 ja storechar
 sub al,20h
storechar:
 stosb
 inc bx
 jmp token
parsed:
 mov byte ptr [di],0
argspace:
 test cx,cx
 jz argsdone
 cmp byte ptr [si],' '
 jne argsdone
 inc si
 dec cx
 jmp argspace
argsdone:
 mov argsleft,cx
 mov argsptr,si
 mov dx,offset cmdburn
 call iscommand
 je doburn
 cmp argsleft,0
 jne badcommand
 mov dx,offset cmdwalk
 call iscommand
 je dowalk
 mov dx,offset cmdrandom
 call iscommand
 je dorandom
 mov dx,offset cmdmarch
 call iscommand
 je domarch
 mov dx,offset cmddeep
 call iscommand
 je dodeep
 mov dx,offset cmdinfo
 call iscommand
 je doinfo
 mov dx,offset cmdregs
 call iscommand
 je doregs
 mov dx,offset cmdblt
 call iscommand
 je doblt
 mov dx,offset cmdbltext
 call iscommand
 je dobltext
 mov dx,offset cmdbios
 call iscommand
 je dobios
 mov dx,offset cmdtest
 call iscommand
 je dotest
 mov dx,offset cmdvbe
 call iscommand
 je dovbe
 mov dx,offset cmdpattern
 call iscommand
 je dopattern
 mov dx,offset cmdauto
 call iscommand
 je doauto
 mov dx,offset cmdmodes
 call iscommand
 je domodes
 mov dx,offset cmdmodetest
 call iscommand
 je domodetest
badcommand:
 mov resultcode,4
 mov dx,offset helpmsg
 call puts
 jmp quit
dowalk:
 mov algorithm,1
 call testvbe
 jmp quit
dorandom:
 mov algorithm,2
 call testvbe
 jmp quit
domarch:
 mov algorithm,3
 call testvbe
 jmp quit
dodeep:
 mov algorithm,1
deepnext:
 call testvbe
 cmp resultcode,0
 jne quit
 inc algorithm
 cmp algorithm,4
 jb deepnext
 jmp quit
doinfo: call info
 jmp quit
doregs: call registers
 jmp quit
dobios: call testbios
 jmp quit
dobltext:
 mov bltext,1
doblt: call testblt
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
 call info
 call testvga
 cmp aborted,0
 jne quit
 call testvbe
 jmp quit
domodes:
 call modes
 jmp quit
domodetest:
 mov modetestflag,1
 call modes
 jmp quit
doburn:
 mov cx,argsleft
 test cx,cx
 jz burnstart
 mov si,argsptr
 xor ebx,ebx
parsenumber:
 lodsb
 dec cx
 cmp al,' '
 je trailingnumber
 cmp al,'0'
 jb badcommand
 cmp al,'9'
 ja badcommand
 sub al,'0'
 movzx eax,al
 imul ebx,10
 add ebx,eax
 cmp ebx,9999
 ja badcommand
 test cx,cx
 jz numberready
 jmp parsenumber
trailingnumber:
 test cx,cx
 jz numberready
 lodsb
 dec cx
 cmp al,' '
 jne badcommand
 jmp trailingnumber
numberready:
 test bx,bx
 jz badcommand
 mov requested,bx
burnstart:
 call info
 cmp resultcode,0
 jne quit
 mov dx,offset cyclesmsg
 call puts
 movzx eax,requested
 call decimal
 call newline
burncycle:
 call testvga
 cmp resultcode,0
 jne quit
 call testvbe
 cmp resultcode,0
 jne quit
 inc completed
 inc cycle
 mov ax,completed
 cmp ax,requested
 jb burncycle
quit:
 call summary
 mov ah,4ch
 mov al,resultcode
 int 21h
end start
