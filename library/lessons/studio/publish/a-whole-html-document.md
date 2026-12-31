---
claim: Send a whole HTML document, from disk when it is big
known: source the publishing tool's limits
asks: artifact, upload, size limit, too big
cue: Upload fails with a size error when I send my big HTML page
cue: publishing a large HTML page artifact
since: 2026-12-22 studio
---
Sent as text the limit is 16 MB; as a file from disk 32 MB, which is how *First Watch* (17 MB) goes up. `build` leaves a `.page.html` for this.
