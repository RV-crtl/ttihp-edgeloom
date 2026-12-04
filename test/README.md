# EdgeLoom tests

Run the architectural and host regression from the repository root:
- python test/test_model.py
- python test/test_host.py
- python test/test_contract.py

Install Icarus Verilog and the packages in requirements.txt. From this directory, run make and python -m cocotb_tools.check_results results.xml. The testbench loads programs via the external pins and compares each cycle with the independent architectural model. The official Tiny Tapeout GDS action also invokes the same tests with GATES=yes and the generated gate-level netlist. The model tests and gate-level tests do not establish silicon timing or CDC correctness.
