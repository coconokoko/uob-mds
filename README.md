# uob-mds

A Claude Code plugin that keeps 3D educational web games consistent across modules, submodules and teams. Built from the *My Digital Space* learning game for students aged 10 to 16.

Each team owns one skill inside this plugin. Teams add their own skill folder (see Contributing):

| Skill | Owner | Covers |
| --- | --- | --- |
| `skills/uob-mds-standards/` | Game design (Sze) | Activities, Mission Check as the save point, progress bar, dialogue, camera, shared world, teacher clips, project structure |
| `skills/uob-mds-3d-environment/` | 3D team | 3D art direction: low-poly planet style, palettes, light, sky, a sandbox page and the main planet prototype |
| `skills/uob-mds-bunny/` | To be confirmed | Bunny, the mascot: 3D model, animations, face controls and how they map to dialogue moods |

## Install

This repository is public: anyone can install it. You need Git installed (git-scm.com). To change it, ask the owner to add you as a collaborator.

**Claude desktop app (Code tab).** Its `/plugin` panel only offers uploads and connectors, so ask Claude to do it. Paste this into a Code chat:

> Install the Claude Code plugin from the GitHub marketplace coconokoko/uob-mds (plugin uob-mds@uob-mds) using the claude CLI, and set "autoUpdate": true on the uob-mds entry under extraKnownMarketplaces in my ~/.claude/settings.json.

Then fully quit and reopen the app.

**Terminal (Claude Code CLI).**

```
claude plugin marketplace add coconokoko/uob-mds
claude plugin install uob-mds@uob-mds
```

In the CLI's own chat, `/plugin` → **Marketplaces → uob-mds** → **Enable auto-update** turns on auto-update.

With auto-update on, new versions download each time Claude Code starts; restart after an update to load it. To update by hand: `claude plugin marketplace update uob-mds`.

## Contributing

Only the owner (coconokoko) merges into `main`. `main` is what auto-updates to everyone.

1. Make a branch, for example `ui-style`. Never push to `main`.
2. Work only in your team's skill folder. For a new area, create `skills/uob-mds-<area>/SKILL.md` with `name` and `description` frontmatter.
3. Keep `SKILL.md` short; put long detail in `references/*.md` next to it and link it.
4. Raise `version` in `.claude-plugin/plugin.json`, add a `CHANGELOG.md` entry (date, what changed, why) and add your skill to the table above, in the same branch. Without a version bump, installed copies won't update.
5. Open a pull request into `main` and tell the owner.
