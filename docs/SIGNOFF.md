# Fabrication release gate

Status: NOT READY. The baseline GDS build passed, with 24.3651% standard-cell utilisation and positive setup/hold slack at 50 MHz. See [physical evidence](../evidence/phase6-physical-baseline.md). Gate-level regression failed on unknown output values; the controlled diagnostic is not signoff. Precheck and final-revision physical results must be inspected. GitHub Pages viewer deployment requires repository configuration. RTL and formal proofs do not substitute for gate-level verification.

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
