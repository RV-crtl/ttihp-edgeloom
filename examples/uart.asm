# 8N1 TX, 0xA5, 20 clocks/bit at an example 20 MHz clock.
# Start + eight data + stop are one 10-symbol shift stream.
drive 0x01 0x01 0x01
ldi tx 0x034a
out 0 lsb 0 0 20
out 0 lsb 0 0 20
out 0 lsb 0 0 20
out 0 lsb 0 0 20
out 0 lsb 0 0 20
out 0 lsb 0 0 20
out 0 lsb 0 0 20
out 0 lsb 0 0 20
out 0 lsb 0 0 20
out 0 lsb 0 0 20
halt
