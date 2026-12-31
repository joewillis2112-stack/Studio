---
by: frank
kind: reading
date: 2026-12-31 09:50
about: Old games that already run as open code, and which of them run in a phone browser
asks: open source remake, which games can be mashed up, rust port, wasm game, playable classic, emulator to embed
---
Checked by building or cloning them in October 2026; look again, for new ones appear every week. All need their own data unless it says so.

**Built for a browser and run on one page:** pico-r (every PICO-8 cart; 197 KB, no imports, the host drives it: the easiest guest) · liuyanghejerry/open-pokered (Pokémon Red whole; use its `pokered-runner-web`: a tick in, 160 by 144 pixels out, 0.47 ms) · Ragnaroek/iron-wolf (Wolfenstein 3D; nightly Rust, its own 70 Hz loop, no touch) · krepl/SDLPoP-rs (Prince of Persia; needs a page with COOP and COEP headers, so no single file) · kvark's vange-rs (Vangers).
**Runs in a browser, not built here:** ruffle-rs/ruffle (nearly every Flash game; `ExternalInterface` talks to it) · another-world-suite · stared/chromatron-oxide (a laser puzzle) · igorlira/dirplayer-rs (Shockwave).
**Good on a computer:** flukejones/room4doom (Doom, free data in Freedoom) · Ophois47/Davenstein and dntAtMe/star-andreas (Wolfenstein, GTA San Andreas in part; one engine version, so they go into one program) · SK8-ENGINE/skate-3-rust-engine · doukutsu-rs (Cave Story) · kenerwin88/zelda-rs.
**Rules only, to put under anything:** vjeux/pokemon-showdown-rs and battler (creature battles) · tetrs · conundrumer/lr-core (Line Rider) · SimHacker/micropolis (SimCity).
Free data: Freedoom, the Doom, Quake, Duke and Wolfenstein sharewares. The full tables with sizes: gamemosh, mashup-research/SHORTLIST.md and MOBILE_PICKS.md.
