# Add an RFP Analysis skill

Status: Approved

Owner: Dilwoar Hussain

Date: 2026-12-13

## What

Add an agent skill, `rfp-analysis`, that takes one RFP document (PDF, DOCX, Markdown or plain text) and writes two files:

1. `<rfp-name>-summary.md`: a concise, scannable Markdown summary of the RFP, written to the summary prompt rules.
2. `<rfp-name>-plan.csv`: a plan for how to write the response document, built from the summary and written to the
   planning prompt rules, with one row per plan item.

The skill follows the open [Agent Skills](https://agentskills.io/) format, so it is not tied to Claude: the same
folder installs in Claude Code, Claude.ai, OpenAI Codex, Cursor, GitHub Copilot, OpenCode and the other agents that read
`SKILL.md`. For tools with no skill support (for example a plain ChatGPT chat or an API call), the two prompts can be used
on their own as system prompts.

The skill is the first thing in this repo, so it also sets the repo layout for later skills. The README explains how to
install the skill in each main agent, with a one-command install and download buttons.

## Why

Reading an RFP and planning the response by hand takes hours, and key dates, mandatory requirements and evaluation
criteria are easy to miss. The two prompts already exist (see Background), but today someone has to paste them by hand
and copy the output into files. A skill makes the process one step and gives the same output shape every time.
A CSV plan can go straight into a spreadsheet or tracker and be assigned row by row, which a Markdown plan cannot.

## Background

- The user supplied the two source prompts in the request on 2026-12-13:
  - **Summary prompt**: overview of 2-3 sentences, `##`/`###` headings, bullet points, key data, dates, names and
    figures highlighted, **bold** for critical points, a "Key Takeaways" section at the end, factual accuracy, and only
    the summary in the output (no preamble, no code fences).
  - **Planning prompt**: from the project summary and the document requirements, produce a plan that covers
    1. Document Overview, 2. Key Sections, 3. Content Sources, 4. Formatting Guidelines, 5. Key Points to Address,
    6. Quality Checklist. It must be specific to the document type, and contain only the plan.
- The user asked that the plan be a CSV, not Markdown.
- The repo (`submitlyai-skills`) is empty, with no commits yet.
- The user asked on 2026-12-13 that the skill be generic, not Claude-only, and that the README include install
  instructions and, if possible, a one-click install button.
- Skill format: the [Agent Skills open standard](https://agentskills.io/). A skill is a folder with a `SKILL.md` file
  (YAML frontmatter with `name` and `description`, then Markdown instructions) plus optional `references/` and
  `scripts/`. Anthropic released it as an open standard and other agents adopted it. Hooks and some other features are
  not supported everywhere, so this skill uses none of them.
- Install tooling:
  - [`vercel-labs/skills`](https://github.com/vercel-labs/skills) CLI: `npx skills add <owner>/<repo>` installs a
    skill from GitHub into every agent it finds (Claude Code, Codex, Cursor, OpenCode and many more). `-g` installs for
    the user, `-a <agent>` picks the agent, `-y` skips prompts.
  - GitHub CLI `gh skill install <owner>/<repo>` (preview).
  - Claude.ai and other web apps take an uploaded skill `.zip`.

## Out of scope

- Writing the RFP response document itself. The skill stops at the summary and the plan.
- Analysis of more than one RFP at a time, and comparing RFPs.
- OCR of scanned image-only PDFs (the skill reports that it found no text and stops).
- Bid / no-bid scoring and pricing.
- Per-agent plugin manifests or marketplace listings (for example a Claude Code plugin or a Cursor marketplace entry).
  The standard skill folder plus `npx skills` covers these agents without them.
- A custom GPT or other hosted app. The README tells ChatGPT users how to use the prompts, but we do not publish a GPT.

## Requirements

### Requirement: Agent-neutral skill

The skill SHALL follow the Agent Skills standard and MUST NOT depend on any one vendor's tools or features. `SKILL.md`
MUST use only standard frontmatter fields (`name`, `description`, and optionally `license`, `compatibility`,
`metadata`), MUST describe steps in plain terms ("read the file", "run this script") instead of naming vendor tools, and
MUST NOT require another skill to be installed. Its scripts MUST run with Python 3 and its standard library only.

#### Scenario: Standard format

- GIVEN the skill folder
- WHEN `SKILL.md` is checked against the Agent Skills spec (`npx skills add ./ --list`, or the spec's validator if one
  is available)
- THEN it is accepted, `name` matches the folder name `rfp-analysis`, and no non-standard fields are present

#### Scenario: Works in a non-Claude agent

- GIVEN the skill is installed in OpenAI Codex (or another non-Claude agent)
- WHEN the user asks it to analyse the sample RFP
- THEN the agent finds the skill and writes both output files, which pass the validator

#### Scenario: No vendor names in the instructions

- GIVEN `SKILL.md`
- WHEN it is searched for vendor tool names (`Read tool`, `Bash tool`, `Claude`, `computer use`)
- THEN there are no matches

### Requirement: Install instructions

The README SHALL explain how to install the skill in: any agent through `npx skills add`, Claude Code, Claude.ai,
OpenAI Codex, Cursor, GitHub Copilot, and by hand (copy the folder). It MUST give ChatGPT and API users a way to use the
prompts without skill support. It MUST have one-click elements: a copyable one-line install command, and a badge button
that downloads a ready-to-upload `rfp-analysis.zip` from the latest GitHub release.

#### Scenario: One-command install

- GIVEN a user with Node.js and at least one supported agent
- WHEN they run the README's `npx skills add <owner>/submitlyai-skills --skill rfp-analysis` command
- THEN the skill is installed for each agent they pick

#### Scenario: Download button

- GIVEN a published GitHub release
- WHEN a user clicks the README's "Download skill (.zip)" badge
- THEN the browser downloads `rfp-analysis.zip`, whose top folder is `rfp-analysis/` with `SKILL.md` inside, ready to
  upload to Claude.ai or unzip into an agent's skills folder

#### Scenario: Zip built on release

- GIVEN a maintainer publishes a GitHub release
- WHEN the release workflow runs
- THEN `rfp-analysis.zip` is attached to the release

### Requirement: Chat mode

Added 2026-12-14 at the user's request. The skill SHALL work without code execution or file access. When it cannot
run commands or write files, or the user asks for the results in the chat, it MUST return both outputs in its reply:
the summary as normal Markdown, then `---`, a `## Response Plan (CSV)` heading, a one-line save hint and the plan in a
single `csv` code block, with no other text before or after. It MUST check both outputs against the same rules the
validator checks before replying. A single-paste prompt (`references/chat-prompt.md`) SHALL give the same reply in
chat tools with no skill support.

#### Scenario: Claude.ai with code execution off

- GIVEN the skill is uploaded to Claude.ai and code execution is off
- WHEN the user attaches the sample RFP and asks to analyse it
- THEN the reply holds the summary and the CSV plan in the chat layout, and no files are expected

#### Scenario: Chat output passes the validator

- GIVEN a chat-mode reply
- WHEN the summary part is saved as `.md` and the `csv` block as `.csv`
- THEN `validate_outputs.py` passes on both

#### Scenario: Unreadable file in chat mode

- GIVEN an image-only PDF and no code execution
- WHEN the user asks to analyse it
- THEN the skill asks for the text to be pasted and does not guess

### Requirement: Same files in chat mode

Added 2026-12-14 at the user's request. In chat mode the skill SHALL produce the same two files as file mode,
`<rfp-name>-summary.md` and `<rfp-name>-plan.csv`, without running code. It MUST create them as two separate
downloadable documents with the app's own document feature (for example artifacts or canvas), titled with the file
names and holding exactly the file content. If the app has no document feature, it MUST put each file in the reply as
one fenced block labelled with its file name. The reply MUST NOT repeat the file contents. This replaces the single
reply layout in "Chat mode" above.

#### Scenario: App with documents

- GIVEN a chat app that can create downloadable documents and has no code execution
- WHEN the user asks to analyse the sample RFP
- THEN two documents named `sample-rfp-summary.md` and `sample-rfp-plan.csv` are created, and both pass the validator
  when downloaded

#### Scenario: App without documents

- GIVEN a chat app that cannot create documents
- WHEN the user asks to analyse the sample RFP
- THEN the reply has a `markdown` block labelled `sample-rfp-summary.md` and a `csv` block labelled
  `sample-rfp-plan.csv`, and their contents pass the validator

### Requirement: Accept an RFP document

The skill SHALL accept one RFP file in PDF, DOCX, Markdown or plain-text format and extract its text before analysis.
If no text can be extracted, it MUST stop and tell the user why, and MUST NOT write either output file.

#### Scenario: PDF input

- GIVEN a text-based PDF RFP at `./rfps/city-website.pdf`
- WHEN the user asks Claude to analyse that RFP
- THEN the skill extracts the text and goes on to write both outputs

#### Scenario: Scanned PDF with no text

- GIVEN a PDF that contains only page images
- WHEN the user asks Claude to analyse it
- THEN the skill says no text was found, suggests OCR, and writes no files

### Requirement: Markdown summary

The skill SHALL write `<rfp-name>-summary.md` that follows every rule of the summary prompt: it starts with a 2-3
sentence overview, uses `##`/`###` headings and bullet points, puts critical points in **bold**, includes the RFP's key
dates, names and figures, and ends with a `## Key Takeaways` section. The file MUST contain only the summary: no
preamble such as "Here is a summary", and no wrapping code fence. Every date, figure and name in it MUST appear in the
source RFP.

#### Scenario: Summary structure

- GIVEN the sample RFP fixture
- WHEN the skill runs
- THEN `sample-rfp-summary.md` begins with an overview paragraph, has `##` headings, and its last `##` heading is
  `Key Takeaways`

#### Scenario: No preamble or fence

- GIVEN the skill has written a summary
- WHEN the first line of the file is read
- THEN it is neither a conversational line ("Here is", "Of course", "Sure") nor a ```` ``` ```` fence

#### Scenario: Facts preserved

- GIVEN the sample RFP has a submission deadline of 2027-02-15 and a budget cap of $250,000
- WHEN the skill writes the summary
- THEN both values appear in it exactly as in the RFP

### Requirement: CSV response plan

The skill SHALL write `<rfp-name>-plan.csv`, a valid RFC 4180 CSV with the header
`id,category,item,details,source,priority`. The `category` column MUST use only these six values, and each MUST appear
at least once: `Document Overview`, `Key Sections`, `Content Sources`, `Formatting Guidelines`, `Key Points to Address`,
`Quality Checklist`. The plan MUST be built from the summary and be specific to the target document type, and the file
MUST contain only the header and the data rows.

#### Scenario: Valid CSV with all categories

- GIVEN the skill has run on the sample RFP
- WHEN `sample-rfp-plan.csv` is parsed with Python's `csv` module
- THEN every row has 6 fields, the header matches, and all six categories are present

#### Scenario: Commas and quotes in text

- GIVEN a plan item whose details contain a comma and a double quote
- WHEN the CSV is written
- THEN the field is wrapped in double quotes, the inner quote is doubled, and the row still parses to 6 fields

#### Scenario: Plan uses the RFP

- GIVEN the sample RFP requires a 10-page limit and names its evaluation criteria
- WHEN the plan is written
- THEN a `Formatting Guidelines` row gives the 10-page limit and a `Key Points to Address` row covers the evaluation
  criteria, each with a `source` that points to the RFP section

### Requirement: Document type

The skill SHALL plan for a "Proposal response to the RFP" by default, and MUST use a different document type if the
user names one (for example "executive summary" or "capability statement").

#### Scenario: Custom document type

- GIVEN the user asks "analyse this RFP and plan a capability statement"
- WHEN the skill writes the plan
- THEN the `Document Overview` row names a capability statement and the `Key Sections` rows fit that document type

### Requirement: Output location

The skill SHALL write both files next to the input RFP, named from the RFP file name, unless the user gives another
folder. It MUST NOT overwrite existing files without asking; it adds a numeric suffix (`-2`) instead. At the end it
MUST tell the user the paths of both files.

#### Scenario: Existing outputs

- GIVEN `sample-rfp-summary.md` already exists next to the RFP
- WHEN the skill runs again
- THEN it writes `sample-rfp-summary-2.md` and `sample-rfp-plan-2.csv` and reports both paths

## Design

- Approach: one skill folder. `SKILL.md` holds the workflow: (1) extract text, (2) write the summary with the summary
  prompt, (3) write the plan with the planning prompt, using the summary as the "project summary" and the document type
  as the "document requirements", in CSV form, (4) check both files, (5) report the paths. The two prompts live
  word for word in `references/` so they are easy to edit and review apart from the workflow.
- Text extraction: use `pdftotext -layout` for PDF and `pandoc -t plain` for DOCX when they are installed; otherwise
  use Python (`pypdf`, `python-docx`) if installed. Markdown and text files are read as they are. If the agent can read
  PDF or DOCX files itself, it may do that instead. A helper, `scripts/extract_text.py`, wraps these choices so every
  agent runs the same command.
- Portability: `SKILL.md` stays within the Agent Skills spec (standard frontmatter only, progressive disclosure through
  `references/`, plain-language steps, relative paths from the skill folder). No hooks, slash commands, subagents or
  vendor tool names. It stays under about 500 lines so it loads well in agents with smaller context.
- Install and distribution:
  - Primary: `npx skills add <owner>/submitlyai-skills --skill rfp-analysis`, because one command covers Claude Code,
    Codex, Cursor, Copilot, OpenCode and the rest, and it puts the folder in the right place for each.
  - Download button: a shields.io badge linking to
    `https://github.com/<owner>/submitlyai-skills/releases/latest/download/rfp-analysis.zip`. A GitHub Actions workflow
    (`.github/workflows/release.yml`) zips `skills/rfp-analysis/` (without `tests/`) and attaches it to each release.
    This is the one-click path for Claude.ai uploads and for people without Node.js.
  - Manual: per-agent sections with the folder to copy into (project and user level), so people can install without
    any tool. The README links to each agent's own docs for the current path rather than relying only on our copy,
    because these paths change.
  - ChatGPT / API: point to `references/summary-prompt.md` and `references/plan-prompt.md` and explain the two-step use
    (summary first, then plan from the summary). This is a fallback, not a skill install.
  - Rejected: a true one-click "install in agent X" deep link. No agent offers a URL scheme that installs a skill today
    (Cursor and VS Code have install links for MCP servers only). A copy-paste command plus a download button is the
    closest that works everywhere.
  - Rejected: a separate plugin or package per agent. More files to keep in step, and `npx skills` already covers them.
- CSV shape: one row per plan item, with the six plan headings as the `category` value. This keeps every part of the
  planning prompt and still opens in a spreadsheet as a flat list that can be sorted, filtered and assigned.
  - Rejected: one row per response section with a column for each plan heading. "Document Overview" and "Quality
    Checklist" are not per-section, so cells would repeat or be empty.
  - Rejected: one column per heading in a single row. Unreadable, and cells get very long.
  - `priority` is `High`, `Medium` or `Low` (High for mandatory/pass-fail items). `source` is the RFP section or page
    the row comes from, or `Summary` when it is general.
- Validation: a small script, `scripts/validate_outputs.py`, checks the rules that a machine can check (CSV parses,
  header, 6 fields per row, all six categories, summary has no preamble or fence and ends with Key Takeaways). The skill
  runs it after writing and fixes the files if it fails. Python standard library only, so it needs no install.
- Risks and trade-offs: invented facts in the summary are the main risk. The skill tells Claude to copy dates and
  figures exactly and to write "Not stated in the RFP" rather than guess. The validator cannot check facts, so the
  verification includes a manual fact check against the fixture. Very long RFPs may not fit in context; the skill reads
  them in parts and summarises section by section.
- Files affected (all new):
  - `skills/rfp-analysis/SKILL.md`
  - `skills/rfp-analysis/references/summary-prompt.md`
  - `skills/rfp-analysis/references/plan-prompt.md` (the planning prompt plus the CSV format rules)
  - `skills/rfp-analysis/scripts/extract_text.py`
  - `skills/rfp-analysis/scripts/validate_outputs.py`
  - `skills/rfp-analysis/tests/fixtures/sample-rfp.md` (a short fictional RFP with known dates, budget, page limit and
    evaluation criteria)
  - `README.md` (what the skill does, install buttons and per-agent install steps, ChatGPT/API fallback, repo layout)
  - `.github/workflows/release.yml` (builds and attaches `rfp-analysis.zip` on release)
  - `LICENSE` (needed so others may install and reuse it; see Open questions)

## Diagrams

### Skill workflow

The flow from one RFP file to the two output files. All parts are new.

```mermaid
flowchart LR
  A[RFP file<br/>PDF / DOCX / MD / TXT] --> B[Extract text]
  B -->|no text| X[Stop and tell user]
  B --> C[Summary prompt]
  C --> D["&lt;name&gt;-summary.md"]
  D --> E[Planning prompt<br/>+ document type]
  E --> F["&lt;name&gt;-plan.csv"]
  D --> V[validate_outputs.py]
  F --> V
  V -->|fail| C
  V -->|pass| R[Report both paths]
```

### Install paths

How one skill folder reaches each kind of tool. All parts are new.

```mermaid
flowchart LR
  R[GitHub repo<br/>skills/rfp-analysis] --> N["npx skills add"]
  N --> A1[Claude Code]
  N --> A2[OpenAI Codex]
  N --> A3[Cursor / Copilot / OpenCode / ...]
  R --> W[release.yml] --> Z[rfp-analysis.zip<br/>Download button]
  Z --> A4[Claude.ai upload]
  Z --> A5[Unzip into any skills folder]
  R --> P[references/*.md prompts] --> A6[ChatGPT / API fallback]
```

### README install section

What the top of the README looks like.

```text
+--------------------------------------------------------------+
| SubmitlyAI Skills                                            |
| [ Download skill (.zip) ]  [ Agent Skills compatible ]       |
|                                                              |
| Install in any agent:                                        |
|   npx skills add <owner>/submitlyai-skills --skill rfp-analysis  [copy] |
|                                                              |
| > Claude Code   > Claude.ai   > OpenAI Codex   > Cursor      |
| > GitHub Copilot   > Manual install   > ChatGPT / API        |
+--------------------------------------------------------------+
```

### Example plan CSV

What the plan looks like when opened (shortened).

```text
id,category,item,details,source,priority
1,Document Overview,Purpose,"Proposal to redesign the city website, max 10 pages",Summary,High
2,Key Sections,Technical Approach,"Method, tools and hosting plan",RFP §4.2,High
3,Content Sources,Technical Approach,"Use scope items 1-6 and accessibility requirement",RFP §3,Medium
4,Formatting Guidelines,Page limit,"10 pages, 11pt font, PDF",RFP §6.1,High
5,Key Points to Address,Evaluation criteria,"Technical 40%, cost 30%, experience 30%",RFP §7,High
6,Quality Checklist,Deadline,"Submit by 2027-02-15 17:00 local time",RFP §2,High
```

## Tasks

### 1. Repo setup

- [x] 1.1 Add `LICENSE` (MIT).
- [x] 1.2 Add `.github/workflows/release.yml` that zips `skills/rfp-analysis/` (without `tests/`) as
  `rfp-analysis.zip` and attaches it to each GitHub release.

### 2. Prompts

- [x] 2.1 Add `references/summary-prompt.md` with the summary prompt word for word.
- [x] 2.2 Add `references/plan-prompt.md` with the planning prompt word for word, plus the CSV columns, allowed
  category values, priority values and quoting rules.

### 3. Skill

- [x] 3.1 Write `SKILL.md` frontmatter with standard fields only: `name: rfp-analysis`, `license`, and a description
  that triggers on "analyse/summarise this RFP", "RFP summary", "plan our RFP response", "tender", "request for
  proposal".
- [x] 3.2 Write `scripts/extract_text.py` and the extraction step, with the no-text stop. Use only agent-neutral
  wording.
- [x] 3.3 Write the summary step, with the fact-accuracy rules.
- [x] 3.4 Write the plan step, with the default and custom document type.
- [x] 3.5 Write the output step: file naming, no overwrite (`-2` suffix), report paths.

### 4. Validation

- [x] 4.1 Write `scripts/validate_outputs.py <summary.md> <plan.csv>` (standard library only, exit 1 with a list of
  failures).
- [x] 4.2 Add `tests/fixtures/sample-rfp.md` with a 2027-02-15 deadline, a $250,000 budget cap, a 10-page limit and
  named evaluation criteria.

### 5. README

- [x] 5.1 Write the intro: what the skill does, its two outputs, and an example.
- [x] 5.2 Add the badges: "Download skill (.zip)" (latest release asset) and "Agent Skills compatible" (links to
  agentskills.io).
- [x] 5.3 Add the one-line `npx skills add` install, with `-g` and `-a <agent>` variants and the `gh skill install`
  alternative.
- [x] 5.4 Add per-agent sections: Claude Code, Claude.ai (upload the zip), OpenAI Codex, Cursor, GitHub Copilot, and
  manual install, each with the folder path and a link to that agent's docs.
- [x] 5.5 Add the ChatGPT / API section: how to use the two prompts in order.
- [x] 5.6 Add usage examples ("Analyse ./rfp.pdf", "…and plan a capability statement") and the repo layout for future
  skills.

### 6. Try it

- [x] 6.1 Run the skill on the fixture and check the outputs (see Verification).
- [ ] 6.2 Run it with a custom document type ("capability statement").
- [x] 6.3 Run it a second time to check the `-2` suffix.
- [ ] 6.4 Install with `npx skills add ./` into Claude Code and Codex and run it in each. (2026-12-13: install into `.agents/skills/` and `.claude/skills/` checked; a run inside Codex is still to do, as Codex is not installed on this machine.)
- [x] 6.5 Build the zip locally with the workflow's command and check its layout.

### 7. Chat mode (added 2026-12-14)

- [x] 7.1 Split `SKILL.md` into file mode and chat mode, with the mode choice, the chat check list and reply layout.
- [x] 7.2 Add `references/chat-prompt.md`, both prompts in one for chat tools.
- [x] 7.3 Update the README: chat mode, Claude.ai without code execution, single-paste prompt for ChatGPT.
- [x] 7.4 Deliver the same two files in chat mode through the app's document feature, with labelled blocks as the
  fallback (2026-12-14).
- [ ] 7.5 Try it in Claude.ai with code execution off, and in ChatGPT with the chat prompt; download both files and
  run the validator on them.

## Verification

- Run the skill on `skills/rfp-analysis/tests/fixtures/sample-rfp.md`, then
  `python3 skills/rfp-analysis/scripts/validate_outputs.py skills/rfp-analysis/tests/fixtures/sample-rfp-summary.md skills/rfp-analysis/tests/fixtures/sample-rfp-plan.csv`
  exits 0. Proves **Markdown summary** (structure, no preamble or fence) and **CSV response plan** (valid CSV, header,
  six categories).
- `grep -E "2027-02-15|250,000" sample-rfp-summary.md` finds both values, and a manual read finds no fact that is not
  in the fixture. Proves **Markdown summary** (facts preserved).
- Feed the validator a CSV row whose details contain `,` and `"`; it parses to 6 fields. Proves **CSV response plan**
  (quoting).
- Open the plan CSV and check for the 10-page limit row and the evaluation criteria row, each with a source. Proves
  **CSV response plan** (plan uses the RFP).
- Run with "plan a capability statement" and check the Document Overview and Key Sections rows. Proves
  **Document type**.
- Run on a copy of the fixture saved as PDF (`pandoc sample-rfp.md -o sample-rfp.pdf`), and on an image-only PDF.
  The first produces both files; the second stops with no files. Proves **Accept an RFP document**.
- Run twice on the fixture; the second run writes `-2` files and reports both paths. Proves **Output location**.
- `npx skills add ./ --list` shows `rfp-analysis`, and
  `grep -nE "Read tool|Bash tool|Claude|computer use" skills/rfp-analysis/SKILL.md` prints nothing. Proves
  **Agent-neutral skill** (standard format, no vendor names).
- Install with `npx skills add ./ --skill rfp-analysis -a codex -y`, ask Codex to analyse the fixture, and run the
  validator on its output. Repeat with `-a claude-code`. Proves **Agent-neutral skill** (works in a non-Claude agent).
- Run `npx skills add ./ --skill rfp-analysis` in a fresh project and confirm the skill folder appears for the chosen
  agents. After the repo is on GitHub, repeat with `<owner>/submitlyai-skills`. Proves **Install instructions**
  (one-command install).
- Run the workflow's zip command locally, then `unzip -l rfp-analysis.zip` shows `rfp-analysis/SKILL.md` and no
  `tests/`. After the first release, click the README badge and confirm it downloads the same zip. Proves
  **Install instructions** (download button, zip built on release).
- Read the README and confirm it has sections for `npx skills`, Claude Code, Claude.ai, Codex, Cursor, Copilot, manual
  install and ChatGPT/API. Proves **Install instructions** (coverage).

- Save the two parts of a chat-mode reply to `.md` and `.csv` and run `validate_outputs.py`; it passes. Proves
  **Chat mode** (chat output passes the validator).
- Upload the zip to Claude.ai with code execution off and analyse the fixture; then paste `chat-prompt.md` into
  ChatGPT and do the same. Both replies follow the chat layout. Proves **Chat mode**.

## Open questions

- Resolved 2026-12-13: the repo is `submitlyai/submitlyai-skills` on GitHub; the README uses that owner.
- Resolved 2026-12-13: MIT license.
- Is "Proposal response to the RFP" the right default document type for SubmitlyAI, or is there a standard set of
  document types the product already uses?
