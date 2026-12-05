# Phase 7 initial verification

Commit 222113d012e90b17ad2f68e90e2f5d7ec6bbaa34: [RTL](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47457746067) 11/11, 28/28 Python tests. [Browser](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47457746169) passed desktop and mobile 390/320 px, zero page errors. The 390 px scroll width is now 390 (was 634).

The first fast mapped run 47457746306 failed at the first reset check in all 11 groups (400 ns each), earlier than the routed baseline failure. It used distro Icarus 12, which logged that PDK timing-check delayed signals would not be driven. Official gate flow uses Tiny Tapeout Icarus 13. Correct the diagnostic simulator version and require PDK MUX4/DFF smoke tests before the mapped regression. Do not treat the first fast mapped run as evidence for or against the specific delay reset correction.

Final routed physical and equivalence results not established at this point.
