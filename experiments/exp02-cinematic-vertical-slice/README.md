# Stillroom

**The other side of the lens** is a local cinematic portrait study. Scrolling takes the visitor from Johnston's 1896 self-portrait into her studio, then across a developing print to the photographer holding her camera around 1950. Use the film index to cut directly to any exposure. The masthead includes a skip to the introduction.

## Open

Open [index.html](index.html) directly, or run this command from the workspace root and visit [the local site](http://127.0.0.1:4176/).

```powershell
python -m http.server 4176 --bind 127.0.0.1 --directory experiments/exp02-cinematic-vertical-slice
```

The three web images, two fonts, styles and script ship with the site. Deployment consists of copying `index.html`, `style.css`, `director.js` and `assets/` together. The local source and review folders are for production handoff.

## Review

| Open | Use |
| --- | --- |
| [Preview film](evidence/final/preview.webm) | Short Chromium screen recording of a forward and reverse pass |
| [Concept boards](direction/concepts.jpg) · [Treatment](direction/treatment.md) · [References](direction/references.md) | Compare three proposals and the rationale for the selected cut |
| [Six-frame storyboard](direction/storyboard.jpg) | Inspect the planned shot grammar before production |
| [Desktop frames](evidence/final/desktop-contact.jpg) · [Mobile frames](evidence/final/mobile-contact.jpg) | Inspect six browser states on each viewport |
| [Refinement proofs](evidence/refinement.jpg) · [Review ledger](visual_review_ledger.md) | Compare the original crops and wipe with the review cut |
| [Photograph sources](sources/SOURCES.md) · [Type licence](assets/OFL.txt) | Find full-frame scans, author/date records, rights advisories and type licence |
| [Browser checks](evidence/final/validation.json) · [Image checks](evidence/final/image-sanity.json) | Verify capture results, comparable reverse checkpoints and fallback states |

## Production

The hybrid composition uses preprocessed photographic plates and semantic HTML. The photographic perspective comes from the scans. The virtual tabletop move uses independent translations, rotations and scales for each mount. A single scroll position drives these moves, the studio track, two occlusion wipes, a registered negative-to-positive mask, and type timing. Edit the curves in [director.js](director.js), crops in [prepare_assets.py](tools/prepare_assets.py), and responsive framing in [style.css](style.css).

The site uses native scrolling and fragment links. With JavaScript off or reduced motion enabled, all three chapters appear in reading order. Very short, narrow viewports also use the static sequence. The director processes scroll events on demand, suspends updates offscreen or in a hidden tab, and disconnects its observer and listeners on final page exit.

With the server running, these commands reproduce the assets, boards and browser evidence using the workspace's existing Python, NumPy, Pillow, Playwright and installed Chromium.

```powershell
cd experiments/exp02-cinematic-vertical-slice
python tools/draw_boards.py
python tools/prepare_assets.py
node --check director.js
python tools/verify.py reproduced --video
```

The comparison sheet uses the preserved first and final capture folders. Run `python tools/review_sheet.py` after changing those inputs. The runtime requires no installation or bundling. Instrument Serif roman and italic come from the [Google Fonts source](https://github.com/google/fonts/tree/main/ofl/instrumentserif) under SIL OFL 1.1. The mark, deterministic paper texture, typography layout, choreography and boards were authored for this experiment.

## Artistic scope

The historical photographer is a stand-in for a future authorised sitting. Her photographs span roughly 54 years. The edit compresses that interval into a short portrait essay. Movement is limited to the photographed viewpoints, and the simulated negative in the last transition is an interpretive device. The blue middle shot briefly gives the sitter's absence narrative weight. Whether that beat earns the eventual reveal is the central human review question.

Browser evidence is from local Chromium and emulated viewport sizes. Physical mobile input, iOS Safari and the eventual subject's portrait session remain untested. Production stops here for the human artistic review.

