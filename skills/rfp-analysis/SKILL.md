---
name: rfp-analysis
description: "Analyse an RFP (request for proposal, tender, ITT or RFQ) and produce two files - a concise Markdown summary of the RFP (<name>-summary.md) and a CSV plan for writing the response document (<name>-plan.csv). Works with or without code execution - in a plain chat it creates the same two files as downloadable documents. Use when the user shares, pastes or points to an RFP or tender document (PDF, DOCX, Markdown or text) and asks to analyse it, summarise it, break it down, find the key dates and requirements, or plan the bid, proposal or response."
license: MIT
metadata:
  version: "1.2.0"
  author: SubmitlyAI
---

# RFP Analysis

Turn one RFP into two files:

1. **`<rfp-name>-summary.md`** - a concise, scannable Markdown summary of the RFP.
2. **`<rfp-name>-plan.csv`** - a CSV plan for writing the response document, one row per plan item.

The two files are the same in every mode. Only how you read the RFP, check the files and hand them over changes.

All paths below are relative to this skill's folder.

## Choose a mode

- **File mode**: use it when you can run commands and write files. The outputs are saved as
  `<rfp-name>-summary.md` and `<rfp-name>-plan.csv`. Scripts need Python 3 and nothing else.
- **Chat mode**: use it when you cannot run commands or cannot write to a file system (for example a normal chat with
  code execution turned off). No code is needed. You create the same two files with the chat app's own feature for
  documents the user can download, such as artifacts, canvas or file attachments. If the app has no such feature, you
  put both files in your reply as copyable blocks.

If you are not sure, try file mode. If a command or file write fails because the tool is not available, switch to
chat mode and carry on; do not ask the user to turn anything on.

## Inputs

- **The RFP** (required): an attached or uploaded file (`.pdf`, `.docx`, `.md`, `.markdown`, `.txt`), a file path, or
  text pasted into the chat. If none is given, ask for it.
- **Document type** (optional): what the plan is for. The default is **"Proposal response to the RFP"**. If the user
  names another type (for example "executive summary", "capability statement", "cover letter"), use theirs.
- **Output folder** (optional, file mode only): defaults to the folder that holds the RFP.

## The two prompts

Both modes write the outputs with these prompts. Read them before you write.

- `references/summary-prompt.md` - the summary prompt and the extra RFP rules. Key rules:
  - Only the summary: no "Here is a summary", no closing remarks.
  - `# <RFP title>`, then a 2-3 sentence overview, then `##`/`###` sections with bullet points.
  - **Bold** for critical points such as deadlines, mandatory requirements and pass/fail criteria.
  - Copy every date, figure and name exactly. Write "Not stated in the RFP" rather than guess.
  - End with `## Key Takeaways`.
- `references/plan-prompt.md` - the planning prompt and the CSV rules. The "project summary" is the summary you
  wrote; the "document requirements" are the document type. Key rules:
  - Header: `id,category,item,details,source,priority`.
  - `category` uses only these six values, each at least once, in this order: `Document Overview`, `Key Sections`,
    `Content Sources`, `Formatting Guidelines`, `Key Points to Address`, `Quality Checklist`.
  - Be specific to the document type and to this RFP: use its real page limits, criteria, dates and section numbers.
  - Valid RFC 4180 CSV: quote fields that contain commas or quotes, double any inner quotes, no line breaks in
    fields. `priority` is `High`, `Medium` or `Low`.

If you cannot open the reference files, the key rules above are enough to do the job.

## File mode

### Step 1 - Extract the text

If the user pasted the RFP text, save it to `<short-name>.md` in the current folder first. Then run:

```
python3 scripts/extract_text.py <rfp-file> > <scratch-folder>/rfp.txt
```

- Exit code 0: the text is in `rfp.txt`. Read all of it. For a very long RFP, read it in parts and note the key facts
  of each part as you go, so nothing is lost before you write.
- Exit code 2: no text could be extracted (for example a scanned PDF with only images). **Stop.** Tell the user the
  file seems to be image-only and suggest running OCR on it first (for example `ocrmypdf in.pdf out.pdf`). Do not
  write any output files.
- Exit code 3: a PDF tool is missing. The script's message names what to install. If you can read PDF files directly,
  read the RFP yourself instead; otherwise tell the user what to install.
- Exit code 4: the file type is not supported. Tell the user which types are.

### Step 2 - Choose the output paths

```
python3 scripts/output_paths.py <rfp-file> [--out-dir <folder>]
```

