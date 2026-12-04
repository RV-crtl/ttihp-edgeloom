"""Create a formal-only copy of the published RTL and prove synchronous invariants.
No initialisation of program RAM is assumed. No timing, CDC or analogue claim.
"""
from pathlib import Path
import subprocess
import tempfile
root=Path(__file__).resolve().parents[1]
rtl=(root/'src/project.v').read_text()
assert rtl.count('endmodule')==1
props=(root/'formal/properties.vh').read_text()
helptext=subprocess.check_output(['yosys','-Q','-T','-p','help chformal'],text=True)
lower='async2sync; chformal -lower; ' if '-lower' in helptext else ''
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'formal.v'
    path.write_text(rtl.replace('endmodule',props+'\nendmodule'))
    prefix=f'read_verilog -formal {path}; prep -top tt_um_rv_crtl_edgeloom; {lower}memory_map; opt; '
    # Temporal induction: both base and induction steps must pass; failure exits nonzero.
    script=prefix+'sat -seq 2 -tempinduct -maxsteps 6 -set-assumes -set-def-inputs -prove-asserts -verify -timeout 180'
    subprocess.run(['yosys','-Q','-T','-p',script],check=True)
