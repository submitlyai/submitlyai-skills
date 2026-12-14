# SubmitlyAI Skills

Open [Agent Skills](https://agentskills.io/) for working with RFPs, tenders and bids. Each skill is a plain folder
with a `SKILL.md` file, so it works in **Claude Code, Claude.ai, OpenAI Codex, Cursor, GitHub Copilot, Gemini CLI,
OpenCode, Windsurf** and the other agents that support the standard.

[![Download rfp-analysis.zip](https://img.shields.io/badge/Download-rfp--analysis.zip-2ea44f?style=for-the-badge&logo=github)](https://github.com/submitlyai/submitlyai-skills/releases/latest/download/rfp-analysis.zip)
[![Agent Skills compatible](https://img.shields.io/badge/Agent_Skills-compatible-blue?style=for-the-badge)](https://agentskills.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey?style=for-the-badge)](LICENSE)

**Install in any agent with one command:**

```bash
npx skills add submitlyai/submitlyai-skills --skill rfp-analysis
```

## Skills

| Skill | What it does |
|-------|--------------|
| [`rfp-analysis`](skills/rfp-analysis/SKILL.md) | Reads an RFP (PDF, DOCX, Markdown or text) and produces two files: a Markdown **summary** of it and a CSV **plan** for writing the response. Works with or without code execution. |

### rfp-analysis

Give your agent an RFP and ask it to analyse it:

> Analyse `./rfps/city-website.pdf`

It produces two files. In a coding agent they are saved next to the RFP:

- **`city-website-summary.md`**: a short overview, then sections on scope, key dates, budget, mandatory
  requirements, evaluation criteria and submission rules, ending with **Key Takeaways**. Dates, figures and names are
  copied exactly from the RFP.
- **`city-website-plan.csv`**: a plan for the response document that opens in any spreadsheet. Each row is one plan
  item under one of six headings: Document Overview, Key Sections, Content Sources, Formatting Guidelines, Key Points to
  Address and Quality Checklist.

  | id | category | item | details | source | priority |
  |----|----------|------|---------|--------|----------|
  | 4 | Formatting Guidelines | Page limit | 10 pages, 11pt Arial, single PDF | Section 6.1 | High |
  | 5 | Key Points to Address | Evaluation criteria | Technical 40%, price 30%, experience 20%, social value 10% | Section 7 | High |

The plan is for a proposal response by default. To plan something else, say so:

> Analyse this RFP and plan a capability statement

Existing results are never overwritten: a second run writes `-2` files.

#### Chat mode (no code execution needed)

The skill also runs in a normal chat, such as Claude.ai with code execution turned off. It does not need to run any
code. It creates the same two files, `<rfp-name>-summary.md` and `<rfp-name>-plan.csv`, with the chat app's own
document feature (artifacts in Claude.ai, canvas in ChatGPT), so you can download them. If an app has no document
feature, the reply holds the two files as copyable blocks, each labelled with its file name. The reply itself is a
short note with the deadline, pass/fail requirements and evaluation weightings.

## Install

Pick the option for your tool. All of them install the same folder, `skills/rfp-analysis/`.

### Option 1: Any agent, one command (recommended)

Needs [Node.js](https://nodejs.org/) 22.20 or later. The [`skills`](https://github.com/vercel-labs/skills) CLI finds
the agents you have and installs the skill in the right place for each.

```bash
npx skills add submitlyai/submitlyai-skills --skill rfp-analysis
```

Useful variants:

```bash
# Install for your user (all projects), not only this project
npx skills add submitlyai/submitlyai-skills --skill rfp-analysis -g
```

```bash
# Install for specific agents only, without prompts
npx skills add submitlyai/submitlyai-skills --skill rfp-analysis -a claude-code -a codex -a cursor -y
```

```bash
# Try it once without installing
npx skills use submitlyai/submitlyai-skills@rfp-analysis
```

With the GitHub CLI (preview feature), you can use `gh skill install submitlyai/submitlyai-skills` instead.

### Option 2: Download the zip

Click **[Download rfp-analysis.zip](https://github.com/submitlyai/submitlyai-skills/releases/latest/download/rfp-analysis.zip)**.
The zip holds one folder, `rfp-analysis/`, with `SKILL.md` inside. Upload it to a web app (see Claude.ai below), or
unzip it into your agent's skills folder from the table in Option 3.

### Option 3: Copy the folder by hand

Copy `skills/rfp-analysis/` into one of these folders. Use the project folder to share the skill with everyone who
works on that repo, or the user folder to have it in every project.

| Agent | Project folder | User folder | Docs |
|-------|----------------|-------------|------|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| OpenAI Codex | `.agents/skills/` | `~/.agents/skills/` | [Skills](https://developers.openai.com/codex/skills) |
| Cursor | `.agents/skills/` | `~/.cursor/skills/` | [Skills](https://cursor.com/docs/context/skills) |
| GitHub Copilot | `.agents/skills/` | `~/.copilot/skills/` | [Agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Gemini CLI | `.agents/skills/` | `~/.gemini/skills/` | [Skills](https://geminicli.com/docs/cli/skills/) |
| OpenCode | `.agents/skills/` | `~/.config/opencode/skills/` | [Skills](https://opencode.ai/docs/skills) |
| Windsurf | `.windsurf/skills/` | `~/.codeium/windsurf/skills/` | — |

Paths come from the [`skills` CLI agent list](https://github.com/vercel-labs/skills/blob/main/docs/agents.md). If an
agent changes its folder, its own docs win.

For example, for Codex in the current project:

```bash
git clone https://github.com/submitlyai/submitlyai-skills.git /tmp/submitlyai-skills
mkdir -p .agents/skills && cp -R /tmp/submitlyai-skills/skills/rfp-analysis .agents/skills/
```

Restart the agent or open a new session so it picks up the skill.

### Claude.ai (web and desktop app)

1. Download the zip (Option 2).
2. In Claude, open **Settings → Capabilities → Skills** and choose **Upload skill**.
3. Select `rfp-analysis.zip`, then turn the skill on.

Code execution is optional. Either way you get `<rfp-name>-summary.md` and `<rfp-name>-plan.csv` to download: with
it on, the skill's scripts make and check the files; with it off, Claude creates them as artifacts.

### ChatGPT and Codex (plugin marketplace)

This repo is an OpenAI plugin marketplace. Add it once and install the **SubmitlyAI** plugin, which holds every skill
in `skills/`. Plugin marketplaces from GitHub are not on every ChatGPT plan; if you do not see the option, use the
paste-in prompt below.

**ChatGPT, for yourself:**

1. Open **Plugins → Personal → Add plugin marketplace**.
2. Paste `https://github.com/submitlyai/submitlyai-skills` into **Source**. Leave **Git ref** and **Sparse paths**
   blank, then choose **Add marketplace**.
3. Back in **Plugins → Personal**, open **SubmitlyAI** and choose **Install**.
4. Start a new chat, attach an RFP and ask "Analyse this RFP and plan the response."

**ChatGPT workspace (admins):** open **Admin → Plugins → Add → Import marketplace**, enter
`https://github.com/submitlyai/submitlyai-skills` as the source with **Path** empty, import it and make SubmitlyAI
available to your users. Use **Sync now** on the source to pick up new versions. See OpenAI's guide,
[Importing and syncing plugin marketplaces from GitHub](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github).

**Codex CLI:**

```bash
codex plugin marketplace add submitlyai/submitlyai-skills
```

```bash
codex plugin add submitlyai@submitlyai-skills
```

To update later:

```bash
codex plugin marketplace upgrade submitlyai-skills
```

### ChatGPT without plugins, the OpenAI API and other tools without skills

**One paste, both files:** copy the text from
[`references/chat-prompt.md`](skills/rfp-analysis/references/chat-prompt.md) into the system prompt, custom
instructions (for example a ChatGPT project or custom GPT) or the first message. Then attach or paste the RFP. The
tool creates the same two files as the skill, as canvas documents where it can, or as two copyable blocks labelled
with their file names. No code execution is needed. Add a line such as
"Document type: capability statement" to plan a different document.

**Two steps, more control:** use the two original prompts one after the other.

1. **Summary**: use [`references/summary-prompt.md`](skills/rfp-analysis/references/summary-prompt.md) as the system
   prompt (or paste it first), then give it the RFP text. Save the answer as `<rfp-name>-summary.md`.
2. **Plan**: use [`references/plan-prompt.md`](skills/rfp-analysis/references/plan-prompt.md) as the system prompt,
   then give it the summary from step 1 and the document type (for example "Proposal response to the RFP"). Save the
   answer as `<rfp-name>-plan.csv`.

To check the results, run the validator from a clone of this repo:

```bash
python3 skills/rfp-analysis/scripts/validate_outputs.py my-rfp-summary.md my-rfp-plan.csv
```

## Requirements

- None for chat mode.
- File mode: Python 3 (standard library only) for the helper scripts.
- For PDFs, either `pdftotext` from poppler (`brew install poppler` or `apt install poppler-utils`) or the `pypdf`
  package (`python3 -m pip install pypdf`). DOCX, Markdown and text need nothing extra.
- Scanned, image-only PDFs need OCR first, for example `ocrmypdf in.pdf out.pdf`.

## Repo layout

```text
skills/
  rfp-analysis/
    SKILL.md                     # instructions the agent follows
    references/
      summary-prompt.md          # the summary prompt
      plan-prompt.md             # the planning prompt + CSV rules
      chat-prompt.md             # both prompts in one, for chat tools
    scripts/
      extract_text.py            # PDF / DOCX / MD / TXT to text
      output_paths.py            # picks output file names, never overwrites
      validate_outputs.py        # checks the summary and CSV structure
    tests/fixtures/sample-rfp.md # a fictional RFP for testing
.agents/plugins/marketplace.json # OpenAI plugin marketplace (ChatGPT, Codex)
.codex-plugin/plugin.json        # the SubmitlyAI plugin: the repo root, skills from skills/
assets/icon.svg                  # plugin icon
.github/workflows/check.yml      # checks every skill and the plugin manifests
.github/workflows/release.yml    # builds one zip per skill on each release
.specs/                          # design plans
```

To add a skill, create `skills/<skill-name>/SKILL.md` following the
[Agent Skills specification](https://agentskills.io/). The `name` in its frontmatter must match the folder name. The
release workflow zips every folder in `skills/` that has a `SKILL.md`, and the SubmitlyAI plugin picks it up with no
manifest change.

## Releasing

Publish a GitHub release (for example `v1.0.0`). The
[release workflow](.github/workflows/release.yml) builds `rfp-analysis.zip` (without `tests/`) and attaches it to the
release, which makes the download button work. Bump `version` in
[`.codex-plugin/plugin.json`](.codex-plugin/plugin.json) in the same release so ChatGPT and Codex show the new version.

## License

[MIT](LICENSE)
