# Verification gates

| Gate | Required evidence | Current phase |
|---|---|---|
| Assembler and architecture model | Directed cases, seeded wait tests | Passed locally |
| RTL / reference equivalence | Cocotb pin-level cycle comparisons | CI configured |
| Host loader | Reset, partial word, abort, write while running, deselection | CI configured |
| Protocol standards | Independent transaction decoders; additional RX, clock stretching, NACK, multi-byte, boundary cases | Partial model examples only |
| Synthesis | Mapped standard cell area, no latches, warning review | Official flow configured |
| Physical | Official CMOS5L 8x4 GDS, STA, routing, precheck | Official flow configured |
| Functional gate simulation | Run identical pin-level test cases on netlist | Official flow configured |
| Formal | Prove no drive on fault/abort/reset, no execution of unprogrammed words, no program writes during execution, bounded WAIT | Pending |

The executable model uses synchronized input values. The RTL test driver explicitly models the two-cycle input synchronization delay and compares pin values, OE and status on each core cycle. Host loader tests operate only through chip pins, and can be reused for functional gate simulation. Synthesis timing and actual I/O propagation delay are not represented by the Python model or zero-delay gate simulation.

Future competitive work: measure instruction density and mapped area against a clearly defined baseline; extend protocol demos to full UART RX, SPI bidirectional, I2C multibyte transactions with stretch, and at least one user-defined protocol; add randomized pin/host interactions and formal safety properties. Avoid claiming novelty until the architecture is compared with PIO/PRU and other programmable I/O engines.

## Contract tests
Python model: five additional groups, including 128 per-pin truth-table cases, 64 successful exact-deadline HALTs, 64 deadline-faulting loops, and 2,000 seeded random programs. The Cocotb tests exercise contract configuration via pins, rejected DRIVE/OUT/ODOUT and side effects, deadline boundaries, incomplete host configuration, and attempts to overwrite the contract while running. The model truth table and sampled traces are not formal proofs of RTL or physical glitch freedom.
