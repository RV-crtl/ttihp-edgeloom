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
Raspberry Pi PIO already provides software-defined pin I/O, shifts, side-set, waits and deterministic timing. TI PRU provides low-latency programmable I/O. Public competition entries include multi-engine cores, line coding, CRC/ALU peripherals and signed-off physical layouts. EdgeLoom's distinguishing design choice is the combination of host-side conservative contract inference, explicit abstention, and independently enforced hardware constraints supported by formal RTL properties. We do not claim first invention or superior PPA. The single-engine design and flip-flop instruction store trade concurrency and capacity for simplicity. Absolute physical metrics are reported below; comparative efficiency requires like-for-like external synthesis and workload evidence.

References: https://www.raspberrypi.com/documentation/pico-sdk/hardware.html ; https://software-dl.ti.com/mcu-plus-sdk/esd/AM263PX/09_02_00_56/exports/docs/api_guide_am263px/COMPONENT_PRU_GUIDE_INTRO.html ; https://github.com/Rishadd/protocol_emulator ; https://github.com/devanandanj/protocol-emulator-asic (competitor capabilities are self-reported).

## Physical implementation and reproduction
The official Tiny Tapeout CMOS5L flow targets 8x4 tiles with a 20 ns constraint (50 MHz); examples use nominal 20 MHz. The [Phase 10 routed candidate](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47470652770) at c79f1a74af12da8e0b4ddbc0f833aa85c6153309 passed official GDS, precheck and all 12 routed functional test groups, covering 16.628 ms simulated time. The [strict audit](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47481623312) verified artifact provenance and reports: 0.291835 mm2 standard-cell area, 24.1551% utilisation, worst setup +4.058581 ns, hold +0.105805 ns, zero setup/hold TNS, zero routing DRC, LVS, antenna and slew violations. Four fanout and two capacitance violations remain; this candidate does not meet our stricter electrical release criterion. Phase 11 also passed every official job, including the hosted viewer, and retained 12/12 routed tests. Its more restrictive four-sink global fanout target introduced additional clock-tree findings. See [Phase 14 refinement](../evidence/phase14-electrical-refinement.md) for the actual metrics and explicit rollback of that experiment. The [Phase 14 candidate](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47493619157) passed all official jobs and retained zero setup/hold, routing DRC, LVS, antenna, slew and capacitance violations. Standard-cell area 0.292998 mm2, utilisation 24.2514%, worst setup +4.075515 ns and hold +0.093821 ns. Its [strict audit](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47504091344) rejects three fanout violations: each nine loads against a library limit of eight, due to antenna diode insertion. The [Phase 15 physical-only candidate](../evidence/phase15-fanout-closure.md) addresses long wire branches before antenna repair. The strict audit still requires zero reported electrical violations. See [signoff checklist](SIGNOFF.md) and [physical evidence](../evidence/phase11-physical-closure.md). These are tool results, not measured silicon. No fabricated silicon exists for this project.

## AI disclosure
OpenAI ChatGPT assisted architectural design, RTL, assembler, analysis tools, formal properties, regression tests and documentation. The GitHub runs provide inspectable execution evidence, not a claim of independent human peer review. The author reviews engineering decisions and is responsible for the competition entry.

## Next steps
Complete electrical signoff and repeat full routed functional testing on the final physical configuration, validate on the manufactured board if selected, and then extend protocol libraries. No hardware purchase is needed for the current simulation/implementation phase.
