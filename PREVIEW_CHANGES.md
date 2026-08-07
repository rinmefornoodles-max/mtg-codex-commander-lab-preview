# Preview 1.3 changes

- Keeps the MTG Codex **Deck Dr. → Test** shell but restores **Test Your Deck** as the page title.
- Removes the landing-page **Settings** shortcut. Table tools/settings remain available only while actually using the tabletop, where closing them reveals the exact screen underneath.
- Removes the **Built for web** marketing card.
- Keeps **Simulate & Rate (PRO)** visually separate as an existing Codex-owned feature; the standalone preview does not recreate or replace it.
- Keeps Commander Playtest and the Interactive Commander Tutorial as the preview's additions.
- Fixes official-precon deployment architecture: a new GitHub Action builds same-origin Commander precon files into `data/precons`, avoiding MTGJSON browser/CORS failures.
- Rewords precon loading/errors so the UI no longer tells normal visitors to debug MTGJSON directly.
- Keeps the neutral Codex black/charcoal tabletop with gold, purple, and blue hierarchy instead of the old Commander Forge green-black visual identity.
