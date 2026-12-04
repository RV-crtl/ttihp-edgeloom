# ISA and host interface (v0.2)

All words are 32 bits. Opcode is bits 31:28. PC is 7 bits with a trap on fallthrough beyond address 63. The program store is volatile, 64 words, with explicit validity bits. Unprogrammed words fault. TX, RX and loop registers are 16 bits. The initial execution state is cleared on START. No instruction memory initialisation is assumed.

| Opcode | Assembly | Operands / semantics |
|---|---|---|
| 0 | halt | Done and release GPIO |
| 1 | drive mask data oe | mask[27:20], data[19:12], oe[11:4]; update selected data and OE together |
| 2 | delay clocks | low 24 bits, 1..16777215; total instruction occupancy including issue cycle |
| 3 | wait mask value timeout | mask[27:20], value[19:12], timeout[11:0]; match synchronized pins or fault after N failed samples |
| 4 | ldi tx/rx value | bit 27 chooses RX; low 16 bits immediate |
| 5 | out pin order side_mask side_value clocks | pin[27:25], MSB-first bit24, mask[23:16], value[15:8], clocks[7:0]; shift TX and update selected data plus side pins atomically; OE unchanged |
| 6 | in pin order | pin and order as OUT; MSB-first appends bit at bit0 after left shift; LSB-first inserts at bit15 after right shift |
| 7 | count n | low 16 bits loop count |
| 8 | loop label | target[5:0]; if count>1 decrement and branch, else clear and advance |
| 9 | jmp label | target[5:0] |
| A | ifpin mask value label | mask[27:20], value[19:12], target[5:0]; branch on synchronized pin match |
| B | odout pin order side_mask side_value clocks | like OUT, but shift pin data is zero and OE drives low for zero, releases for one |
| C | ifrx mask value label | branch on low eight RX bits |
| D-F | fail / reserved | fault and release GPIO |

Reserved bits not involved in instruction decoding are ignored. Zero duration/timeout and an OUT side mask overlapping its shift pin fault. `out` and `odout` durations are 1..255 cycles. The two-flop pin synchronizer means an input sampled on a clock edge becomes usable by the execution engine two clock edges later (external asynchronous phase adds uncertainty). No analogue filtering or glitch capture is promised. The only bounded event primitive is WAIT; arbitrary programs may loop, but the independent transaction deadline limits their execution. The host may abort them. External electrical contention is outside the model.

## Host interface

`ui_in = (toggle << 7) | (command << 4) | nibble`. Start at toggle=0 after reset, establish the command/data at least three core cycles before changing the toggle, then keep the entire byte stable until `uo_out[0]` echoes the new toggle. A two-stage synchronizer is used; hold the byte until ACK. The demo-board controller must respect this bundled-data handshake. No serial clocks outside the core clock are used.

| Command | Action |
|---|---|
| 0 | Address low four bits; discard staged partial word |
| 1 | Address high two bits; nibble must be 0..3; discard partial word |
| 2 | Append nibble MS-first; commit atomically on eighth nibble and increment address modulo 64 |
| 3 | START at address; refuses invalid entry, partial word/contract or zero budget |
| 4 | ABORT, including while running; release GPIO and clear partial staging |
| 5 | Readback selection: 0..3 RX; 4..7 TX; 8..9 PC; 10 fault reason; higher return zero |
| 6 | CLEAR valid map, address, loader and status |
| 7 | Stage a host contract nibble while stopped |

While running, only ABORT and readback select act; other commands are acknowledged but ignored without pausing execution. ACK indicates receipt, not command success. uo[1]=running, [2]=done, [3]=fault, [7:4]=selected nibble. Readback while running is not an atomic multi-nibble snapshot. Use stopped readback for results. Hold ui=0 while resetting, then toggle from zero. After deselection/reselection reload the program.

## v0.2 contract extension (supersedes command 7 and readback 10)

After CLEAR and loading, the host sends **ten command-7 nibbles, most significant first**. They encode `{budget[23:0], allowed[7:0], open_drain[7:0]}`. The complete contract commits on the tenth nibble. A partial contract or zero budget prevents START. ABORT discards partial staging without altering the committed contract; CLEAR/reset restore default budget `0xffffff`, allowed `0xff`, open drain `0x00`. This deliberately preserves the old examples while ensuring every program has a finite budget. Host calls `contract()` only while stopped. The program cannot modify the contract, and command 7 received while running is acknowledged but ignored. Do not stream a configuration across an unknown stop boundary; issue ABORT/CLEAR or a full reload before a new configuration.

At every DRIVE/OUT/ODOUT issue, the hardware validates the candidate complete data and output-enable state before registering it. Reject if `candidate_oe & (~allowed | (candidate_data & open_drain)) != 0`. On rejection, old data/TX are retained, all OE is cleared, running stops, and the fault reason is 3. Side-pin effects are included. A 24-bit independent countdown bounds all engine cycles, including loops, WAIT and delayed cycles. For budget N, on edge N only a valid HALT may execute; otherwise the engine faults and releases pins without issuing an instruction. A HALT earlier than or on edge N completes normally. Abort takes priority over execution. Input synchronization, host handshake and external propagation are excluded from the budget.

Read selector 10 returns the sticky stop reason: 0 normal/abort, 1 invalid instruction or invalid fetch, 2 WAIT expired, 3 output contract violation, 4 deadline, 5 invalid START or host address. A START resets the reason. Physical glitch freedom, external bus contention, analog timing, pad delays, and clock-loss response are not established by this synchronous specification. The guard is not an isolation/security boundary against a malicious external host.
