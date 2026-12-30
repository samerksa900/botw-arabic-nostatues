[BotW_ArabicNumbers_V208]
moduleMatches = 0x6267BFD0

; Dialogue boxes are mirrored so Arabic reads right to left, which also turned numbers around (500 -> 005).
; The message tag expander leaves every inserted value as UTF-16 text in the buffer at 0x148(r1), length in r21.
; When the value is made only of digits and + , - . / : % it is reversed here, so the mirrored box shows it correctly.

.origin = codecave

_ArabicNumberFlip:
lwz r4, 0x148(r1)
mr r6, r4
mr r5, r21
_ArabicNumberCheck:
lhz r0, 0(r6)
cmpwi r0, 0x25
beq _ArabicNumberNext
cmpwi r0, 0x2B
blt _ArabicNumberExit
cmpwi r0, 0x3A
bgt _ArabicNumberExit
_ArabicNumberNext:
addi r6, r6, 2
addi r5, r5, -1
cmpwi r5, 0
bgt _ArabicNumberCheck
addi r6, r6, -2
_ArabicNumberSwap:
cmplw r4, r6
bge _ArabicNumberExit
lhz r0, 0(r4)
lhz r5, 0(r6)
sth r5, 0(r4)
sth r0, 0(r6)
addi r4, r4, 2
addi r6, r6, -2
b _ArabicNumberSwap
_ArabicNumberExit:
lwz r11, 0(r27)
blr

0x0360F638 = bla _ArabicNumberFlip ; replaced instruction: lwz r11,0(r27)
