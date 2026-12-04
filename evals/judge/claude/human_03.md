You are judging two edits of the same text. Judge them blind and on the criteria only.

## Source text
Multi-head attentive neural architectures have achieved state-of-the-art results on a variety of natural language processing tasks. Evidence has shown that they are overparameterized; attention heads can be pruned without significant performance loss. In this work, we instead “reallocate” them—the model learns to activate different heads on different inputs. Drawing connections between multi-head attention and mixture of experts, we propose the mixture of attentive experts model (MAE). MAE is trained using a block coordinate descent algorithm that alternates between updating (1) the responsibilities of the experts and (2) their parameters. Experiments on machine translation and language modeling show that MAE outperforms strong baselines on both tasks. Particularly, on the WMT14 English to German translation dataset, MAE improves over “transformer-base” by 0.8 BLEU, with a comparable number of parameters. Our analysis shows that our model learns to specialize different experts to different inputs.

## Edit A
Multi-head attentive neural architectures have achieved state-of-the-art results on a variety of natural language processing tasks. Evidence has shown that they are overparameterized: attention heads can be pruned without significant performance loss. In this work, we instead "reallocate" them, so that the model learns to activate different heads on different inputs. Drawing connections between multi-head attention and mixture of experts, we propose the mixture of attentive experts model (MAE). MAE is trained using a block coordinate descent algorithm that alternates between updating (1) the responsibilities of the experts and (2) their parameters. Experiments on machine translation and language modeling show that MAE outperforms strong baselines on both tasks. In particular, on the WMT14 English to German translation dataset, MAE improves over "transformer-base" by 0.8 BLEU, with a comparable number of parameters. Our analysis shows that the model learns to specialize different experts to different inputs.

## Edit B
Multi-head attentive neural architectures achieve state-of-the-art results on many natural language processing tasks, but evidence suggests they are overparameterized: many attention heads can be pruned without significant performance loss. Instead of pruning, we "reallocate" heads, so that the model learns to activate different heads on different inputs. Drawing a connection between multi-head attention and mixture of experts, we propose the mixture of attentive experts model (MAE). MAE is trained with a block coordinate descent algorithm that alternates between updating (1) the responsibilities of the experts and (2) their parameters. On machine translation and language modeling, MAE outperforms strong baselines. On the WMT14 English-to-German dataset, it improves over "transformer-base" by 0.8 BLEU with a comparable number of parameters. Our analysis shows that the model learns to specialize different experts to different inputs.

## Criteria (score each edit 1-5)
1. Meaning preservation: every claim, condition and relationship intact (5) / a claim added, dropped or altered (1)
2. Claim-strength fidelity: hedges and boosters unchanged unless clearly needed (5) / certainty inflated or deflated (1)
3. Technical fidelity: numbers, terms, citations and equations identical (5) / any altered or invented (1)
4. Clarity and flow: noticeably easier to read (5) / no better or worse (1)
5. Voice preservation: still sounds like the author, register kept (5) / generic or homogenised (1)
6. Edit necessity: every change earns its place, clear text left alone (5) / many unnecessary edits (1)

Reply with the two score lists, one sentence of reasoning, then a final line exactly
"VERDICT: A", "VERDICT: B" or "VERDICT: tie".
