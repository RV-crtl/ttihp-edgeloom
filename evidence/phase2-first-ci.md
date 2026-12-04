# Initial CI diagnosis

Commit 508ead3f8eac91798ae713bd3b5c4071797d574b: [RTL run 47402586513](https://github.com/RV-crtl/ttihp-edgeloom/actions/runs/47402586513).

Architectural and host regression passed. Icarus 12.0 compiled the RTL. Cocotb 2.1.0 reported 1 pass (loader_and_abort) and 3 failures, each with AttributeError: tb contains no child object named uio_out, at the data-output comparison. These were incomplete tests, not equivalence passes. The external data net is now observed via a dedicated procedural monitor in tb.v. No assertion was removed or weakened, and no processor RTL changed. The new commit must be tested independently. 
