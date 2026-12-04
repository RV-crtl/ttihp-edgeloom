# Phase 4 evidence

[RTL run 47411744513](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47411744513), commit 1b9f9406264c114cfc3b87de84eb8619f5bf6c39: 9/9 RTL groups, zero failures, 13816300.01 ns simulated. The original independent I2C tests pass with shared STOP code (52/50 words versus 57/55). The added LED test verifies 24 pulses, bit order, 7/14-cycle high time, 26-cycle symbol period and long initial/final low. The 1-Wire test checks 3 presence cases, 2 failure cases, 10000-cycle reset, 120/1200-cycle low widths, 1400-cycle slot spacing and output release.

[Earlier formal run 47408515805](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47408515805): base cases through length six proven; induction did not converge. [Run 47411744415](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47411744415) with revised harness stopped after a diagnostic option parsing error. The diagnostic arguments are corrected in the next revision. No unbounded proof claim is made.

The core RTL is unchanged, and no physical metrics or silicon measurements are yet available.
