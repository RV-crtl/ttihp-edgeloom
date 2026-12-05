"""Prove the new delay implementation equivalent to the archived RTL.
Both designs have the same interface and cycle semantics. Unwritten RAM
is unconstrained in the equivalence engine; no initial values are forced.
"""
import pathlib,subprocess,tempfile
root=pathlib.Path(__file__).resolve().parents[1]
old=root/'formal/baseline_phase6.v'
new=root/'src/project.v'
with tempfile.TemporaryDirectory() as d:
    # Standard Yosys sequential equivalence on matched state and output nets.
    script=f'''
read_verilog {old}
rename tt_um_rv_crtl_edgeloom gold
read_verilog {new}
rename tt_um_rv_crtl_edgeloom gate
proc
memory
opt
equiv_make gold gate equiv
hierarchy -top equiv
equiv_simple -seq 2
equiv_induct -seq 4
equiv_status -assert
'''
    subprocess.run(['yosys','-Q','-T','-p',script],check=True)
