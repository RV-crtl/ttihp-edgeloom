# Fabrication release gate

Status: NOT READY under strict internal release gate. Phase 10 passed official GDS, precheck and 12/12 routed groups; audit identified four fanout and two capacitance violations. See [Phase 11 physical evidence](../evidence/phase11-physical-closure.md). Current revision tightens repair targets without altering RTL. Reinspect the exact final candidate.

For the final submitted commit, record:
- exact commit, RTL hash, info.yaml/config.json hashes, flow version, PDK, tile allocation
- mapped cell count and area, die/core area and utilisation
- setup/hold worst and total negative slack at required corners; target clock, actual analysed constraints
- routing/antenna/DRC/LVS findings with applicable waivers (none assumed)
- GDS/LEF/netlist artifact links and checksums
- official Tiny Tapeout precheck successful
- same test suite on generated gate-level netlist successful
- inspect layout and pinout; retain artifacts before expiration
- public repository license, architecture, ISA, assembler, example programs, verification and AI disclosure
- final form link from official competition announcement

If a physical run fails, inspect its actual error before changing config. Do not disable checks to obtain green CI. No dual-engine or memory enlargement until measured area and timing justify it.

Official competition: https://www.tinytapeout.com/competitions/jane-street-tt-protocol-emulator/
Official announcement: https://blog.janestreet.com/protocol-emulator-asic-competition/
