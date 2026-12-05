# Phase 10 — targeted WAIT reset remediation

Official Phase 7 routed build 47457911111: GDS and precheck passed, 5/11 routed groups passed. The delay reset regression passed. Remaining failures were non-binary status values on WAIT-related paths. Physical: 0 slew, 8 fanout, 9 capacitance violations; worst setup +3.568 ns, hold +0.113 ns, standard-cell utilisation 24.23%.

Isolated diagnostic branch diagnostic/phase10-wait, commit 4073e8c6850306e36dae7be252684f6b965d5a96, run [47470477970](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47470477970). It retrieved the exact Phase 7 routed netlist (run 47457911111), verified archived RTL equality, and added only read-only probes. Before the first WAIT, misses=00X0XX000000, delay_left=0, PC=0, status=running. Fan-in traced the X bits to misses[6], [7], [9] flip-flops with inactive reset pins. A three-cycle unmatched WAIT produces unknown status at its third cycle; matched WAIT can complete. This reproduces the specific fault without X forcing, memory prefill or modified mapped logic.

Candidate isolates the WAIT counter's feedback and clear logic, retains exact reset, START, ABORT, matched-WAIT and timeout semantics, and adds a pin-level counter-boundary regression covering 24 limits including 4095, near-deadline success, consecutive WAITs, abort and deselection. Existing tests and assertions are unchanged. Formal induction and equivalence to original Phase 6 RTL must pass, along with pre-route and official routed regression. Audit now requires the twelfth routed group when the WAIT remediation source is present.

The actual resolved Phase 7 configuration used post-global-route slew/cap margins 10%/10% despite the earlier placement repair 30%/30%. New post-global-route margins 30%/40% target residual electrical violations. No clock, fanout limit, cap limit or check is relaxed. This is a measured-report-driven candidate, not evidence that electrical closure has occurred. The archived netlist has combinational nets with >10 receiving pins; actual STA findings remain the release criterion.

No new ISA or protocol functionality. Do not submit before final routed simulation, precheck and electrical audit pass.
