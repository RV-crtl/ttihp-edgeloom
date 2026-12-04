# Standard-speed 1-Wire reset/presence + Read ROM command byte 0x33.
# No ROM response read implemented. GPIO0 open drain, external pull-up.
drive 1 0 0
wait 1 1 128
drive 1 0 1
delay 9999
drive 1 0 0
wait 1 1 128
wait 1 0 1400
delay 1600
wait 1 1 4095
delay 9600
ldi tx 0x33
count 8
bit: drive 1 0 1
delay 119
odout 0 lsb 0 0 1
delay 1079
drive 1 0 0
delay 198
loop bit
halt
