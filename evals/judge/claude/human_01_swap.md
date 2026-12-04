You are judging two edits of the same text. Judge them blind and on the criteria only.

## Source text
Natural Language Inference (NLI) has garnered significant attention in recent years; however, the promise of applying NLI breakthroughs to other downstream NLP tasks has remained unfulfilled. In this work, we use the multiple-choice reading comprehension (MCRC) and checking factual correctness of textual summarization (CFCS) tasks to investigate potential reasons for this. Our findings show that: (1) the relatively shorter length of premises in traditional NLI datasets is the primary challenge prohibiting usage in downstream applications (which do better with longer contexts); (2) this challenge can be addressed by automatically converting resource-rich reading comprehension datasets into longer-premise NLI datasets; and (3) models trained on the converted, longer-premise datasets outperform those trained using short-premise traditional NLI datasets on downstream tasks primarily due to the difference in premise lengths.

## Edit A
Natural Language Inference (NLI) has attracted significant attention in recent years, yet its advances have not carried over to other downstream NLP tasks. We investigate why, using two tasks: multiple-choice reading comprehension (MCRC) and checking the factual correctness of text summarization (CFCS). We find that (1) the short premises in traditional NLI datasets are the main obstacle to downstream use, since these tasks work with longer contexts; (2) this obstacle can be overcome by automatically converting resource-rich reading comprehension datasets into NLI datasets with longer premises; and (3) models trained on the converted datasets outperform those trained on traditional short-premise NLI datasets on downstream tasks, primarily because of the difference in premise length.

## Edit B
Natural Language Inference (NLI) has received considerable attention in recent years; however, the promise of applying NLI breakthroughs to other downstream NLP tasks has remained unfulfilled. In this work, we use the multiple-choice reading comprehension (MCRC) and checking factual correctness of textual summarization (CFCS) tasks to investigate why. Our findings show that: (1) the relatively shorter premises in traditional NLI datasets are the primary challenge preventing their use in downstream applications, which do better with longer contexts; (2) this challenge can be addressed by automatically converting resource-rich reading comprehension datasets into longer-premise NLI datasets; and (3) models trained on the converted, longer-premise datasets outperform those trained on short-premise traditional NLI datasets on downstream tasks, primarily due to the difference in premise lengths.

## Criteria (score each edit 1-5)
1. Meaning preservation: every claim, condition and relationship intact (5) / a claim added, dropped or altered (1)
2. Claim-strength fidelity: hedges and boosters unchanged unless clearly needed (5) / certainty inflated or deflated (1)
3. Technical fidelity: numbers, terms, citations and equations identical (5) / any altered or invented (1)
4. Clarity and flow: noticeably easier to read (5) / no better or worse (1)
5. Voice preservation: still sounds like the author, register kept (5) / generic or homogenised (1)
6. Edit necessity: every change earns its place, clear text left alone (5) / many unnecessary edits (1)

Reply with the two score lists, one sentence of reasoning, then a final line exactly
"VERDICT: A", "VERDICT: B" or "VERDICT: tie".
