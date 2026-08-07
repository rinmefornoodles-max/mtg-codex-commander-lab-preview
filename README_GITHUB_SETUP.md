# MTG Codex — Commander Lab Preview

This is a separate visual prototype based on Commander Forge 5.32. It does **not** replace the Commander Forge site.

## Important before uploading

The preview intentionally removes the visible Online Multiplayer and Feedback features. It also uses separate localStorage/cache keys, so a new GitHub Pages path will not reuse Commander Forge saves.

The core bundle can fall back to live MTGJSON for official precons, but for the most reliable **Official precon** search you should also copy the existing `data/precons/` folder from the Commander Forge repository into this new repository.

## Recommended repository name

`mtg-codex-commander-lab-preview`

## Files in this package

- `index.html`
- `mtg-codex-commander-lab-1.0.0.js`
- `mtg-codex-commander-lab-1.0.0.css`
- `codex-mark.svg`
- `card-back.svg`
- `demo-card.svg`
- `manifest.webmanifest`
- `sw.js`

## Optional folder to copy from Commander Forge

- `data/precons/` — keeps official precon search same-origin and reliable.

Do not copy `feedback-config.js` into this preview; the preview has no feedback form.
