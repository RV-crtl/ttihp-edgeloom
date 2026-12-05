# Evidence auditor validation

The downloaded mapped-regression ZIP from run 47457911724 contains the eleven exact passing Cocotb test cases, confirmed by parsing test/results.xml. The latest successful pre-route mapping remains distinct from routed fabrication verification.

The original auditor (Git blob c1519f133b033706a70b59b78430acdd4cba9e95) was run locally against the actual baseline archives from run 47402864177: tt_submission, gatelevel_test_results and precheck_reports. All three archived source blobs were independently compared against GitHub at the baseline commit. It correctly rejected the baseline for failed gl_test, nonzero electrical counts and incomplete/failed routed test inventory.

The revised auditor adds exact ten-case precheck XML verification, explicit zero electrical violation counts at all three reported corners and duplicate metric detection. Local tests: 10/10 passed, consisting of a synthetic positive fixture and nine independent rejection controls. The genuine baseline remains rejected with 13 findings (including individual corner violations). No synthetic evidence is claimed as a physical result. Local tested blob hashes: auditor 708fc5f54c81020bce3b74c5c2d222b3d72abfcd; test 0c6d6a6a24db8a5f7b11e3ca640f0136d3e5c1bf.

The candidate b92da0f953075e3939e34790565c63a65153f214 is unchanged. Revised official GDS workflow 47457911111 remains running at this checkpoint, with no artifacts yet. No final signoff claim.
