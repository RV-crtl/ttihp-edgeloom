# PulseTag: custom request/response protocol, no dedicated RTL.
# GPIO0=request, GPIO1=selector, GPIO2=response. 8 clocks per tag bit.
# Request low then high; selector must be stable through sampling.
wait 1 0 64
wait 1 1 128
delay 4
ifpin 2 2 high
ldi tx 0x5
jmp send
high: ldi tx 0xa
send: drive 4 0 4
out 2 lsb 0 0 8
out 2 lsb 0 0 8
out 2 lsb 0 0 8
out 2 lsb 0 0 8
halt
