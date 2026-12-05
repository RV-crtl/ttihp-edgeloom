# Phase 15 — last fanout findings: long wire branches before antenna repair

Phase 14 exact commit bca7da5e301c1b113b9c778e76e87e8349f8965b passed every official job in run 47493619157, including 12/12 routed groups, all ten prechecks and hosted viewer. Strict audit run 47504091344 found only three fanout violations, identical across three corners. Worst setup +4.0755151518 ns; hold +0.0938205096 ns; TNS zero; zero slew, capacitance, DRC, LVS and antenna violations; standard-cell area 292998 um2, utilisation 24.2514%.

Inspected actual GDS_logs artifact 15923896360 (post-PnR checks.rpt and 51-odb-reportwirelength/wire_lengths.csv), tt_submission artifact 15923626638 (routed netlist), and audit. All three drivers have library fanout limit 8 and actual fanout 9:

| Driver | Net | Functional loads | Diode loads | Routed wire length um |
|---|---|---:|---:|---:|
| _09873_/X | _04150_ | 6 | 3 (ANTENNA_19,20,21) | 851.220 |
| fanout343/X | net343 | 8 | 1 (ANTENNA_26) | 887.435 |
| fanout441/X | net441 | 8 | 1 (ANTENNA_27) | 961.525 |

The residual violations arise from diode loads, not an architectural or timing failure. Removing these diodes without a replacement antenna solution is unacceptable. The original resolved GRT_DESIGN_REPAIR_MAX_WIRE_LENGTH=0 did not impose an explicit wire-length cap. The targeted physical strategy is to shorten long branches before antenna repair using GRT_DESIGN_REPAIR_MAX_WIRE_LENGTH=300 um. This is a global routing repair parameter motivated by these three particular nets, not a hand edit of those net names; synthesis/PnR may produce different nets. It can add buffers and alter other nets. The exact 300 um target is an engineering trial, not a mathematically guaranteed bound on total routed net length. OpenROAD documentation describes inserting buffers to reduce wire RC delay and repair long wires: https://openroad.readthedocs.io/en/latest/main/openroad/rsz/README.html ; LibreLane configuration reference: https://librelane.readthedocs.io/en/latest/reference/step_config_vars.html.

Retain all Phase 14 slew/cap margins, antenna repair methods, original global fanout limit 10 and per-cell library limit 8. No RTL or mandatory flow modifications. No weakening of strict audit. Physical results must establish whether this changes the diode-load issue. Preserve Phase 14 at release/phase14-official-pass so the official-pass fallback is not lost. No final strict GO until fresh official build, precheck, routed tests and strict audit pass.
