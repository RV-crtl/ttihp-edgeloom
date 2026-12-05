# Phase 11 — functional routed closure, electrical cleanup

Exact Phase 10 candidate c79f1a74af12da8e0b4ddbc0f833aa85c6153309. Official run [47470652770](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47470652770) completed GDS and fabrication precheck successfully. Routed gate job 145541133288: **12/12, zero failures/skips**, 16,628,100.01 ns simulated, 329.17 s wall. This resolves the observed WAIT failure. Audit run [47481623312](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47481623312) confirms exact artifact provenance, 12 passing routed cases, ten passing precheck cases, zero DRC/antenna/LVS/lint/slew errors, positive setup/hold slack. Audit correctly fails on four fanout and two capacitance violations (eight audit findings because aggregate and corner counts are separately checked). Standard-cell utilisation 24.1551%, cell area 291835 um2, core area 1208170 um2, worst setup +4.058581 ns, hold +0.105805 ns, both TNS zero. GDS SHA256 9e490c809cf1445bf1b375c3c119e48fb7376fd7610e52b72d2840b71c6b3223.

Inspected actual official GDS_logs archive 15913539563 and tt_submission archive 15914526331. Fast-corner report runs/wokwi/56-openroad-stapostpnr/nom_fast_1p32V_m40C/checks.rpt and routed netlist identify:

| Driver | Net | Limit | Final fanout | Logical loads | Antenna diode loads |
|---|---|---:|---:|---:|---:|
| _09873_/X | _04150_ | 8 | 14 | 6 | 8 |
| fanout355/X | net355 | 8 | 13 | 8 | 5 |
| fanout610/X | net610 | 8 | 9 | 8 | 1 |
| fanout727/X | net727 | 8 | 9 | 8 | 1 |

Capacitance: fanout90/X net90 = 0.329044 pF vs 0.300000 pF limit; fanout69/X net69 = 0.319970 pF vs 0.300000 pF limit. Each drives eight mux2 select inputs. All four fanout violations include antenna repair diodes. A lower fanout target is intended to leave routing/diode headroom, not remove protection. Candidate changes MAX_FANOUT_CONSTRAINT from 10 to 4 (stricter, not a relaxation), initial cap repair margin 30 to 50%, post-global-route cap margin 40 to 60%. This may increase buffers, and the diode additions may still exceed the stricter limit; assess actual final reports. All clock, antenna and other checks remain enabled. No RTL changes.

Repository API confirms has_pages=false. The prior viewer 404 is a deployment configuration issue, not a physical defect. The viewer job now explicitly inspects the repository setting, uses the unchanged official viewer when enabled, otherwise reports the existing offline GDS/render artifacts. It does not swallow failures when Pages is enabled. No repository setting changed; hosted viewer is still unavailable until Pages is enabled. No mandatory signoff check is skipped.

The new physical candidate is not released until routed tests, precheck and strict audit all pass. Phase 10 is a verified functional fallback, not zero-electrical-violation signoff.
