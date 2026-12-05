# Phase 8 — verified physical-design candidate

Freeze candidate b92da0f953075e3939e34790565c63a65153f214. The current official GDS run is [47457911111](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47457911111). No RTL, examples, testbench, synthesis configuration or official GDS workflow change in this evidence-only revision.

| Gate | Recorded result |
|---|---|
| Python | 28/28, run 47457911140 |
| RTL | 11/11, run 47457911140, 14356250.01 ns |
| Contract induction + equivalence | PASS, run 47457911074; 2595 equivalence cells |
| Browser | PASS, run 47457911082 |
| Pre-route mapping | PASS, run 47457911724; 7734 cells, 202898.4174 um2 |
| Pre-route IHP functional standard-cell simulation | 11/11, same run; 57.32 s wall time; PDK cell smoke test 64 MUX4 + 3 DFF cases |
| Revised official routed GDS/precheck/gate simulation | Running at time of evidence freeze |

The fast mapped flow uses the same PDK revision and Icarus 13 as the official gate workflow, but a different synthesis strategy. It is not official routed netlist signoff; area cannot be compared directly to the earlier LibreLane mapping. Earlier failures are retained. No fabricated-silicon test.

The original Phase 2 and Phase 6 physical layouts both passed official precheck, but their routed simulations failed. Revised physical results must be tied to the candidate SHA above. The evidence audit runs on completion of the official GDS workflow, checks exact-run job conclusions, archived source bytes and physical metrics, requires all eleven routed test cases with no failure/skip, and records GDS/LEF/netlist hashes. Electrical violation counts must be zero under this internal release criterion. The audit does not claim authenticity of arbitrary offline input files, and is not a replacement for the official flow.

The evidence-only commit uses [skip ci] to avoid restarting expensive physical builds of identical RTL/config/test files. The official candidate remains the pinned SHA above; the evidence workflow is separate and will be triggered by completed GDS runs or manually. Audit implementation still requires its own execution evidence.
