# ADR 0003: One visual system for fifteen chapters

**Status:** accepted, 2027-01-01

## Decisions

* **Palette.** A warm paper background (#fbfaf7), ink text, and one fixed colour per asset:
  equities navy, housing brick, bonds teal, bills grey, wealth gold. Orange is not used for data.
* **Diverging scale.** Returns are coloured brick (loss), paper (zero) and teal (gain), centred on
  zero, in stripes, heatmaps and tile maps.
* **Titles state the finding.** Every chart has a kicker (chapter), a title that is a sentence with
  the key number, a subtitle explaining what is drawn, and a source caption. Numbers in titles and
  captions are computed in the drawing function, never typed.
* **Maps are tile cartograms.** Sixteen countries of very different size read better as equal tiles
  in rough geographic positions than on a projected map.
* **Animations** are GIFs of at most ~1 MB, made from the same drawing functions as the stills.
