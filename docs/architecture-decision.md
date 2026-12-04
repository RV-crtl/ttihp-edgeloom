# Architecture decision — H22 / EdgeLoom v0.2

## Competitive thesis
A program-independent execution envelope is the first differentiated capability. The host supplies a permitted output mask, open-drain-only mask and finite deadline. The hardware prechecks candidate pin updates before registration and stops on contract failure. The program cannot relax the envelope. This is an original implementation direction for this project, not a claim of first invention or physical safety certification.

## Prior art / publicly reported competition landscape
- Raspberry Pi PIO: https://www.raspberrypi.com/documentation/pico-sdk/hardware.html — programmable I/O, side-set, shifts, waits, multiple engines. Do not claim novelty for these.
- TI PRU: https://software-dl.ti.com/mcu-plus-sdk/esd/AM263PX/09_02_00_56/exports/docs/api_guide_am263px/COMPONENT_PRU_GUIDE_INTRO.html — deterministic programmable processing and direct I/O.
- https://github.com/Sameerakhatoon/Jane-Street-Protocol-Emulator-ASIC-Competition — reports two engines and per-program formal proofs. Claims not independently reproduced.
- https://github.com/devanandanj/protocol-emulator-asic — reports sign-off at 50 MHz and 8x4 tiles. Claims not independently reproduced.
- https://github.com/Abagel-coder/protocol-emulator — time-triggered processor and line coding.
- Official rules: https://www.tinytapeout.com/competitions/jane-street-tt-protocol-emulator/ and https://blog.janestreet.com/protocol-emulator-asic-competition/.

## Objective internal gates (not judge scores)
1. Runnable RTL / independent reference model / pin-level comparison.
2. First CMOS5L GDS and precheck before expanding memory or adding engines.
3. Verify contract immutability, invalid fetch, deadline exactness, output permission and reset/abort behaviour; formal assertions in future revision. Functional gate simulation must also pass.
4. Genuine UART TX/RX, SPI bidirectional, I2C read/write with clock stretch/NACK; custom waveform and a previously unseen example. Keep one processor for all programs.
5. Quantify area/timing and instruction density; compare against the v0.1 baseline under the same constraints. Avoid benchmark claims until simulated and synthesized.
6. Final documentation, toolchain, reproducibility, AI disclosure, official submission. No spend required for initial verification, subject to GitHub Actions availability.

## v0.2 implementation
One engine, same 64-word memory, same external pin assignment and opcode encodings. New contract registers and candidate checks add area, not yet measured. Reuse COUNT/LOOP to shrink SPI from 45 to 12 words and I2C from 64 to 31. SPI loop overhead is compensated within its high interval; the I2C loop introduces one extra low-phase cycle per bit and a setup count instruction. Current I2C is still an address-only example. A simpler single engine reduces area/schedule risk relative to two engines; concurrency, FIFO and SRAM decisions are deferred until actual synthesis.
