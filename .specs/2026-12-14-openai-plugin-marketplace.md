# Add an OpenAI plugin marketplace for SubmitlyAI skills

Status: Approved

Owner: Dilwoar Hussain

Date: 2026-12-14

## What

Make this repo an OpenAI plugin marketplace, so a person can add `https://github.com/submitlyai/submitlyai-skills` in
ChatGPT (personal **Plugins → Add plugin marketplace**, or a workspace admin **Import marketplace**) or in the Codex CLI,
then install one plugin, **SubmitlyAI**, that holds every skill in `skills/` (today only `rfp-analysis`).

The scope is two manifest files, an icon, a CI check and README install steps. The skills themselves do not change.

## Why

- Today a ChatGPT user can only use the skill by pasting `references/chat-prompt.md` into instructions or by uploading
  the zip by hand. Both lose the skill's structure and do not update.
- A marketplace gives ChatGPT and Codex users a one-time install that stays in sync with `main` ("Sync now" /
  `codex plugin marketplace upgrade`), and a workspace admin can roll it out to a whole team.
- New skills added to `skills/` reach ChatGPT users with no extra work.
- Without it, ChatGPT stays the one main agent with no proper install path in the README.

## Background

- Earlier plan: [.specs/2026-12-13-rfp-analysis-skill.md](2026-12-13-rfp-analysis-skill.md). It set the
  `skills/<name>/SKILL.md` layout that `npx skills add`, the release zip and CI depend on.
