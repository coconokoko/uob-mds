# uob-mds

A Claude Code plugin that keeps 3D educational web games consistent across modules, submodules and teams. Built from the *My Digital Space* learning game for students aged 10 to 16.

Each team owns one skill inside this plugin:

| Skill | Owner | Covers |
| --- | --- | --- |
| `skills/uob-mds-standards/` | Game design (Sze) | Activities, Mission Check as the save point, progress bar, dialogue, camera, shared world, teacher clips, project structure |
| `skills/uob-mds-ui/` | UI team | UI visual style (placeholder) |
| `skills/uob-mds-3d-environment/` | 3D team | 3D art direction and environment modelling (placeholder) |

## Install

This repository is private. Ask the owner to add you as a collaborator, and make sure Git on your machine can reach GitHub (for example `gh auth login`, or Git Credential Manager signs you in on the first clone).

You also need Git installed (git-scm.com).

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

1. Work only in your team's skill folder. To add a new area, create `skills/<new-skill>/SKILL.md` with `name` and `description` frontmatter.
2. Keep `SKILL.md` short; put long detail in `references/*.md` next to it and link it.
3. Raise `version` in `.claude-plugin/plugin.json` and add a `CHANGELOG.md` entry (date, what changed, why) in the same commit. Without a version bump, installed copies won't update.
