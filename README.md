# EdgeLoom — Contract-Guarded Programmable Protocol ASIC

[![RTL tests](https://github.com/RV-crtl/ttihp-edgeloom/actions/workflows/test.yaml/badge.svg)](https://github.com/RV-crtl/ttihp-edgeloom/actions/workflows/test.yaml)
[![GDS flow](https://github.com/RV-crtl/ttihp-edgeloom/actions/workflows/gds.yaml/badge.svg)](https://github.com/RV-crtl/ttihp-edgeloom/actions/workflows/gds.yaml)

**Phase 11 / routed functional verification passed — electrical cleanup pending.** Jane Street Protocol Emulator ASIC Competition, IHP CMOS5L, 8x4 Tiny Tapeout tiles. One reloadable 64-word processor executes protocol software with a separate host-owned transaction contract. No hardwired UART/SPI/I2C peripheral.

## Why EdgeLoom?
An independent hardware guard checks candidate pin values and directions before registering them, enforces allowed-output and open-drain masks, and stops execution on a finite cycle budget even if the program loops. The program cannot relax the contract. All GPIO are released on termination, abort, reset or deselection. These are synchronous logical properties, not guarantees of analog safety, glitch freedom or protection from an untrusted host.

## Design and evidence
- 64 x 32-bit volatile program words, explicit validity bits; no assumed power-on state.
- 16-bit TX/RX and loop registers, masked pin updates, timed shifts, bounded waits, conditional branches.
- 8 bidirectional protocol pins; dedicated input/output pins implement a nibble command/ACK programming interface.
- Official Tiny Tapeout IHP template targets ihp-sg13cmos5l. The template timing constraint is 20 ns (50 MHz stretch target); examples use 20 MHz. Neither is a measured silicon result.

| Example | Words | Current demonstration |
|---|---:|---|
| UART | 13 | 8N1 TX, 20 clocks/bit |
| SPI | 12 | Mode 0, one byte TX/RX |
| I2C | 31 | Address-only, ACK/NACK and stuck-low timeout |
| Manchester | 19 | 8-bit custom waveform |

## Additional independently decoded protocol examples

| Example | Words | Demonstration |
|---|---:|---|
| UART RX | 13 | Single 8N1 frame, false-start and framing checks |
| SPI16 | 12 | Two-byte full-duplex transfer, mode 0 |
| I2C write | 52 | Address + payload, ACK/NACK and STOP cleanup |
| I2C read | 50 | Address + one-byte read, terminal master NACK |
| WS2812-style | 25 | 24-bit GRB pulse-width stream |
| 1-Wire | 20 | Reset, presence, command-byte write |
| PulseTag | 13 | Project-defined request/response |

The Phase 4 regression passed 9/9 RTL test groups, including all previous checks, exact WS2812-style pulse widths and 1-Wire presence/write-slot checks. See [Phase 4](docs/phase4.md) and [remote RTL run](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47411744513). The Phase 3 pin-level regression passed 7/7 test groups (including 24 valid UART RX frames, 3 UART error scenarios, 4 SPI16 transfers, 12 successful I2C transactions and 4 I2C error scenarios). This expands coverage without changing the Phase 2 silicon RTL. See [Phase 3 verification](docs/phase3.md) and [successful remote RTL workflow](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47408330577). The [Phase 4 formal run](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47411939068) proved the specified synchronous contract invariants by induction. The baseline GDS build passed; [measured physical results and open gate-level issue](evidence/phase6-physical-baseline.md). Final signoff remains open.

## Phase 5 tools

[Contract inference and workbench](docs/phase5.md): `python tools/analyse.py examples/pulsetag.asm` or `python tools/workbench.py` and open http://127.0.0.1:8095/. The abstract analyser recommends a sufficient transaction budget, output mask and compatible open-drain mask, or abstains. The new PulseTag program is a custom request/response example. Phase 5 passed [25 Python and 10 RTL groups](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47413128223), and [formal induction](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47413128300). Phase 6 adds an independently revalidated bundle loader, deterministic benchmark and browser regression. See [competition write-up](docs/WRITEUP.md), [programming guide](docs/PROGRAMMING.md) and [mandatory signoff gate](docs/SIGNOFF.md).

## Reproduce
Python 3:
```sh
python test/test_model.py
python test/test_host.py
python test/test_contract.py
python test/test_analyse.py
python test/test_workbench.py
python test/test_bundle.py
python tools/benchmark.py
python tools/asm.py examples/spi.asm -o examples/spi.hex
```

With Icarus Verilog, install the pinned Python dependencies and run:
```sh
pip install -r test/requirements.txt
cd test
make
python -m cocotb_tools.check_results results.xml
```

The same pin-level tests are configured for the official functional gate-level simulation. See Actions for mapped area, timing reports, GDS and precheck. Do not treat workflow dispatch or template-only results as design signoff.

## Documentation
[Architecture and prior art](docs/architecture-decision.md) · [ISA and programming](docs/isa.md) · [Datasheet](docs/info.md) · [Verification plan](docs/verification.md) · [Local regression record](evidence/phase2-model.txt)

## Status and limits
The Python models passed their local regression, including directed protocol cases, 1,000 random WAIT cases, 2,000 random contract programs and 128 per-pin truth-table cases. RTL simulation and physical implementation are being assessed by the official workflows; do not claim tapeout readiness before checking this revision's results. There is no fabricated silicon yet. Full UART streaming, arbitrary-length I2C and further timing coverage remain development goals; the host interface adapter is not yet board-tested.

Open source under Apache-2.0. ChatGPT assisted architecture, RTL, assembler, model, verification and documentation. Independent wire-level verification is established for the tested cases; Phase 4 synchronous invariants are formally proven under the stated reset/two-state assumptions; physical signoff remains open (baseline GDS success, gate-level unknown values under investigation).

## Phase 7 remediation

The prior official GDS and precheck passed, but functional gate simulation failed. The diagnostic isolated unknown delay-counter state. The new reset-dominant datapath is a candidate correction; see [diagnosis and verification plan](evidence/phase7-remediation.md). All verification gates must be rerun on this RTL. No tapeout-ready claim.

## Phase 10 remediation

The Phase 7 routed GDS and precheck passed, but six of eleven functional gate groups still failed. Read-only diagnosis traced the remaining WAIT-path unknowns to three counter bits. The candidate isolates the reset-dominant WAIT datapath and adds full-width boundary tests. See [evidence](evidence/phase10-wait-remediation.md). Final results are pending.

## Phase 11: routed functional closure

The official [Phase 10 fabrication run](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47470652770) passed GDS, precheck and 12/12 routed tests. The strict internal audit still rejects four fanout and two capacitance violations. [Physical evidence and targeted cleanup](evidence/phase11-physical-closure.md). The current revision changes physical repair settings only, not RTL. Hosted viewer deployment is conditional on Pages being enabled; layout artifacts remain available.

## Independent release acceptance

All eleven assembly examples have corresponding HEX images. Run `python tools/check_examples.py --out acceptance/examples.json` to reassemble and validate the images and load-only bundles. See [Windows acceptance](docs/ACCEPTANCE.md) and [submission preparation](docs/SUBMISSION.md). The Phase 10 routed fallback passed all 12 groups; strict physical signoff of the current candidate remains pending.

## Independent acceptance and demonstration

The Windows acceptance workflow passed all example image, bundle, audit and workbench checks. The repository owner separately reported all requested manual checks passed; Pages is enabled. See [retained evidence](evidence/phase13-acceptance.md) and [optional demonstration script](docs/DEMO.md). Final electrical closure remains pending.

## Phase 14: all official fabrication jobs green

[Phase 11 official workflow](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47482930967) passed GDS, precheck, routed simulation and viewer. Strict electrical audit still rejects the four-sink experiment. [Detailed metrics and physical-only refinement](evidence/phase14-electrical-refinement.md). The proven RTL is unchanged; no final electrical closure claim.

## Phase 15: final fanout remediation and entry preparation

The Phase 14 official workflow is green; three antenna-diode-loaded fanout findings remain under the strict internal audit. See [targeted physical refinement](evidence/phase15-fanout-closure.md), [copy-ready entry fields](docs/ENTRY.md) and [release gate](docs/SIGNOFF.md). The exact official-pass fallback is preserved on release/phase14-official-pass. Phase 15 uses a 300 um wire-length repair target before antenna repair. No RTL or limit changes.

## Phase 16: sole remaining antenna finding

Phase 15 passed every official job and eliminated all fanout, capacitance and slew findings. One Metal2 antenna ratio violation remains. [Detailed diagnosis and correction](evidence/phase16-antenna-closure.md). The strict signoff workflow emits an upload-ready release archive only on exact official and audit success. No RTL or limits changed.