- Codex/ChatGPT plugin format (from working public examples, since the official spec page was not reachable):
  - Marketplace: `.agents/plugins/marketplace.json` with `name`, `interface.displayName` and a `plugins` array. Each
    entry has `name`, `source: { "source": "local", "path": "./..." }`, `policy: { "installation": "AVAILABLE",
    "authentication": "ON_INSTALL" }` and `category`. Example:
    [we-are-move/chatgpt-skills-for-ta](https://github.com/we-are-move/chatgpt-skills-for-ta).
  - Plugin: `<plugin-root>/.codex-plugin/plugin.json` with `name`, `version`, `description`, `author`, `homepage`,
    `repository`, `keywords`, `skills` (path relative to the plugin root, e.g. `"./skills/"`) and an `interface` block
    (`displayName`, `shortDescription`, `longDescription`, `developerName`, `category`, `capabilities`, `websiteURL`,
    `brandColor`, `composerIcon`, `logo`, `defaultPrompt`).
  - Docs: [OpenAI – importing and syncing plugin marketplaces from GitHub](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github),
    [Build plugins](https://developers.openai.com/plugins/build/plugins),
    [Codex marketplace overview](https://codex.danielvaughan.com/2026/04/11/codex-marketplace-plugin-distribution/).
- GitHub marketplaces are only available on eligible accounts/workspaces; they do not publish to the public ChatGPT
  plugin directory.

## Out of scope

- Listing in the public ChatGPT plugin directory (needs OpenAI review).
- MCP servers or app connectors in the plugin.
- A Claude Code marketplace (`.claude-plugin/marketplace.json`). Easy to add later with the same layout.
- Any change to the skill content, the release zip or `npx skills add`.

## Requirements

### Requirement: Marketplace manifest

The repo SHALL have a valid `.agents/plugins/marketplace.json` named `submitlyai-skills` that lists exactly one plugin,
`submitlyai`, with a local source, `AVAILABLE` installation policy and a category.

#### Scenario: ChatGPT adds the marketplace

- GIVEN a ChatGPT user with plugin marketplaces enabled
- WHEN they add `https://github.com/submitlyai/submitlyai-skills` as a plugin marketplace with no ref or path
- THEN ChatGPT lists the **SubmitlyAI** plugin, ready to install

#### Scenario: Codex CLI adds the marketplace

- GIVEN the Codex CLI is installed
- WHEN the user runs `codex plugin marketplace add submitlyai/submitlyai-skills`
- THEN `codex plugin add submitlyai@submitlyai-skills` installs the plugin

### Requirement: Plugin manifest exposes every skill

The repo SHALL have `.codex-plugin/plugin.json` whose `skills` path resolves to `skills/`, so every
`skills/<name>/SKILL.md` is part of the plugin with no copy or symlink.

#### Scenario: Skill is available after install

- GIVEN the SubmitlyAI plugin is installed in ChatGPT
- WHEN the user starts a chat and asks "Analyse this RFP" with a PDF attached
- THEN the `rfp-analysis` skill runs and gives `<name>-summary.md` and `<name>-plan.csv`

#### Scenario: New skill is picked up

- GIVEN a new folder `skills/<new>/SKILL.md` is merged to `main`
- WHEN the marketplace is synced
- THEN the plugin shows the new skill with no manifest change

### Requirement: Manifests stay valid in CI

CI MUST fail when either manifest is not valid JSON, when the marketplace plugin entry does not match `plugin.json`'s
`name`, when a source or skills path does not exist, or when a referenced icon is missing.

#### Scenario: Broken manifest

- GIVEN a pull request that changes `plugin.json` `skills` to `./skill/`
- WHEN the "Check skills" workflow runs
- THEN it fails with an error that names the missing path

### Requirement: README install steps

The README SHALL describe how to add the marketplace in ChatGPT (personal and workspace admin) and the Codex CLI, and
how to update it.

#### Scenario: User follows the README

- GIVEN a ChatGPT user reads the "ChatGPT" install section
- WHEN they follow the steps
- THEN they have the plugin installed without downloading or pasting anything

## Design

**Approach: the repo root is the plugin root.** `marketplace.json` points its one plugin at `"path": "./"`, and
`.codex-plugin/plugin.json` at the root says `"skills": "./skills/"`. The skills stay where they are.

Key decisions:

- **Root as plugin, not `plugins/submitlyai/`.** The examples put plugins under `plugins/<name>/` with skills inside.
  Moving `skills/` there would break the README links, the release zip paths, the CI loop and the
  `npx skills add ... --skill rfp-analysis` install that people already use. A symlink `plugins/submitlyai/skills ->
  ../../skills` was rejected because GitHub imports may not follow symlinks.
  **Risk:** ChatGPT may reject `"path": "./"`. Fallback (task 4.2): move to `plugins/submitlyai/skills/` and update the
  release workflow, CI loop and README paths in the same PR.
- **One plugin, all skills.** One "SubmitlyAI" plugin is simpler to install and brand than one plugin per skill. Split
  later if skills become unrelated.
- **Versioning.** `plugin.json` gets its own `version` (start `1.0.0`), bumped on each GitHub release. Skill versions
  stay in each `SKILL.md` `metadata.version`.
- **Interface text.** `displayName` "SubmitlyAI", `developerName` "SubmitlyAI", `category` "Productivity",
  `capabilities` `["Read", "Write"]`, `websiteURL` https://submitlyai.com, `brandColor` `#124e4a`,
  `defaultPrompt`: "Analyse this RFP and plan the response.", "Summarise the key dates and requirements in this tender.",
  "Analyse this RFP and plan a capability statement."
- **CI check** as a new step in `.github/workflows/check.yml`, using `jq` (preinstalled on ubuntu-latest). No new
  dependencies.

Files affected:

| File | Change |
|------|--------|
| `.agents/plugins/marketplace.json` | New |
| `.codex-plugin/plugin.json` | New |
| `assets/icon.svg` | New, simple SubmitlyAI mark (or the real logo if provided) |
| `.github/workflows/check.yml` | New "Plugin manifests are valid" step |
| `README.md` | ChatGPT/Codex marketplace install section, repo layout, releasing note |

The release zip is unaffected: it only zips `skills/*`.

## Diagrams

### Repo layout after the change

How the marketplace resolves to the existing skills folder. New files are marked NEW.

```mermaid
flowchart LR
  M[".agents/plugins/marketplace.json<br/>NEW"] -- "source.path ./" --> P[".codex-plugin/plugin.json<br/>NEW"]
  P -- "skills ./skills/" --> S["skills/"]
  S --> R["rfp-analysis/SKILL.md<br/>(unchanged)"]
  P -- "logo, composerIcon" --> I["assets/icon.svg<br/>NEW"]
```

### Install flow

What happens when a user adds the marketplace in ChatGPT.

```mermaid
sequenceDiagram
  actor U as User
  participant C as ChatGPT
  participant G as GitHub repo
  U->>C: Plugins → Add plugin marketplace (repo URL)
  C->>G: Read .agents/plugins/marketplace.json
  C->>G: Read ./.codex-plugin/plugin.json and skills/
  C-->>U: Show SubmitlyAI plugin
  U->>C: Install, then "Analyse this RFP"
  C-->>U: summary.md + plan.csv
```

## Tasks

### 1. Manifests

- [x] 1.1 Add `.agents/plugins/marketplace.json` (name `submitlyai-skills`, one plugin `submitlyai`, `path` `./`)
- [x] 1.2 Add `.codex-plugin/plugin.json` with `skills: "./skills/"`, metadata and `interface` block
- [x] 1.3 Add `assets/icon.svg`

### 2. CI

- [x] 2.1 Add a "Plugin manifests are valid" step to `.github/workflows/check.yml`: `jq` parses both files; marketplace
  plugin `name` equals `plugin.json` `name`; `source.path`, `skills` and icon paths exist; at least one `SKILL.md` under
  the skills path

### 3. Docs

- [x] 3.1 README: replace the ChatGPT section lead with marketplace steps (personal, workspace admin, Codex CLI, updating);
  keep the paste-the-prompt option for accounts without marketplaces
- [x] 3.2 README: add the new files to "Repo layout" and "bump `plugin.json` version" to "Releasing"

### 4. Prove it

- [ ] 4.1 Push to a branch and import the repo at that ref in ChatGPT; install and run the skill on the sample RFP
- [ ] 4.2 Only if 4.1 rejects `path: "./"`: move skills to `plugins/submitlyai/skills/`, update paths in the release
  workflow, CI and README, and repeat 4.1
- [ ] 4.3 Tick tasks, set Status to Done

## Verification

- Marketplace manifest and plugin manifest (local):

  ```bash
  jq -e '.plugins[0].name == "submitlyai" and .plugins[0].source.path == "./"' .agents/plugins/marketplace.json
  ```

  ```bash
  jq -e '.name == "submitlyai" and .skills == "./skills/"' .codex-plugin/plugin.json && ls skills/*/SKILL.md
  ```

- CI requirement: the "Check skills" workflow passes on the branch; a throwaway commit setting `"skills": "./skill/"`
  makes it fail with the path named (then revert).
- ChatGPT scenario (manual, task 4.1): **Plugins → Personal → Add plugin marketplace**, source
  `https://github.com/submitlyai/submitlyai-skills`, Git ref = the branch. SubmitlyAI appears; install; new chat with
  `skills/rfp-analysis/tests/fixtures/sample-rfp.md` attached and "Analyse this RFP"; two files come back.
- Codex scenario (manual, needs the Codex CLI, not installed on this machine):

  ```bash
  codex plugin marketplace add submitlyai/submitlyai-skills --ref <branch>
  ```

  ```bash
  codex plugin add submitlyai@submitlyai-skills
  ```

- New-skill scenario: covered by design (`skills` is a folder path); check by syncing after the next skill lands.
- README requirement: read the rendered section on GitHub and follow it once (same as the ChatGPT step).
- Existing installs unaffected: `npx -y skills add ./ --list` still lists `rfp-analysis`.

## Open questions

- Resolved: brand colour `#124e4a`; icon is an SVG drawn from the Submitly mark (swap in the official SVG when there
  is one).
- Can task 4.1 (import a branch into ChatGPT) be run on an account or workspace with plugin marketplaces enabled?
