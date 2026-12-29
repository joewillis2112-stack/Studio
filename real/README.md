# Real

How to make a picture that looks photographed, by whatever camera, in whatever light, of whatever was asked for. Copy how `film/films/cakes.py` and `four.py` are built; `three.py`, `bench.py` and `breakfast.py` are older and do some things a worse way.

**What makes a picture believable is in the library:** `node studio.mjs guide photograph` (about 2,300 tokens, once, before your first one), or `know` for one thing. The order of work: `know path/a-picture-that-passes-for-a-photograph`.

```
python film/views.py HDRI_ID                         a photographed room, turned six ways: choose by side light and a background you can read
python film/turn.py MODEL_ID                         a scanned thing from eight sides
python real/gather.py SUBJECT "mug,table" --snap     ordinary snapshots of a thing (149,500; LABELS lists what can be asked for)
python real/gather.py SUBJECT "words"                good photographs (25,000)      --phone: taken on phones      ALL: every subject again on a new machine
python film/render.py film/films/x.py --still 1 --clay --size 50 --samples 16      the light alone, in plain grey, in 20 s
python film/render.py develop raw.exr out.jpg ev=.4      the camera step alone, in seconds
python film/patch.py film/films/x.py 950,555,1290,800    one corner of a finished picture again
python real/measure.py picture.jpg --of lineup           where it sits among 60 snapshots (fetched by `lineup.py look`); ! marks what few of them do
python real/close.py picture.jpg --beside lineup         its busiest places at full size, over real ones. Before anybody else sees it
python real/lineup.py look | make | answer               the blind test
```
(`python` here means `node studio.mjs py`.)

## The three dials

Realistic is not a look. The words of the request set each one, however good or bad that is.

| Dial | From | To |
|---|---|---|
| **Light:** what's switched on | three `film.softbox()` flashes, or `film.sun()` through a window wall | one tube, `dim=.12`, and somebody standing in it (`somebody()` in `cakes.py` casts a real person's shadow) |
| **Camera:** `film.photo(camera=)` | `studio`, then `phone`, `compact`, `old` | `ds`: 640 x 480, noise, a shaking hand. Others: `doorbell` (with `stamp='...'`, and `film.camera(fisheye=110)`), `bw35`, black and white film; `cheap`, a phone of 2010; `instant`, in its white frame (`caption='...'`) |
| **The thing itself** | clean, a few crumbs, set down with care | sunk, mouldy, running (`rot()`, `fuzz()`, `ooze()` in `cakes.py`) |

Can't think of a hard one? `python3 tools/draw.py 4` draws prompts nobody chose; `film/films/drawn.py` and `drawn2.py` are its first eight. One set at five settings: `film/render.py film/films/cakes.py --take sun | studio | phone | ds | upload --still 1`.

## The blind test

Six pictures, one ours, the same subject, framing and size (the odd one out is found by its style first): `python real/lineup.py look "cake"`, then `make`, then `answer`. Name the makers of the other five. **Say nothing about the picture while making it,** not in messages and not in the names of steps. Then ask what gave it away: that answer is worth more than the score, and it goes in word for word (`learn verdict`). How earlier rounds went: `node studio.mjs know blind rounds`.
