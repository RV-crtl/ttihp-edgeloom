## How it works

EdgeLoom is a reprogrammable timed I/O processor. Its 64 32-bit instruction words are loaded through a handshaked nibble interface. The execution engine controls eight bidirectional pins using generic instructions for masked value/direction updates, timed shifts, sampled inputs, bounded waits, loops and conditional jumps. A host-configured independent contract bounds transaction cycles and restricts permitted output pins and open-drain pins. There is no dedicated UART, SPI or I2C engine.

## How to test

See the README and docs/isa.md for the host command encoding and example programs. Reset with host input zero, then load a program and start it. Status bits indicate running, done and fault; a command selects the RX/TX/PC or fault-reason readback nibble. The Python assembler emits hexadecimal words. Example programs use a nominal 20 MHz clock.

## External hardware

The demo board host loads the program. I2C examples need external pull-ups and a compatible slave; push-pull outputs must not be connected against other drivers. GPIO is digital only. All pins are released on HALT, fault, abort, reset or deselection. A released UART TX requires an external idle-high bias if its idle state must be maintained after HALT.

## Validation status

This is an initial RTL candidate. The Python architectural model has been executed locally. See the commit-specific Actions results for RTL simulation, mapped area, physical timing, gate simulation, GDS and precheck.
