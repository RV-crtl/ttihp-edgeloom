# SDA=GPIO0 SCL=GPIO1, open drain, external pull-ups.
drive 3 0 0
wait 3 3 128
drive 1 0 1
delay 50
drive 2 0 2
ldi tx 0xa000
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
ldi tx 0x5a00
count 8
payload_bit: odout 0 msb 0 0 50
drive 2 0 0
wait 2 2 128
delay 50
drive 2 0 2
loop payload_bit
drive 1 0 0
delay 50
drive 2 0 0
wait 2 2 128
delay 20
in 0 msb
delay 30
drive 2 0 2
ifrx 1 0 payload_ok
jmp nack
payload_ok:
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
