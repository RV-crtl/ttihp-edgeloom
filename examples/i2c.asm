# I2C address-only transaction. SDA0/SCL1 external pull-ups mandatory.
drive 3 0 0
wait 3 3 128
drive 1 0 1
delay 50
drive 2 0 2
ldi tx 0xa000
count 8
bit: odout 0 msb 0 0 50
drive 2 0 0
wait 2 2 128
delay 50
drive 2 0 2
loop bit
drive 1 0 0
delay 50
drive 2 0 0
wait 2 2 128
delay 20
in 0 msb
delay 30
drive 2 0 2
drive 1 0 1
delay 50
drive 2 0 0
wait 2 2 128
delay 50
drive 1 0 0
delay 50
ifrx 1 0 ack
fail
ack: halt
