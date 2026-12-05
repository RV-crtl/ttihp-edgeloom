# EdgeLoom — competition entry preparation

**Status: final physical verification pending. Do not submit as a signed-off design yet.**

## Project summary
EdgeLoom is a reloadable protocol-processing ASIC with a host-owned, hardware-enforced execution contract. The same generic instruction engine executes UART, SPI, I2C, Manchester, LED pulse-width signalling, 1-Wire and custom PulseTag programs. A conservative host analyser infers transaction cycle limits and pin permissions, abstaining when it cannot establish a bounded envelope. The separate hardware guard enforces output masks, open-drain restrictions and deadlines, releasing GPIO on termination or faults.

## Evidence available to reviewers
- [Architecture and instruction set](isa.md)
- [Technical write-up](WRITEUP.md)
- [Programming guide](PROGRAMMING.md)
- [Frozen candidate evidence](../evidence/phase8-candidate.md)
- [Audit validation](../evidence/phase9-auditor-validation.md)
- [RTL and software tests](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47482931061): 12 RTL groups and 28 Python tests.
- [Formal and equivalence](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47482931004): synchronous induction proof and sequential equivalence to preceding RTL.
- [Mapped IHP functional simulation](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47470652999): Phase 10 pre-route standard-cell regression, 12/12. Not routed PPA.
- [Browser verification](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47482931010): desktop/mobile, export and fault handling.
- [Phase 10 official fabrication](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47470652770): GDS, precheck and 12/12 routed tests passed; strict electrical audit still rejects four fanout and two capacitance violations.
- [Phase 11 official fabrication](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47482930967): all official jobs passed (including 12/12 routed tests and hosted viewer), but strict internal electrical audit failed. [Phase 14 physical refinement](../evidence/phase14-electrical-refinement.md) documents the next candidate.
- [Physical evidence](../evidence/phase11-physical-closure.md).
- [Independent Windows acceptance](ACCEPTANCE.md): owner reports success; [executed Windows CI and retained evidence](../evidence/phase13-acceptance.md).
- [Optional 90-second demonstration script](DEMO.md).

## Demonstration sequence (optional)
1. Run python tools/workbench.py and open the local browser URL.
2. Load PulseTag; explain arbitrary program loading and conditional response.
3. Analyse, inspect the inferred 234-cycle budget and output mask 0x04, and simulate a request.
4. Override the budget to 6 cycles to demonstrate deadline rejection in the architectural simulator.
5. Show exported bundle validation and the real RTL/formal/mapped workflow results. Clearly label simulation, and do not claim a fabricated chip.
6. Present final GDS, physical reports, precheck and routed regression only after the exact candidate passes.

## Submission checklist
Public repository: https://github.com/RV-crtl/ttihp-edgeloom ; licence Apache-2.0 ; functional fallback c79f1a74af12da8e0b4ddbc0f833aa85c6153309; physical optimisation candidate 0e12297b9aec010b4ad4c47407d7dfc9cb317f36 (documentation and generated example follow-ups do not change the engineering inputs). Final routed GDS, official precheck, full gate-level regression and internal electrical audit must be confirmed and archived before release. Include the final evidence links and exact commit in the form. Disclose ChatGPT assistance in design, code, testing and documentation. No fabricated silicon or general protocol-compliance guarantee is claimed.

Official competition: https://www.tinytapeout.com/competitions/jane-street-tt-protocol-emulator/
Official announcement: https://blog.janestreet.com/protocol-emulator-asic-competition/
The official pages were checked on 5 December 2026 and still say the final form will appear closer to the deadline. Deadline 18 January 2027, 23:59 AoE (19 January 2027, 22:59 AEDT).
