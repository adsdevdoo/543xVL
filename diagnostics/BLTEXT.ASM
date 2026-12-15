; Included in DIAG543X.COM. CPU reference in a separately allocated 128 KiB block.
; BLTEXT.INC supplies reproducible descriptors; every word including guards is checked.
xtalloc proc near
 push es
 push cs
 pop es
 mov bx,1000h
 mov ah,4ah
 int 21h
 jc xtallocbad
 mov bx,2000h
 mov ah,48h
 int 21h
 jc xtallocbad
 mov xtrefseg,ax
 pop es
 clc
 ret
xtallocbad:
 pop es
 stc
 ret
xtalloc endp
xtfree proc near
 cmp xtrefseg,0
 je xtfreedone
 push es
 mov es,xtrefseg
 mov ah,49h
 int 21h
 pop es
 mov xtrefseg,0
xtfreedone: ret
xtfree endp
xtsetbank proc near
 pushad
 mov ax,xtbank
 mul xtstride
 mov xtwanted,ax
 mov dx,ax
 xor bx,bx
 mov ax,4f05h
 int 10h
 cmp ax,004fh
 jne xtbankbad
 mov bx,0100h
 mov ax,4f05h
 int 10h
 cmp ax,004fh
 jne xtbankbad
 cmp dx,xtwanted
 je xtbankdone
xtbankbad:
 mov fatal,1
 mov bltfailmsg,offset xtbankfail
xtbankdone:
 popad
 mov ax,0a000h
 mov es,ax
 ret
xtsetbank endp
xtseed proc near
 mov xtbank,0
xtseedbank:
 call xtsetbank
 cmp fatal,0
 jne xtseedend
 mov ax,xtbank
 shl ax,12
 add ax,xtrefseg
 mov fs,ax
 mov bx,0a55ah
 cmp xtbank,0
 je xtseedstart
 xor bx,03c3ch
xtseedstart:
 xor di,di
xtseedword:
 mov ax,di
 xor ax,bx
 mov fs:[di],ax
 mov es:[di],ax
 add di,2
 jnz xtseedword
 mov ax,es:[0]
 inc xtbank
 cmp xtbank,2
 jb xtseedbank
xtseedend: ret
xtseed endp
xtreference proc near
 mov bp,xtdesc
 mov eax,[bp]
 mov xtsrc,eax
 mov eax,[bp+4]
 mov xtdst,eax
 mov xtstep,1
 test byte ptr [bp+14],1
 jz xtrefstart
 mov xtstep,-1
xtrefstart:
 mov ax,[bp+10]
 mov xtrow,ax
xtrefrow:
 mov cx,[bp+8]
xtrefbyte:
 mov eax,xtsrc
 mov ebx,eax
 shr ebx,4
 add bx,xtrefseg
 mov fs,bx
 and ax,15
 mov si,ax
 mov eax,xtdst
 mov ebx,eax
 shr ebx,4
 add bx,xtrefseg
 mov gs,bx
 and ax,15
 mov di,ax
 mov al,fs:[si]
 mov ah,gs:[di]
 mov dl,[bp+15]
 cmp dl,0dh
 je xtstore
 cmp dl,59h
 jne xtand
 xor al,ah
 jmp xtstore
xtand:
 cmp dl,05h
 jne xtor
 and al,ah
 jmp xtstore
xtor:
 cmp dl,6dh
 jne xtnot
 or al,ah
 jmp xtstore
xtnot:
 cmp dl,0d0h
 jne xtblack
 not al
 jmp xtstore
xtblack:
 xor al,al
 cmp dl,0
 je xtstore
 mov al,0ffh
xtstore:
 mov gs:[di],al
 mov eax,xtstep
 add xtsrc,eax
 add xtdst,eax
 loop xtrefbyte
 movzx eax,word ptr [bp+12]
 movzx ebx,word ptr [bp+8]
 sub eax,ebx
 cmp xtstep,1
 je xtnextrow
 neg eax
xtnextrow:
 add xtsrc,eax
 add xtdst,eax
 dec xtrow
 jnz xtrefrow
 ret
xtreference endp
xtlaunch proc near
 mov bp,xtdesc
 mov bx,[bp+8]
 dec bx
 mov al,20h
 call bltword
 mov bx,[bp+10]
 dec bx
 mov al,22h
 call bltword
 mov bx,[bp+12]
 mov al,24h
 call bltword
 mov al,26h
 call bltword
 mov bx,[bp+4]
 mov al,28h
 call bltword
 mov al,2ah
 mov ah,[bp+6]
 call bltwrite
 mov bx,[bp]
 mov al,2ch
 call bltword
 mov al,2eh
 mov ah,[bp+2]
 call bltwrite
 mov al,30h
 mov ah,[bp+14]
 call bltwrite
 mov al,32h
 mov ah,[bp+15]
 call bltwrite
 mov ax,0231h
 call bltwrite
 mov bltstarted,1
 call bltwait
 ret
xtlaunch endp
xtcompare proc near
 mov xtbank,0
xtcomparebank:
 call xtsetbank
 cmp fatal,0
 jne xtcompareend
 mov ax,xtbank
 shl ax,12
 add ax,xtrefseg
 mov fs,ax
 IFDEF INJECT_BLT_ERROR
 xor word ptr es:[0],1
 ENDIF
 xor di,di
xtcompareword:
 mov ax,fs:[di]
 mov bx,es:[di]
 cmp ax,bx
 je xtcompareok
 inc errors
 cmp firstvalid,0
 jne xtcompareok
 mov firstvalid,1
 mov firstexpected,ax
 mov firstactual,bx
 mov firstoffset,di
 mov ax,xtbank
 mov firstbank,ax
xtcompareok:
 add di,2
 jnz xtcompareword
 inc xtbank
 cmp xtbank,2
 jb xtcomparebank
xtcompareend: ret
xtcompare endp
xtcasesrun proc near
 mov dx,offset xtsuite
 call puts
 mov xtdesc,offset xtcases
 mov cycle,1
xtcaseloop:
 call pollabort
 cmp aborted,0
 jne xtcasesdone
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
 call xtseed
 cmp fatal,0
 jne xtcasesdone
 call xtreference
 call xtlaunch
 cmp fatal,0
 jne xtcasesdone
 call xtcompare
 cmp fatal,0
 jne xtcasesdone
 call reporttest
 cmp resultcode,0
 jne xtcasesdone
 inc completed
 add xtdesc,16
 inc cycle
 cmp cycle,XT_COUNT+1
 jb xtcaseloop
xtcasesdone: ret
xtcasesrun endp
