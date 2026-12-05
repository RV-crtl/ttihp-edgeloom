# Phase 14 — official workflow green; electrical optimisation refinement

The [Phase 11 official workflow](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47482930967) for 0e12297b9aec010b4ad4c47407d7dfc9cb317f36 completed successfully: GDS, ten prechecks, 12/12 routed functional tests (16,628,100.01 ns simulation), and the hosted viewer. The [strict audit](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47492728579) still rejects electrical findings only. RTL SHA256 6d7789fafa2be03d409f89fd2eda69b82e5425f6ed7abfde6035cf431b52e1cd is identical to Phase 10. GDS SHA256 96be7e85f5e9135ac0d6401d8ddeed5471c81b1993a34588d99ba895c34daa6b.

| Metric | Phase 10 | Phase 11 |
|---|---:|---:|
| Standard-cell area um2 | 291835 | 324008 |
| Utilisation | 24.1551% | 26.818% |
| Worst setup slack ns | +4.058581 | +9.595841 |
| Worst hold slack ns | +0.105805 | +0.094358 |
| Setup/hold TNS | 0/0 | 0/0 |
| Slew violation count | 0 | 3 |
| Fanout violation count | 4 | 47 |
| Capacitance violation count | 2 | 0 |
| Routing DRC, Magic DRC, LVS, antenna | 0/0/0/0 | 0/0/0/0 |

Important: fanout counts are not like-for-like because Phase 11 deliberately tightened the global SDC constraint from 10 to 4. Actual report in artifact 15918873851, runs/wokwi/56-openroad-stapostpnr/nom_fast_1p32V_m40C/checks.rpt, shows four clock drivers clkbuf_2_{0,1,2,3}_0_clk/X with fanout 16 vs limit 4. Seven additional non-clock drivers have fanout 9–14. Thirty-six other drivers have fanout 5–8. At the slow corner, three slew pin findings on one signal path (_12980_/Y 2.947451 ns, _12981_/A 2.950111 ns, _13708_/A2 2.950117 ns vs 2.507400 ns). No cap violations. Thus the four-sink experiment is not a good basis for the final design.

The new physical-only candidate restores MAX_FANOUT_CONSTRAINT=10 (the original resolved flow constraint; per-cell library limits still apply). This is an explicit rollback of the Phase 11 experimental tightening, not a waiver or an assertion that Phase 11 passed. The strict auditor remains unchanged and requires zero reported violations. Increase initial and post-global-route slew repair margins to 50% (previously 30%), retain 50%/60% cap repair margins, and use jumper-only antenna repair during global routing to reduce added diode loads. Detailed routing retains both jumper and diode methods and all final antenna checks remain in force. Jumper-only early repair may fail to close antenna violations; if so, revert that method or choose another verified physical candidate. See https://openroad.readthedocs.io/en/latest/main/openroad/grt/README.html and https://librelane.readthedocs.io/en/latest/reference/step_config_vars.html. No RTL, pinout, clock, cell library, verification or audit changes.

Phase 10 remains the best previously completed design under the original electrical limits (six findings). Phase 11 is an independently successful official workflow, but not a strict electrical release. Compare new reports at consistent constraints; do not claim improvement merely from reversing the tightened fanout target.
