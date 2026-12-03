"""Human Touch writing-analysis engine (standard library only, Python 3.8+).

Modules
-------
reader      read .txt / .md / .tex / .docx (body, tables, footnotes, endnotes)
protect     blank out content the skill never edits (code, maths, citations, references)
text        abbreviation-safe sentence and paragraph splitting
patterns    writing-pattern detection with strength tiers (rules in rules.json)
metrics     writing characteristics: rhythm, repetition, openers, paragraphs, readability
semantic    compare original vs revised text for meaning risks
citations   citation <-> reference checks, DOI format, unsupported claims

Nothing here estimates whether a text was written by AI. The metrics describe writing
characteristics only.
"""
__version__ = "2.0.0"
