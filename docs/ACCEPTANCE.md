# Independent Windows acceptance (no extra packages or hardware)

Use a fresh directory rather than overwriting an existing clone with uncommitted work.

~~~powershell
git clone https://github.com/RV-crtl/ttihp-edgeloom.git EdgeLoom-acceptance
cd EdgeLoom-acceptance
git rev-parse HEAD
py -3 --version
py -3 tools/check_examples.py --out acceptance/examples.json
py -3 tools/test_signoff.py
py -3 tools/workbench.py
~~~

Expected: eleven ASM/HEX and validated load-only bundles pass; eleven audit fixture
tests pass; server prints http://127.0.0.1:8095. If occupied, use --port 8096
and the corresponding browser URL. Do not expose the local server publicly.

Open the URL in a normal browser. Load PulseTag (the default). Use stimulus
[[0,0],[20,3]] and click Analyse + simulate. Expected: BOUNDED, 13/64 words,
budget 234, allowed 4, open-drain 0, simulation state done, reason 0.
GPIO2 emits the four tag bits 0,1,0,1 (LSB first, selector high).
Export HEX and JSON bundle. Save the JSON as edgeloom.json in the clone root,
then open a second PowerShell terminal in the clone root and run:

~~~powershell
py -3 tools/bundle.py edgeloom.json --emit acceptance/load-plan.json
~~~

Expected: validated_words 13, commands 119, budget 234, allowed 4, open_drain 0.
The separate START command is not in the load-only list. Return to the browser,
enable Override inferred contract, set budget 6, allowed 4, open-drain 0,
click Analyse + simulate. Expected: fault, reason 4, cycles 6,
contract_covers_inference false. Exporting a fault-experiment JSON is permitted
for inspection, but bundle.py must reject it if used for programming.

Disable the override. Replace the source with "a: jmp a", analyse; expected
ABSTAIN, no automatic contract or exportable programming bundle.
Restore PulseTag. Stop the server with Ctrl+C.

Send terminal output (including commit SHA) and screenshots of the normal
and fault cases. Do not send tokens, passwords or unrelated terminal content.
These manual checks are optional but provide a separate Windows-machine check.
They do not replace official ASIC signoff or physical board testing.

## Optional hosted layout

Repository Settings > Pages > Build and deployment > Source: GitHub Actions.
The available connector cannot enable Pages. The Phase 11 viewer checks
whether Pages is enabled; otherwise it reports the offline GDS/render artifacts.
Pages is not a mandatory physical gate. If you enable Pages after the fabrication
run completes, rerun only the viewer job from that run if available.
Do not purchase anything or change repository visibility.

## Physical checks

The automated signoff audit reads the official run's exact source, physical
metrics, precheck XML and routed regression inventory. Do not use a green RTL
badge or viewer deployment as proof of electrical closure. See SIGNOFF.md.
