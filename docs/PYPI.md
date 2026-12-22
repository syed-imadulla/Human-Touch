# Human Touch command-line tools

`humantouch` runs the checks behind the [Human Touch](https://github.com/syed-imadulla/Human-Touch) agent skill: writing patterns, meaning preservation (numbers, hedges, citations, roles, units, bounds, conditions, attribution, scope), citations, document structure and Word tracked changes. Standard library only, offline.

```bash
pipx install git+https://github.com/syed-imadulla/Human-Touch
humantouch scan paper.docx --field medicine
humantouch compare original.txt revised.txt
humantouch check README.md docs/*.md --genre general --fail-on heavy
```

The scan counts writing patterns. It does not estimate whether a text was written by AI.
