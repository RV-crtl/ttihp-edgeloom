# Optional judge demonstration — 90 seconds

This is a recording script, not an existing video. Use the actual workbench and workflow evidence. Do not imply that a fabricated chip exists.

| Time | Show | Narration |
|---|---|---|
| 0–12 s | Repository and architecture summary | EdgeLoom is a reloadable protocol engine for eight bidirectional pins. Timing and protocol behaviour are programmed into 64 instruction words. |
| 12–32 s | Workbench, PulseTag, stimulus [[0,0],[20,3]] | This custom request-response protocol requires no dedicated silicon. The analyser infers a sufficient cycle budget of 234 and permits only GPIO2 as an output. |
| 32–45 s | Normal trace, output bits 0,1,0,1 | The architectural model responds to the request and selector. The same ISA supports eleven examples across seven signalling families. |
| 45–58 s | Override budget to 6, allowed 4, open drain 0 | A short deadline causes fault reason 4, with GPIO released. The independent hardware guard enforces the host-owned contract. This screen is simulation, not silicon measurement. |
| 58–67 s | Source a: jmp a, override disabled | If bounded execution cannot be established, the analyser abstains rather than inventing a guarantee. |
| 67–82 s | Official routed regression and layout | Twelve functional gate-level groups and ten fabrication prechecks passed on Phase 10. Formal induction and sequential equivalence supplement simulation. |
| 82–90 s | Exact final physical results and repository URL | Present the actual final audit only when available. Until then disclose four fanout and two capacitance violations on the functional fallback. |

Start the workbench using python tools/workbench.py. Reproduce the independent tests using [ACCEPTANCE.md](ACCEPTANCE.md). Show the exact physical commit and run alongside the layout. If the final electrical candidate has not passed, do not replace the fallback metrics with unverified numbers. Use the final candidate's artifacts when they are available.

The technical write-up, rather than video production quality, is the main deliverable. Include ChatGPT assistance disclosure in the submission.
