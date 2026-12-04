# WS2812B-V5-style single GRB pixel: 0x96a53c, nominal 20MHz.
# 7 or 14 high cycles; 26 cycles/symbol, >300us initial/final low.
drive 1 0 1
delay 6000
ldi tx 0x96a5
count 15
first: drive 1 1 1
delay 6
out 0 msb 0 0 7
drive 1 0 1
delay 10
loop first
# Unroll bit 16 to absorb two setup instructions in its low interval.
drive 1 1 1
delay 6
out 0 msb 0 0 7
drive 1 0 1
delay 9
ldi tx 0x3c00
count 8
last: drive 1 1 1
delay 6
out 0 msb 0 0 7
drive 1 0 1
delay 10
loop last
delay 6000
halt
