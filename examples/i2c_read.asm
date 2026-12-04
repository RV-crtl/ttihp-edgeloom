# SDA=GPIO0 SCL=GPIO1, open drain, external pull-ups.
drive 3 0 0
wait 3 3 128
drive 1 0 1
delay 50
drive 2 0 2
ldi tx 0xa100
count 8
addr_bit: odout 0 msb 0 0 50
drive 2 0 0
wait 2 2 128
delay 50
drive 2 0 2
loop addr_bit
drive 1 0 0
delay 50
drive 2 0 0
wait 2 2 128
delay 20
in 0 msb
delay 30
drive 2 0 2
ifrx 1 0 addr_ok
jmp nack
addr_ok:
# Read one byte; leave SDA released; terminate with master NACK.
count 8
read_bit: drive 1 0 0
delay 50
drive 2 0 0
wait 2 2 128
delay 20
in 0 msb
delay 30
drive 2 0 2
loop read_bit
drive 1 0 0
delay 50
drive 2 0 0
wait 2 2 128
delay 50
drive 2 0 2
finish: drive 1 0 1
delay 50
drive 2 0 0
wait 2 2 128
delay 50
drive 1 0 0
delay 50
halt
nack: drive 1 0 1
delay 50
drive 2 0 0
wait 2 2 128
delay 50
drive 1 0 0
delay 50
fail
