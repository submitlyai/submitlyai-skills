---
name: rfp-analysis
description: Analyse an RFP (request for proposal, tender, ITT or RFQ) and write two files - a concise Markdown summary of the RFP and a CSV plan for writing the response document. Use when the user shares or points to an RFP or tender document (PDF, DOCX, Markdown or text) and asks to analyse it, summarise it, break it down, find the key dates and requirements, or plan the bid, proposal or response.
license: MIT
metadata:
  version: "1.0.0"
  author: SubmitlyAI
---

# RFP Analysis

Turn one RFP document into two files, saved next to the RFP:

1. `<rfp-name>-summary.md` - a concise, scannable Markdown summary of the RFP.
2. `<rfp-name>-plan.csv` - a plan for writing the response document, one row per plan item.

All paths below are relative to this skill's folder. Scripts need Python 3 and nothing else.

## Inputs

- **The RFP file** (required): `.pdf`, `.docx`, `.md`, `.markdown` or `.txt`. If the user has not given a path, ask
  for it. If they pasted the RFP text into the chat, save it to `<short-name>.md` in the current folder and use that.
- **Document type** (optional): what the plan is for. The default is **"Proposal response to the RFP"**. If the user
  names another type (for example "executive summary", "capability statement", "cover letter"), use theirs.
- **Output folder** (optional): defaults to the folder that holds the RFP.

## Workflow

### Step 1 - Extract the text

Run:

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

Run:

```
python3 scripts/output_paths.py <rfp-file> [--out-dir <folder>]
```

It prints two lines: the summary path, then the plan path. If files with those names already exist, it adds `-2`,
`-3` and so on, so earlier results are never overwritten. Use the paths it prints.

### Step 3 - Write the summary

Read `references/summary-prompt.md` and follow it exactly, using the RFP text as the source. Write the result to the
summary path.

Key rules (the reference file has all of them):

- Only the summary: no "Here is a summary", no closing remarks, no surrounding code fence.
- `# <RFP title>`, then a 2-3 sentence overview, then `##`/`###` sections with bullet points.
- **Bold** for critical points such as deadlines, mandatory requirements and pass/fail criteria.
- Copy every date, figure and name exactly. Write "Not stated in the RFP" rather than guess.
- End with `## Key Takeaways`.

### Step 4 - Write the plan

Read `references/plan-prompt.md` and follow it exactly. The "project summary" is the summary you just wrote. The
"document requirements" are the document type from the Inputs. Write the result to the plan path as CSV.

Key rules (the reference file has all of them):

- Header: `id,category,item,details,source,priority`.
- `category` uses only these six values, each at least once, in this order: `Document Overview`, `Key Sections`,
  `Content Sources`, `Formatting Guidelines`, `Key Points to Address`, `Quality Checklist`.
- Be specific to the document type and to this RFP: use its real page limits, criteria, dates and section numbers.
- Valid RFC 4180 CSV: quote fields that contain commas or quotes, double any inner quotes, no line breaks in fields.
- Only the header and the rows: no introduction, no code fence.

### Step 5 - Check both files

Run:

```
python3 scripts/validate_outputs.py <summary-path> <plan-path>
```

- Exit code 0: both files pass.
- Exit code 1: it lists each problem. Fix the files and run it again until it passes.

The script checks structure, not facts. Before you finish, also check the summary against the RFP text yourself:
every date, amount and name in the summary must appear in the RFP.

### Step 6 - Report

Tell the user the paths of both files, and in two or three lines the most important points: the submission
deadline, any mandatory or pass/fail requirements, and the evaluation weightings. Do not paste the whole summary
into the chat unless the user asks.

## Example requests

- "Analyse `./rfps/city-website.pdf`"
- "Summarise this tender and plan our response" (with a file attached)
- "Break down this RFP and plan a capability statement instead of a full proposal"
- "Analyse the RFP and save the results in `./bids/2027-city`"
