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

Then in Claude Code:

```
/plugin marketplace add coconokoko/uob-mds
/plugin install uob-mds@uob-mds
```

Turn on auto-update once, so new versions arrive by themselves each time Claude Code starts: run `/plugin`, open **Marketplaces → uob-mds**, and choose **Enable auto-update**. Restart Claude Code after an update to load it.

To update by hand instead:

```
/plugin marketplace update uob-mds
```

## Contributing

1. Work only in your team's skill folder. To add a new area, create `skills/<new-skill>/SKILL.md` with `name` and `description` frontmatter.
2. Keep `SKILL.md` short; put long detail in `references/*.md` next to it and link it.
3. Raise `version` in `.claude-plugin/plugin.json` and add a `CHANGELOG.md` entry (date, what changed, why) in the same commit. Without a version bump, installed copies won't update.
