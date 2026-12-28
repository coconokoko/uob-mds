# CLAUDE.md

Read `README.md` first: it explains the experience, how the script is organised, the art-direction rules and the known next steps.

- `index.html` is one self-contained HTML file. Edit in place; don't add a build step, bundler, framework or package.json unless asked.
- Keep three.js pinned to `0.160.0` via the existing import map.
- Don't rename localStorage keys (`mds-style-colours-v1`, `mds-style-light-v1`); wrap storage access in try/catch.
- Keep the stage flow working: stages 0–5, build animations, Back, Reset, camera shots and first person.
- Follow the art-direction rules in README.md (soft toon ramp, barren = stone and recovered = biome colours with height gradients, rounded ground-tinted grass, minimal-branch oaks, block clouds mostly over water, haze + air shell instead of a rim glow, no day/night).
- Before committing: load with no console errors, step through stages 0–5, play a build, try first person and the Style drawer.
- Commit messages: `<area>: <what changed>`, one logical change per commit.
