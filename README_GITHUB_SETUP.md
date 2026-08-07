# MTG Codex — Commander Playtest Preview 1.2

This is a **separate GitHub Pages visual prototype**. It does not replace or modify the Commander Forge repository.

The concept is intentionally shown as an upgraded **MTG Codex → Deck Dr. → Test** feature because that is where the current Codex web playtest lives.

## Recommended repository name

`mtg-codex-commander-test-preview`

## Upload these files to the repository root

- `index.html`
- `mtg-codex-commander-test-1.2.0.js`
- `mtg-codex-commander-test-1.2.0.css`
- `codex-mark.svg`
- `card-back.svg`
- `demo-card.svg`
- `manifest.webmanifest`
- `sw.js`

The package also contains this guide and `PREVIEW_CHANGES.md`; uploading those is optional.

## Important

- Do **not** upload `feedback-config.js`. This preview intentionally has no Commander Forge feedback form.
- The visible Online Multiplayer option is removed and PeerJS is not loaded.
- The preview uses its own browser storage/cache names, separate from Commander Forge.
- The Codex navigation in this standalone repo is a visual integration mockup. Home/Scan/Search/etc. do not try to recreate the real Codex pages.

## Official precon search

The app can use its online MTGJSON fallback. For the most reliable same-origin official-precon search, you can later copy the existing `data/precons/` folder from the Commander Forge repo into this preview repo.
