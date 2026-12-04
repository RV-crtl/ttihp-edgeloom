# Gate-level diagnosis (not signoff)

Original physical netlist: run 47402864177, artifact 15882559024. The initial GL run failed 0/4. The dedicated diagnostic run 47415059423 reproduced the UART unknowns both at cold boot and after normal host writes to all 64 words followed by validity clear. In both cases, status=00000010, data=0000000X, oe=0000000X. Therefore prefill alone is not a demonstrated remedy.

The follow-up diagnostic tests the exact PDK MUX4 and DFF functional models, instruments the archived netlist's read-only internal signals, and compares the unchanged routed clock tree against a temporary ideal-clock diagnostic copy. The ideal-clock copy is never used for official GDS or official gate-level signoff. Do not force X to zero or alter assertions. Only an actual full official gate-level pass closes the signoff gate.

The physical report also records worst-corner max slew 9, max fanout 10, max capacitance 16; these electrical constraint findings require review in addition to the positive setup/hold slack. The first browser test passed desktop functionality but failed the narrow viewport check; the second responsive patch retains the same width requirement and adds explicit containment.
