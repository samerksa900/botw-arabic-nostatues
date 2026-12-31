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

; Hidden statues have no model. When the game swaps the near and far copy of a big statue (PlacementLOD) it reads the
; model at 0x330(actor) without the null check it does everywhere else, and crashes. With no model, skip to 0x037B03E8.
_NoModelCheck:
lwz r6, 0x330(r30)
cmpwi r6, 0
bne _NoModelExit
mflr r6
addi r6, r6, 0x140
mtlr r6
_NoModelExit:
blr

0x037B02A4 = bla _NoModelCheck ; replaced instruction: lwz r6,0x330(r30)
