# EdgeLoom: contract-guarded programmable protocol processing

**Jane Street Protocol Emulator ASIC Competition | IHP 130 nm CMOS5L | 8 × 4 tiles**

## Contribution
A reprogrammable 64-word timed I/O processor and a host toolchain that derives a conservative execution envelope before programming. The hardware guard enforces a host-owned output permission mask, an open-drain restriction and a finite execution deadline independently of loaded instructions. These are logical, synchronous guarantees; they do not prevent external contention or certify a protocol.

## Architecture and programming
The instruction engine has 64 writable 32-bit words (256 bytes of instruction storage), 16-bit TX/RX and loop registers, a 24-bit independent deadline, a 24-bit delay and a bounded event-wait mechanism. Eight bidirectional GPIO pins implement arbitrary digital waveforms. Dedicated host pins provide a bundled-data nibble/toggle handshake. Programs are volatile and must be reloaded after deselection. The [ISA](isa.md) defines the word encodings and exact cycle semantics.

A new program changes no silicon. Eleven examples span UART TX/RX, SPI, I2C, Manchester, WS2812-style signalling, 1-Wire and project-defined PulseTag. Scope varies: UART is single-frame, SPI is 8/16-bit mode 0, I2C is addressed one-byte read/write, 1-Wire transmits a command after reset/presence but does not read the ROM. WS2812 is a timing waveform, not a verified LED electrical interface.

## Contract inference
The host analyser explores a graph at instruction boundaries with concrete TX, loop count, pin value and direction and a bitwise abstraction of RX. Each transition has a positive upper-bound cycle weight. Acyclic graphs admit a conservative longest-path bound. The union of driven pins provides a sufficient output mask, while pins never driven high are compatible with open-drain enforcement. The analysis refuses cyclic abstract graphs, exhausted state limits and budgets exceeding hardware capacity. WAIT timeout and explicit fault can be reachable, so a successful analysis is not a functional correctness proof. Non-HALT terminal paths receive one additional deadline cycle to preserve fault semantics.

The workbench generates a hashed instruction image plus contract. A separate bundle validator recomputes the analysis and rejects altered bytes or an inadequate contract before issuing host commands. SHA-256 identifies the program, not its author; the validator is not a cryptographic trust boundary.

## Verification
Three layers complement each other:
1. Python architectural and host tests, random programs and exhaustive short input sequences.
2. Cocotb chip-pin differential tests plus independent bus decoders and timing checks. The latter use observed GPIO, not program-counter-derived expectations.
3. Yosys SAT temporal induction of the real RTL with a formal-only harness. [Phase 5 proof](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47413128300) establishes the specified synchronous invariants, including allowed/Open-drain masks, deadline progress, memory stability, abort and reset. Initial sampled reset is assumed; arbitrary subsequent digital inputs are allowed. This is not a CDC or analogue proof.

The [Phase 5 regression](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47413128223) passed 25 Python and 10 RTL test groups, including 400 random acyclic analyser programs with 1,600 sampled executions and six successful PulseTag exchanges plus three fault controls. Failed earlier verification attempts remain in the history. Reproduce the test suite from the README.

## Comparison and tradeoffs
Raspberry Pi PIO already provides software-defined pin I/O, shifts, side-set, waits and deterministic timing. TI PRU provides low-latency programmable I/O. Public competition entries include multi-engine cores, line coding, CRC/ALU peripherals and signed-off physical layouts. EdgeLoom's distinguishing design choice is the combination of host-side conservative contract inference, explicit abstention, and independently enforced hardware constraints supported by formal RTL properties. We do not claim first invention or superior PPA. The single-engine design and flip-flop instruction store trade concurrency and capacity for simplicity. Comparative silicon efficiency cannot be assessed without actual synthesis and physical reports.

References: https://www.raspberrypi.com/documentation/pico-sdk/hardware.html ; https://software-dl.ti.com/mcu-plus-sdk/esd/AM263PX/09_02_00_56/exports/docs/api_guide_am263px/COMPONENT_PRU_GUIDE_INTRO.html ; https://github.com/Rishadd/protocol_emulator ; https://github.com/devanandanj/protocol-emulator-asic (competitor capabilities are self-reported).

## Physical implementation and reproduction
The official Tiny Tapeout CMOS5L flow is unchanged. The target is 8x4 tiles with a 20 ns physical constraint (50 MHz target); example timing uses nominal 20 MHz. **Physical signoff is outstanding.** No mapped area, timing slack, GDS precheck, LVS or gate-level pass is claimed without reports. A passing final GDS and precheck are mandatory before competition submission. See [signoff checklist](SIGNOFF.md). No fabricated silicon exists for this project.

## AI disclosure
OpenAI ChatGPT assisted architectural design, RTL, assembler, analysis tools, formal properties, regression tests and documentation. The GitHub runs provide inspectable execution evidence, not a claim of independent human peer review. The author reviews engineering decisions and is responsible for the competition entry.

## Next steps
Complete physical signoff and functional gate-level testing, review the measured area and timing, validate on the manufactured board if selected, and then extend protocol libraries. No hardware purchase is needed for the current simulation/implementation phase.
