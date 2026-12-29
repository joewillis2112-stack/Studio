---
kind: reading
date: 2026-12-29
by: studio
about: Graphs, memory systems and plain search on equal terms (arXiv 2609.38353 and 2610.24671)
asks: spreading activation, knowledge graph, hipporag, bm25
---
With the same notes underneath, plain keyword search scored 0.867 where the best graph method scored 0.844. On a small store, short steps to near neighbours did best, and spreading activation through the whole graph made it worse: taking that out gained 0.158. Leaving out empty words ("how", "use", "get") gained 36 to 59%. In the second study six elaborate memory systems had no consistent advantage over searching the raw history; some lost the answer while building themselves.

Here: words first, one short step to the neighbours, no spreading through everything.