It prints two lines: the summary path, then the plan path. If files with those names already exist, it adds `-2`,
`-3` and so on, so earlier results are never overwritten. Use the paths it prints.

### Step 3 - Write the summary

Follow `references/summary-prompt.md` exactly, using the RFP text as the source. Write the result to the summary
path, with no surrounding code fence.

### Step 4 - Write the plan

Follow `references/plan-prompt.md` exactly. Write the result to the plan path as CSV: only the header and the rows,
with no introduction and no code fence.

### Step 5 - Check both files

```
python3 scripts/validate_outputs.py <summary-path> <plan-path>
```

- Exit code 0: both files pass.
- Exit code 1: it lists each problem. Fix the files and run it again until it passes.

The script checks structure, not facts. Also check the summary against the RFP text yourself: every date, amount and
name in the summary must appear in the RFP.

### Step 6 - Report

Tell the user the paths of both files, and in two or three lines the most important points: the submission
deadline, any mandatory or pass/fail requirements, and the evaluation weightings. Do not paste the whole summary
into the chat unless the user asks.

## Chat mode

### Step 1 - Read the RFP

Read the attached file or pasted text directly. For a very long RFP, read it in parts and note the key facts of each
part as you go.

If you cannot read the file (for example a scanned PDF with only images, or a file type you cannot open), **stop**
and ask the user to paste the RFP text into the chat, or to run OCR on the PDF first. Do not guess at its contents.

### Step 2 - Write the summary and the plan

Write the summary with `references/summary-prompt.md`, then the plan with `references/plan-prompt.md`, as in "The two
prompts" above.

### Step 3 - Check before you reply

Check both outputs against this list and fix anything that fails. It is the same list the file-mode script checks.

Summary:

- [ ] Starts with `# <RFP title>`, then an overview paragraph of 2-3 sentences. No "Here is", "Sure" or "Of course".
- [ ] Has at least three `##` sections, uses bullet points, and puts critical points in **bold**.
- [ ] The last `##` heading is `## Key Takeaways`, and nothing conversational follows it.
- [ ] Every date, amount, percentage and name appears in the RFP exactly as written there.

Plan:

- [ ] First line is exactly `id,category,item,details,source,priority`.
- [ ] Every row has 6 fields. Fields with commas or quotes are in double quotes; inner quotes are doubled.
- [ ] All six categories appear, grouped in the standard order, using only the six exact values.
- [ ] `id` runs 1, 2, 3, … and `priority` is `High`, `Medium` or `Low` on every row.
- [ ] No blank lines and no line breaks inside fields.

### Step 4 - Create the two files

Use the RFP's file name without its extension for `<rfp-name>` (for example `city-website` for `city-website.pdf`),
or a short kebab-case name from its title if the RFP was pasted.

**If the app can create documents or files for the user to download** (for example artifacts, canvas, or files
attached to the reply), create two of them. Creating a document is not code execution, so use this whenever it is
available:

| File | Title / file name | Type | Content |
|------|-------------------|------|---------|
| Summary | `<rfp-name>-summary.md` | Markdown document | The summary exactly as written: starts with `# <RFP title>`, ends with `## Key Takeaways`. No code fence around it. |
| Plan | `<rfp-name>-plan.csv` | Plain text or code, language `csv` | Only the header line and the data rows. No code fence, no Markdown table, no other text. |

- Give each document the file name as its title, so it downloads with the right name.
- Create two separate documents. Do not put both files in one document.
- The content of each document must be exactly what file mode would save to disk.

**If the app cannot create documents**, put both files in the reply as two fenced blocks, each headed by its file
name, so the user can copy each one into a file:

````
**`<rfp-name>-summary.md`**

```markdown
# <RFP title>
...
## Key Takeaways
...
```

**`<rfp-name>-plan.csv`**

```csv
id,category,item,details,source,priority
1,Document Overview,...
```
````

The fence here only marks where each file starts and ends in the chat. It is not part of the file.

### Step 5 - Reply

After the files, write a short reply of no more than five lines: the two file names, then the submission deadline,
any pass/fail requirements and the evaluation weightings. Do not repeat the summary or the plan in the reply.

## Example requests

- "Analyse `./rfps/city-website.pdf`"
- "Summarise this tender and plan our response" (with a file attached)
- "Break down this RFP and plan a capability statement instead of a full proposal"
- "Analyse the RFP and save the results in `./bids/2027-city`"
- "Analyse this RFP" (in a normal chat, with no code execution)
