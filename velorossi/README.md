# VELOROSSI — WHISKEY VANILLA · Luxury Perfume Commercials

Two original 20-second vertical luxury fragrance commercials for VELOROSSI WHISKEY VANILLA (100 ml), produced from the uploaded product photography with the reference's first-19-seconds editing philosophy (atmosphere → symbolic textures → macro build-up → gradual reveal → hero shot).

## Final deliverables (`final/`)

| File | Duration | Resolution | FPS | Codec | Audio | Size |
|---|---|---|---|---|---|---|
| `VELOROSSI_The_Art_of_Luxury_4K.mp4` | 20.0 s | 2160×3840 (9:16) | 30 | H.264 CRF16 + AAC 256 kbps 48 kHz stereo | original score + sound design | 60 MB |
| `VELOROSSI_The_Signature_of_Presence_4K.mp4` | 20.0 s | 2160×3840 (9:16) | 30 | H.264 CRF16 + AAC 256 kbps 48 kHz stereo | separate original score + sound design | 52 MB |

**4K status: upscaled.** Scenes were authored and captured natively at 1080×1920 (HyperFrames/chrome-headless-shell, software GL) and upscaled to 2160×3840 with Lanczos + unsharp masking via FFmpeg. Not native 4K capture — clearly disclosed per brief.

## Creative concepts

**Version 01 — The Art of Luxury** (dark atmospheric, follows the reference structure closely)
1. 0–3.5 s — dark golden atmosphere: warm glow, gold motes, expanding light rings, light streak
2. 3.5–8 s — texture macro triptych: emerald velvet → ridged gold cap → amber resin, light-sweep match cuts
3. 8–12 s — bottle silhouette emerging from darkness, smoke, building warm backlight
4. 12–16.5 s — the reveal: cap close-up → glide down to emblem/label → full bottle
5. 16.5–20 s — hero: bottle on reflective black platform, emerald + gold lighting, typography: VELOROSSI · WHISKEY VANILLA · CRAFTED FOR PRESENCE

**Version 02 — The Signature of Presence** (modern architectural luxury)
1. 0–3.5 s — 3D perspective glide through gold-framed emerald architectural columns
2. 3.5–7.4 s — brand identity: gold emblem with light sweep, VELOROSSI reveal, PARFUM
3. 7.4–11.5 s — transformation: low-angle bottle emerging, cross to open-nozzle macro, botanical-green glow + smoke
4. 11.5–15.5 s — pedestal presentation: bottle on gold-rimmed platform, orbit parallax, reflection
5. 15.5–20 s — bottle + croc-textured presentation box, final brand composition

## Product preservation
- The bottle, cap, emblem, label and box in every shot are the **actual uploaded photographs** (white-bg keyed cutouts, verified clean edges) — no AI-reconstructed geometry, no altered branding.
- Label strings verified from source photos: `VELOROSSI` / `WHISKEY VANILLA` / `100 ml | 3.4 FL. OZ.`; box: `VELOROSSI · WHISKEY VANILLA · PARFUM`.
- On-screen typography is **pre-rasterized from static strings** (Cinzel + Cormorant Garamond, converted from woff2) — spelling cannot drift, and OCR verification passed: `VELOROSSI`, `WHISKEY VANILLA`, `CRAFTED FOR PRESENCE`, `PARFUM`. No AI-generated lettering anywhere.

## Audio (original, royalty-free — synthesized, no copyrighted music)
- V1: D-minor evolving pad, heartbeat sub-pulse, transition whooshes synced to cuts (2.6/7.5/11.2/15.6 s), metallic pings, reveal boom at 15.9 s, final bloom.
- V2: E-minor pad, architectural pluck ostinato, emblem ping at 3.9 s, pedestal boom at 11.3 s, brand bloom at 16.6 s, stereo (Haas widening), loudness-normalized to −16 LUFS / −1.5 dBTP.

## QC performed
- ffprobe verification of both masters (resolution/fps/codecs/duration) — pass
- Full-timeline luminance scan (no dead black gaps, no mid-video dropouts, controlled fades) — pass after fixes (end-fade timing, V2 scene-gap overlaps)
- Highlight clipping scan (0.00% of pixels >240 in all QC frames) — pass
- All text layers confirmed rendering (pixel-count checks per text zone) + OCR spelling verification — pass
- Frame-level visual review of scenes during production; cap-macro, scene-gap and end-card defects found and fixed before final render

## Toolchain actually used
- **HyperFrames** (heygen-com/hyperframes) — HTML/CSS/GSAP composition + chrome-headless-shell capture
- **FFmpeg/FFprobe** (static build) — upscaling, grading, audio mux, encoding, QC extraction
- **Python (PIL/numpy/scipy/fontTools)** — product cutouts, textures, text rasterization, score synthesis
- **yt-dlp** — installed; no reference URL was provided and no reference video was uploaded, so nothing was downloaded. Reference analysis used the provided 19-second shot table only.
- **OpenMontage** — repo cloned and set up (used as workflow reference); its end-to-end pipeline was not run to avoid conflicting with this brief's exact creative spec
- **mcp-for-blender** — server installed and runnable; **Blender itself cannot run in this headless sandbox** (no GPU/display), so the 3D scenes were realized as code-authored 2.5D/CSS-3D compositions instead — product accuracy guaranteed by using the real photos
- **Scenario skills** — installed; Scenario MCP server/API credentials are not connected in this environment, so no Scenario generation was used (per the no-false-claims rule)

## Layout
```
velorossi/
├── final/                      # the two 4K masters
├── assets/                     # product photos, cutouts, emblem, textures, text PNGs
├── compositions/v1|v2/         # HyperFrames projects (index.html + assets), re-renderable
├── audio/                      # original stereo scores (WAV)
├── scripts/                    # asset prep + audio synthesis
└── qc_frames/                  # QC extraction frames
```

Re-render: `cd compositions/v1 && npx hyperframes render --fps 30`
