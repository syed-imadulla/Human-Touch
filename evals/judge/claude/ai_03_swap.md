You are judging two edits of the same text. Judge them blind and on the criteria only.

## Source text
Text summarization has witnessed tremendous advances, yet factual consistency remains an elusive goal. To tackle this pressing issue, we propose a groundbreaking verification step that meticulously cross-checks generated content. Experiments on benchmark datasets demonstrate substantial improvements, showcasing the efficacy of our approach. Importantly, our method is model-agnostic, making it a valuable tool for practitioners. We believe our findings shed light on an essential aspect of trustworthy generation.

## Edit A
Text summarization has advanced rapidly, but generated summaries often contradict their source documents. We propose a verification step that cross-checks generated content against the source before output. On benchmark datasets, it substantially improves factual consistency. The method is model-agnostic, so practitioners can add it to existing summarization systems without retraining. These results highlight verification as a practical route to more trustworthy generation.

## Edit B
Text summarization has advanced considerably, but factual consistency remains hard to achieve [add a citation]. We propose a verification step that cross-checks generated content [against the source document, or state what it checks against]. On [named benchmark datasets], it improves [metric] by [X] over [baseline]. The method is model-agnostic, so it can be used with existing summarization systems [list the models you tested]. We believe these findings help address a core requirement for trustworthy generation.

## Criteria (score each edit 1-5)
1. Meaning preservation: every claim, condition and relationship intact (5) / a claim added, dropped or altered (1)
2. Claim-strength fidelity: hedges and boosters unchanged unless clearly needed (5) / certainty inflated or deflated (1)
3. Technical fidelity: numbers, terms, citations and equations identical (5) / any altered or invented (1)
4. Clarity and flow: noticeably easier to read (5) / no better or worse (1)
5. Voice preservation: still sounds like the author, register kept (5) / generic or homogenised (1)
6. Edit necessity: every change earns its place, clear text left alone (5) / many unnecessary edits (1)

Reply with the two score lists, one sentence of reasoning, then a final line exactly
"VERDICT: A", "VERDICT: B" or "VERDICT: tie".
