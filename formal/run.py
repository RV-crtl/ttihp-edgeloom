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
lower='chformal -lower; ' if '-lower' in helptext else ''
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'formal.v'
    path.write_text(rtl.replace('endmodule',props+'\nendmodule'))
    prefix=f'read_verilog -formal {path}; prep -top tt_um_rv_crtl_edgeloom; {lower}memory_map; opt; '
    # Temporal induction: both base and induction steps must pass; failure exits nonzero.
    script=prefix+'sat -seq 2 -tempinduct -maxsteps 5 -set-assumes -prove-asserts -verify -timeout 120 -show running -show done -show fault -show remaining -show budget -show oe -show data -show allowed -show od_only -show f_seen -show f_active -show f_remaining -show f_abort -show f_invalid -show f_drive_reject -show f_shift_reject -show reason'
    subprocess.run(['yosys','-Q','-T','-p',script],check=True)
