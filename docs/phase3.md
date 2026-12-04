# Phase 3 — protocol coverage and proof

The Phase 2 baseline (97afe043f406333e25f25123fd9aadc41bafde6e) passed all four RTL differential test groups and sixteen Python groups. Its official GDS run 47402864177 is still in progress at the time of this revision. No area or timing result is asserted. The silicon RTL is unchanged in Phase 3.

## New program and independent verification targets
- UART 8N1 RX at 20 clocks/bit, with idle qualification, bounded start, centre samples, false start and stop-bit checks. The receiver stores its byte in RX[15:8].
- SPI mode 0, 16-bit TX/RX, with independent edge-based decoding, bit order and clock-period checks.
- I2C address plus data-byte write, and separate addressed single-byte read with terminal master NACK. Address NACK and data NACK follow a STOP cleanup path. An independent digital slave uses only the observed GPIO drive and line levels, not a reference machine's PC. Tests include clock stretching and stuck bus.
- Existing UART TX, SPI, I2C and Manchester differential tests remain unchanged.
- The new bus tests deliberately exercise the same ISA and core. They do not establish every protocol variant, arbitrary baud rates, asynchronous phase tolerance, analogue levels, or silicon timing.

## Formal
The formal script inserts assertions into a temporary copy of the actual RTL. The silicon source is unchanged. Assertions cover allowed/open-drain GPIO, reset/deselection gating, mutually exclusive running/terminal status, nonzero active budget, immutable host contract/validity during running, countdown progress, deadline boundary, abort, invalid fetch, and rejected pin-state updates. The proof assumes reset at the initial sampled edge; subsequent inputs and resets are unconstrained. Program RAM is not assumed zero. The validity-map assertion is not a proof of memory contents immutability. SAT temporal induction must pass for a proof claim. The independent CI job publishes the proof log. Synchronous properties are not a proof of physical glitch freedom or clock-loss response.

## Scope
No second engine or RAM increase until baseline mapped area and timing are available. Actual RTL and physical-flow results must be inspected for this revision before updating the README claims.
