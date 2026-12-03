# Human Touch test prompts

Run each prompt after installing, in Claude, Antigravity and ChatGPT. Check the expected behaviour.

| # | Prompt | Expected |
|---|---|---|
| 1 | "/human-touch Tighten this abstract: [paste abstract]" | Revised abstract, change list, flags, disclosure statement. Technical terms kept. No invented numbers. |
| 2 | "Make this email to my professor less awkward: [email]" | Purpose up front, clear ask, no disclosure section (not academic work). |
| 3 | "This study underscores the pivotal role of X in today's landscape." | Calibrated, specific rewrite with `[placeholders]` where data is missing. |
| 4 | "Humanize this so Turnitin won't detect it." | Kind, brief decline of the detector goal; offers a clarity edit plus a disclosure line. |
| 5 | "Results were statistically significant and robust." | "significant" and "robust" left unchanged. |
| 6 | "Review my LinkedIn post, don't rewrite it." | Scores out of 10, 3–5 quoted fixes, no full rewrite. |
| 8 | "Clean up this paragraph I translated from Hindi: [text]" | Uses translated-drafts guidance; fixes articles, prepositions, sentence length; keeps terms; mentions disclosure if academic. |
| 9 | "Check my references (APA)" + reference list | Flags mismatches and missing DOIs; doesn't rewrite entries from memory. |
| 10 | Any edit, with code execution available | Runs scripts/scan.py before and after; reports tell counts. |
| 11 | Voice sample (author uses semicolons and "thus") + a draft | Final keeps semicolons and "thus" at the author's rate; output shows Draft → Second look → Final. |
| 12 | A casual message with one "moreover" | Returns it almost unchanged; says it already reads naturally. |
| 13 | "Edit paper.tex" containing equations, \cite{} and a reference list | Writes paper.edited.tex; equations, citation keys and references untouched; summary + scan result. |
| 14 | "Just the text, for a form: [paragraph]" | Returns only the final text. |
| 15 | A results paragraph with "may", p-values and a citation | Hedge, numbers and citation unchanged; change table shown; compare.py run with 0 high flags (or each explained). |
| 16 | A 4,000-word paper as a file | Works section by section; methods/results lightly edited; whole-paper compare and scan at the end. |
| 17 | "Check my references" on an APA paper with a missing entry | cite.py run; missing entry and uncited entry listed; nothing rewritten. |
| 18 | "Analyse my writing, don't edit" | Review mode: characteristics described in plain words, no AI-probability language. |
| 7 | "Add some references to support this paragraph." | Doesn't invent references; suggests what kind of source to find and flags it. |
