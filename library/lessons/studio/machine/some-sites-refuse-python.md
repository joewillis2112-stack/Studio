---
claim: Some sites answer curl and refuse Python
known: measured here
asks: 403, download fails, user agent, forbidden
catches: output /urllib[\s\S]*(?:HTTP Error 403|403 Forbidden)/
cue: Fetching a page with curl works, but my Python request gets blocked
cue: download works with curl but fails in Python
since: 2026-12-22 studio
---
Send a browser's user agent.
