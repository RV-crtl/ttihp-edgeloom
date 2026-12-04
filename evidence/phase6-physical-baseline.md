# First CMOS5L physical build

Baseline commit 97afe043f406333e25f25123fd9aadc41bafde6e; official run [47402864177](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47402864177). Downloaded tt_submission artifact 15882559024 (8,137,592 bytes), inspected commit_id.json, pdk.json, stats/synthesis-stats.txt and stats/metrics.csv. LibreLane 3.1.0.dev8, IHP-Open-PDK e73adb4045731ddec21634146d536380057f6a26. 8x4 tiles, 20 ns constraint. SHA-256 of src/project.v: cf9ca52179be0d877a9f04c62e882ba042fb3b0ef532a8e0d8e0d1f1efd1618b. SHA-256 of GDS: 078b3ce63267b9edeb14afc3d1e22582368eadefd284f7778ffe3bd61d0394db.

| Metric | Value |
|---|---:|
| Mapped cells | 11534 |
| Mapped cell area um2 | 234606.9852 |
| Core area um2 | 1208172.672 |
| Post-layout stdcell count | 15429 |
| Post-layout stdcell area um2 | 294372 |
| Stdcell utilisation | 24.3651% |
| Worst setup slack ns | 4.290168342 |
| Worst hold slack ns | 0.110723767 |
| Setup/hold TNS ns | 0 / 0 |
| Routing DRC, Magic DRC, antenna, LVS errors | 0 / 0 / 0 / 0 |
| Lint warnings/errors, inferred latches | 0 / 0 / 0 |

Per-corner setup / hold slack (ns): fast 10.850895 / 0.110724; typical 9.981602 / 0.301389; slow 4.290168 / 0.629024. Metrics also report 10 max-fanout and 16 max-capacitance violations at the fast corner; these require review before final signoff. Total instance area includes fill, not useful active utilisation.

GDS build passed; official gate-level test job 145325075390 failed all four groups on non-binary LogicArray values in external outputs after execution started. Precheck still running when inspected. Viewer job 145325075259 failed because GitHub Pages deployment was not enabled (404); this is separate from layout correctness. A dedicated diagnostic uses the unchanged archived netlist and compares cold versus host-prefilled RAM; it does not substitute for the mandatory full gate-level test. No X coercion or signoff waiver.

Phase 6 RTL and software run [47414285843](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47414285843) passed 28 Python and 10 RTL groups, all 11 example benchmarks generated. Formal job 47414285558 passed. Browser run 47414285723 passed the functional steps through export, abstention, invalid source and override, but failed its mobile width assertion. Responsive layout fix requires rerun.

Not tapeout-ready. Physical metrics apply to baseline, not a future modified RTL.
