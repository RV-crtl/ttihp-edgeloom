# Copy-ready competition fields

Use these fields where applicable once the official form is released. The exact field labels, character limits and submission mechanism are not yet known; adapt to the actual form. Do not claim fabricated silicon or zero electrical findings without exact evidence.

**Title:** EdgeLoom — Contract-Guarded Programmable Protocol Processor

**Repository:** https://github.com/RV-crtl/ttihp-edgeloom

**Interactive layout:** https://rv-crtl.github.io/ttihp-edgeloom/ (check it reflects the selected fabrication commit)

**Short description:** A reloadable timed GPIO engine with conservative host-side execution-contract inference and independent hardware enforcement of deadlines, pin permissions and open-drain restrictions.

**Technical description:** EdgeLoom combines a 64-word programmable instruction engine, eight bidirectional GPIOs and a host-owned hardware guard. Eleven programs cover seven signalling families: UART, SPI, I2C, Manchester, WS2812-style signalling, 1-Wire and custom PulseTag. A conservative analyser infers a bounded cycle envelope and output permissions or explicitly abstains. The guard enforces the supplied deadline and logical pin restrictions independently of instruction contents. A local workbench assembles, analyses and simulates programs; a separate bundle validator recomputes the inferred contract before generating a load-only command plan. Independent pin-level protocol tests, formal synchronous invariants and sequential equivalence complement routed standard-cell simulation.

**Differentiation:** The contribution is the integrated contract-inference and hardware-enforcement architecture, rather than a claim to invent programmable I/O. Boundedness and GPIO constraints are checked separately from functional protocol correctness. Scope and tradeoffs are discussed in docs/WRITEUP.md.

**Process and dimensions:** IHP SG13CMOS5L, 8x4 tiles, nominal demonstration clock 20 MHz, physical constraint 50 MHz.

**Verified functional evidence:** The Phase 14 exact commit bca7da5e301c1b113b9c778e76e87e8349f8965b passed every official fabrication workflow job (GDS, precheck, 12/12 routed groups, viewer), 28 Python tests and formal/equivalence checks. The strict internal audit reports three fanout findings with all other checked physical limits passing. If a later candidate passes strict signoff, replace this paragraph and exact commit with the verified final report; do not copy the old metrics as new results.

**Evidence links:** https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47493619157 ; https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47504091344 ; https://github.com/RV-crtl/ttihp-edgeloom/blob/main/docs/WRITEUP.md

**AI assistance:** OpenAI ChatGPT assisted architectural exploration, RTL, programming tools, formal properties, tests, physical-design analysis and documentation. Execution evidence is linked in the repository. The entrant reviewed the design and performed independent local software acceptance. The design has not been fabricated or physically measured.

**Final action:** Select the exact verified release, attach the requested artifacts and copy the appropriate fields after the official form appears. Confirm entrant identity, contact details and any competition declarations personally. No entry has been submitted yet.
