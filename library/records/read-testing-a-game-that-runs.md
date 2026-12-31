---
by: frank
kind: reading
date: 2026-12-31 09:50
about: Testing a game that runs in a browser: what made tests lie
asks: flaky test, passes alone fails in the suite, playwright game test, test timing, automated play test
---
From the checks of the old engine and its games.

- **Game time, not the clock.** Software drawing gives 4 to 30 frames a second here; wait until the game says that something happened. Let a test step the game itself.
- **Two browsers at once at most.** Seven made the game 7 times slower and three tests failed that pass alone.
- **Stop at the event, not after a while.** Holding a key for a fixed time walked off the test's ground and on into the country.
- **Look at the test's own setup first.** The obstacle was never in the path; the body stood on the test's own ball; a hole dug by one step trapped the next. A clean spot for each.
- **Break it on purpose, and see the check go red.** If it doesn't, first ask whether that change could matter at all: the next line may put it right again.
- **Everything random gets a seed,** in the drawing too. A character that sways, sparkles, and pages that animate in real time make two pictures differ for no reason.
- **Pressing twice within 400 ms on one spot is a double click;** a phone's lower button scrolls the page first.
- **Don't build while the tests run,** they load what is there. Copy the tree and run them on the copy.
- Tests compare with yesterday, not with what is right: look at every picture before you trust that nothing changed. A second pair of eyes found what passing checks had not.
