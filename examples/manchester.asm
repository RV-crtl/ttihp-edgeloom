# Manchester waveform: 0=>high-low, 1=>low-high, 10 clocks/half-symbol.
drive 1 1 1
ldi tx 0x6996
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
out 0 lsb 0 0 10
halt
