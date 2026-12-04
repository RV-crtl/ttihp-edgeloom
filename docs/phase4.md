# Phase 4: program density and independent pulse protocols

No changes to the silicon source, clock constraint, or tile allocation. Phase 3 RTL passed 7/7 groups. The preceding formal run established bounded base cases through length six but induction did not converge. It is not an unbounded proof. This revision uses explicit previous-state registers and a combinational assertion harness to avoid edge-triggered assertion lowering ambiguity, with a symbolic arbitrary-address memory-content check and additional state invariants. SAT uses two-state values; arbitrary initial RAM contents are not constrained to zero. A failed induction step is not a reachable counterexample. Proof status must be read from the actual workflow.

I2C write/read now share a single STOP cleanup block. The completed bit-loop count is zero on NACK; success sets count=2, and the final LOOP selects HALT instead of FAIL. This consumes no new silicon. Existing independent I2C bus tests must pass unchanged.

Additional examples, all on the unchanged instruction set:
- WS2812B-V5-style 24-bit GRB waveform (0x96a53c). Nominal 20 MHz: 350/700 ns high, 950/600 ns low, 1.3 us per symbol, >300 us initial/final low. Actual external LED behaviour and level conversion are not established. Timing reference: https://www.world-semi.com/web/userfiles/productfile/WS2812B_V5WDatasheet_V6.1_EN.pdf
- Standard-speed 1-Wire reset/presence and one transmitted byte 0x33. 500 us reset, 6/60 us low pulses, 70 us slots, bounded absence/stuck presence handling. This is not a complete Read ROM implementation: response bytes are not read. External pull-up required. Reference: https://www.analog.com/en/resources/technical-articles/1wire-communication-through-software.html
- Independent chip-pin tests measure pulse widths, symbol periods, order, reset duration and fault status. No fabricated silicon claim.

The first GDS workflow remains the physical decision gate. Do not add execution engines or storage until measured physical metrics are available.
