# Programming workflow

1. Start the local workbench with python tools/workbench.py and open http://127.0.0.1:8095/.
2. Choose an example or write assembly. Analyse and simulate a stimulus. Export JSON bundle.
3. Run python tools/bundle.py edgeloom.json --emit load-plan.json. The validator recomputes the instruction digest and inference. A fault experiment with an inadequate envelope or unbounded program will not validate.
4. Use tools/bundle.py program(host,bundle,start=False) with the transport-independent tools/host.py Host, or use the verified nibble-command plan in a compatible controller. START is separate. A physical adapter must be validated on the actual chip.

## Future Tiny Tapeout demo board
The official RP2350 SDK supports project selection, ui_in writes, uo_out reads and clock control. See https://www.tinytapeout.com/guides/get-started-demoboard-etr/ . Configure the correct project, ASIC_RP_CONTROL, DIP switches off and uio_oe_pico=0 so the RP2350 does not drive bidirectional protocol pins. With no external contention, reset with ui_in=0 and provide at least four core clocks while reset is asserted. Deassert and wait four clocks. For each load-plan command, write command/nibble with the old toggle; allow at least three core cycles; flip toggle; keep data stable until ACK. ACK is receipt, not success. After loading, confirm idle and no fault before START. For initial bring-up prefer manual clock stepping and no attached peripheral. Reset to release pins before stopping a clock if a program is active. Never attach push-pull drivers against each other. External pull-ups are required for open-drain buses. No hardware test is claimed yet.

The command plan is generated for contiguous program storage at address zero and entry zero. The tool does not promise electrical safety, enforce an external trust policy, authenticate bundles, or confirm actual RAM readback.
