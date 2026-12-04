# Phase 3 test evidence

Commit f8e8671b88d6613ef88cd5f6f2e02b5fa0487d44.
[Remote RTL workflow](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47408330577), Icarus Verilog / Cocotb.
Python: 7 architecture, 4 host, 5 contract test groups passed.
RTL: TESTS=7 PASS=7 FAIL=0 SKIP=0, 6506800.01 ns total simulation.
The new tests independently decode chip-pin activity without using the CPU's reference machine to decide expected wire-level transactions. 24 valid UART RX frames plus 3 error scenarios; 4 SPI16 full-duplex transfers; 12 successful I2C transactions (3 writes, 9 reads) plus 4 error scenarios. Original differential regression retained.
Formal run 47408330579 stopped during Yosys lowering: Cannot lower edge triggered $check cell; run async2sync or clk2fflogic first. No proof result. Subsequent revision adds async2sync without removing assertions.
