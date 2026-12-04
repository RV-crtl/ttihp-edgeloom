# UART 8N1 RX on GPIO0, 20 cycles/bit. RX[15:8] holds byte.
# Require idle first, bounded start, reject false start and bad stop.
wait 1 1 128
wait 1 0 512
delay 9
ifpin 1 0 start_ok
fail
start_ok: count 8
delay 18
bit: in 0 lsb
delay 18
loop bit
ifpin 1 1 stop_ok
fail
stop_ok: halt
