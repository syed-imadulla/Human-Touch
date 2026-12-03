# Patterns to avoid: the AI-writing tell list

These are the stylistic habits most often linked to AI-generated text in research (Kobak et al. 2025; Tudino & Qin 2024; Jiang & Hyland 2025–26) and in public guides such as Wikipedia's "Signs of AI writing". Remove them because they make prose generic and padded. One "delve" proves nothing. A page full of these patterns reads as machine-made to reviewers, examiners and editors.

Honest caveat: AI detectors mainly score statistical predictability (how expected each next word is), not this list. Cutting these patterns improves the writing and removes the most obvious tells, but no edit can guarantee a detector score.

Run every item below as a scan before returning text.

---

## 0. Strength tiers: when to act

Not every tell deserves an edit. Human writers use "moreover" and the odd list of three too. Over-editing honest prose makes it worse.

**Strong: act on a single occurrence**
- Chatbot residue (§6) and knowledge-cutoff lines
- Unfilled placeholders like `[insert citation]`
- Stock phrases (§3)
- Negative parallelism: "it's not just X, it's Y"
- Trailing significance clauses: "…, highlighting the importance of…"
- Vague attribution without a citation: "experts agree", "studies show"
- Em dashes in research papers (unless house style or the author's own voice sample uses them)
- Markdown or bold lead-ins pasted into a document

**Weak alone: act only when another, unrelated tell is in the same paragraph**
- A single tell word from §2 (*moreover, notably, crucial, comprehensive*)
- One list of three
- "serves as / stands as"
- Curly vs straight quote mix
- Uniform sentence length, repeated openers (§8)
- One "not only… but also"

**Leave alone**
- Informal or personal writing (messages, blogs, personal statements) unless two unrelated tells appear together
- Anything a voice sample shows is the author's own habit (see `voice.md`)
- Technical terms (§9)

If a text has no strong tells and only scattered weak ones, say "This already reads naturally" and make light edits only.

## Contents
0. Strength tiers: when to act
1. Punctuation and typography
2. Vocabulary
3. Stock phrases (general and academic)
4. Sentence structures
5. Paragraph and document structure
6. Tone and chatbot residue
7. Formatting
8. Rhythm
9. Technical-term exceptions
10. Quick scan checklist

---

## 1. Punctuation and typography

- **Em dashes (—).** The single most talked-about tell. Default: **use none in research papers.** Replace with a comma, colon, parentheses, or two sentences. Keep a dash only if the venue's house style uses them, and even then no more than one per page.
- **En dashes used as em dashes** ( – ) mid-sentence: same fix.
- **Mixed curly and straight quotes** (“ ” vs " "), or curly apostrophes in otherwise plain text: make them consistent with the rest of the document.
- **Semicolon chains** joining three or more clauses: split them.
- **Colon reveals** ("The result: a 12% increase.") repeated as a stylistic flourish: use them once at most.
- **Ellipses and exclamation marks** in formal writing: remove.
- **Unicode oddities** pasted from chat (non-breaking spaces, arrows →, ✓, bullet •) in body text: replace with plain text.

## 2. Vocabulary

Words whose frequency jumped in papers after 2023 (Kobak et al. 2025 and related studies). Replace them unless they are the precise word.

| Avoid | Use instead |
|---|---|
| delve (into) | examine, study, investigate |
| underscore, highlight | show, indicate |
| showcase | show, present, report |
| pivotal, crucial, vital, paramount | important, key, or say *why* |
| intricate, multifaceted, nuanced | complex, or name the parts |
| meticulous(ly) | careful(ly), or delete |
| comprehensive | full, detailed, or say what it covers |
| notably, importantly, significantly (non-statistical) | delete, or "in particular" |
| leverage (non-technical) | use |
| utilize, facilitate | use, help, enable |
| enhance, bolster, foster | improve, increase, support |
| realm, landscape, tapestry, arena | field, area, or delete |
| insights | findings, results |
| garner(ed) | receive(d), attract(ed) |
| boast(s) | has, includes |
| commendable, noteworthy, remarkable | say what was achieved |
| seamless(ly), robust (non-technical) | say the behaviour, or delete |
| groundbreaking, cutting-edge, revolutionary | new, recent, or show the evidence |
| holistic, synergy, paradigm shift | describe the actual approach |
| navigate (non-literal) | handle, manage, deal with |
| embark, unveil, unlock, harness | begin, show, enable, use |
| myriad, plethora | many, a range of |
| additionally, furthermore, moreover (as openers) | also, and, or nothing |

## 3. Stock phrases

**General**
- "In today's fast-paced / ever-evolving / digital world…"
- "It is important / worth noting that…", "It should be noted that…"
- "plays a crucial / pivotal / vital role in…"
- "a testament to…", "stands as…", "serves as a reminder…"
- "a rich tapestry of…", "the intricate interplay between…"
- "at the end of the day", "when it comes to"
- "in the realm of", "in the landscape of"
- "Let's dive in / delve deeper / explore"

**Academic (very common in AI-drafted papers)**
- "This paper aims to shed light on…"
- "paving the way for…", "opens new avenues for…"
- "a growing body of literature / research suggests…" (without citations)
- "has garnered significant attention in recent years"
- "bridging the gap between…"
- "offers valuable insights into…"
- "underscores the need for further research"
- "a comprehensive analysis / overview of…"
- "In conclusion, this study highlights…"
- "Future research should explore…" with no specific question

Fix: state the actual subject, result, gap or question, with a citation or number.

## 4. Sentence structures

- **Negative parallelism:** "It's not just X, it's Y" / "not only X but also Y". Keep at most one per paper.
- **Rule of three:** triads of adjectives, nouns or examples over and over ("efficient, scalable, and robust"). Use two, or four, or one precise one.
- **Trailing -ing clauses** tacking on significance: "…, highlighting the importance of X", "…, underscoring its role in Y", "…, reflecting broader trends". Delete them, or make a separate sentence with evidence.
- **"Serves as / stands as / acts as"** where "is" works: use "is".
- **False ranges:** "from X to Y" covering things that aren't on a scale ("from healthcare to finance").
- **Elegant variation:** calling the same thing by four different names to avoid repetition ("the model… the framework… the system… the approach"). Pick one term and keep it.
- **Hedge stacking:** "may potentially suggest", "could possibly indicate". One hedge only.
- **Vague attribution:** "Experts argue", "Studies show", "Researchers have noted" without a citation. Cite, or cut.
- **Rhetorical question + answer** to open sections ("So why does this matter? Because…").
- **Uniform openers:** several sentences in a row beginning "This…", "The…", "Additionally…".
- **Over-subordination or none:** either every sentence has the same "X, which Y, thereby Z" shape, or none do. Mix simple and complex.

## 5. Paragraph and document structure

- **One-line punch closers** at the end of every paragraph ("And that changes everything.").
- **Every paragraph the same length and shape:** topic sentence, three supports, summary.
- **Summary endings that restate the intro** ("Overall…", "In summary…", "In conclusion, it is clear that…").
- **A "Challenges and Future Directions" section** that lists generic challenges (data quality, ethics, scalability) not tied to the study.
- **Over-balanced "on the one hand / on the other hand"** with no stated position. Say what the authors conclude.
- **Generic literature review:** "Many studies have examined X [1–15]" with no synthesis. Group the studies by finding and say how they differ.

## 6. Tone and chatbot residue

Delete anything left over from a chat interface:
- "Certainly!", "Great question", "I hope this helps", "Let me know if…"
- "As an AI language model…", "as of my last update / knowledge cutoff"
- "Here is a revised version of your paragraph:"
- Placeholder text like "[Insert citation]" left unfilled
- Sycophantic or promotional tone ("This exciting study…")
- Uniform positivity with no limitation or criticism. Real papers state limitations plainly.

## 7. Formatting

- **Bold** lead-ins on bullets or mid-paragraph bolding in a paper: remove.
- **Bullet lists in the body** where journals expect prose: convert to paragraphs.
- **Title Case Headings** where the journal uses sentence case: match the journal.
- **Too many headings and subheadings** for short sections: merge.
- **Emoji, arrows, checkmarks:** remove.
- **Markdown residue** (`**`, `##`, `---`) pasted into Word: remove.

## 8. Rhythm

AI text tends to be uniformly medium-length and evenly paced (low "burstiness").
- Mix sentence lengths where the meaning invites it: a short sentence for a key result, a longer one for a chain of reasoning.
- Vary paragraph length.
- Don't force fragments or deliberate errors. They hurt credibility and don't reliably help.

## 9. Technical-term exceptions (never replace)

significant (statistics), robust (estimators, standard errors), leverage (statistics, finance), power (statistical), bias, variance, novel (patents, chemistry), validate, framework or paradigm when they are named or field-standard, landscape (fitness or energy landscape), and any term the paper defines.

## 10. Quick scan checklist

Before returning a research-paper edit, confirm:
- [ ] Zero em dashes (unless house style), consistent quotes, no chat Unicode
- [ ] No words from the §2 table unless technically precise
- [ ] No §3 stock phrases
- [ ] No more than one "not only… but also" or triad per page
- [ ] No trailing "-ing, highlighting…" significance clauses
- [ ] One consistent term per concept
- [ ] Every "studies show" has a citation
- [ ] The authors' stance and limitations are stated
- [ ] No chatbot residue, markdown or bold lead-ins
- [ ] Sentence and paragraph lengths vary naturally
