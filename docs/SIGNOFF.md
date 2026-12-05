# Fabrication release gate

Status: Phase 15 official workflow passed and all slew/fanout/capacitance limits passed, but one antenna finding remains. Phase 16 targets the remaining Metal2 branch and increases antenna repair effort. Strict GO requires the exact candidate's official fabrication and strict audit to pass, followed by the automated verified release archive. See [Phase 16 evidence](../evidence/phase16-antenna-closure.md).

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
