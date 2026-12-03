# Citation style checks

> **Automated check:** run `scripts/cite.py FILE` (add `--bib refs.bib` for LaTeX). It reports citations with no reference entry, references never cited, malformed DOIs, style inconsistencies and research claims with no citation. It checks format and consistency only: it never confirms a reference exists or supports the claim, and DOIs are not looked up.

The skill never invents, completes or "corrects" a reference it cannot verify. It only **flags** problems for the author.

## What to flag in any style
- In-text citation with no matching reference-list entry, or the reverse
- Author or year mismatch between the text and the list
- Missing DOI, volume, issue or pages where the style needs them
- References that look invented: odd journal names, impossible volume and year combinations, DOIs that don't match the publisher prefix, titles that sound generic
- Mixed styles in one document (some numbered, some author–date)
- "et al." used inconsistently
- Citations to AI tools as sources (not allowed by most publishers)

## APA 7 (psychology, education, social sciences)
- In text: (Sharma & Rao, 2023); three or more authors: (Sharma et al., 2023)
- List: Author, A. A., & Author, B. B. (Year). Title in sentence case. *Journal Name in Title Case*, *Volume*(Issue), pages. https://doi.org/…
- Alphabetical by first author; hanging indent.

## IEEE (engineering, computer science)
- In text: numbered in order of first appearance, in square brackets [1], [2]–[4]
- List: [1] A. Sharma and B. Rao, "Title in sentence case," *Abbrev. Journal*, vol. 12, no. 3, pp. 45–56, Mar. 2023, doi: …
- Numbered in citation order, not alphabetical.

## Vancouver / ICMJE (medicine, biomedical)
- In text: superscript or (1) numbers, in order of appearance
- List: 1. Sharma A, Rao B. Title in sentence case. Abbrev J. 2023;12(3):45-56. doi:…
- Up to six authors, then "et al." (check the journal).

## Harvard (business, some humanities and UK/Indian universities)
- In text: (Sharma and Rao 2023) or Sharma and Rao (2023)
- List: Sharma, A. and Rao, B. (2023) 'Title', *Journal*, 12(3), pp. 45–56.

## Chicago author–date / notes (history, humanities)
- Author–date is like APA; notes-bibliography uses footnotes. Follow the department's handbook.

## Workflow
1. Identify the style from the document or venue.
2. Check text–list consistency and completeness.
3. List problems as flags with line or section references. Don't rewrite entries from memory.
4. Remind the author to verify each flagged reference against the original source or Crossref/PubMed/Google Scholar.
