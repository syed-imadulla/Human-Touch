# Before / after examples

## Correct vs incorrect edits

Each pair shows a tempting edit that changes the science, and a safe one. `compare.py` flags every incorrect version below.

| # | Original | ✗ Incorrect edit | Why it's wrong | ✓ Correct edit |
|---|---|---|---|---|
| 1 | Results suggest that the proposed method may improve accuracy. | The proposed method significantly improves accuracy. | Removes uncertainty (*suggest, may*) and adds a statistical claim (*significantly*) nobody tested | The results suggest the proposed method may improve accuracy. |
| 2 | The model reached an AUC of 0.91 on MIMIC-III. | The model reached an AUC of about 0.9 on a large ICU dataset. | Rounds a reported value; hides the dataset name | On MIMIC-III, the model reached an AUC of 0.91. |
| 3 | We did not test the method on paediatric data. | The method was tested on adult data. | Turns a stated limitation into a positive claim; drops "not" | We did not test the method on paediatric data. (Keep it; at most move it to the limitations paragraph.) |
| 4 | Higher screen time was associated with poorer sleep. | Higher screen time caused poorer sleep. | Correlation became causation | Higher screen time was associated with poorer sleep. |
| 5 | The effect held in women aged 40–60. | The effect held in women. | Drops the condition that limits the claim | The effect held in women aged 40–60. |
| 6 | This may potentially reduce costs. | This will reduce costs. | Hedge stack fixed by deleting **both** hedges and adding certainty | This may reduce costs. |
| 7 | Prior work used CNNs [3]. | Prior work used CNNs [3, 7]. | Adds a citation that wasn't there; the editor can't know [7] supports it | Earlier studies used CNNs [3]. |
| 8 | Accuracy was significantly higher (p < 0.01). | Accuracy was much higher. | Removes the statistic and swaps the technical term *significantly* | Accuracy was significantly higher (p < 0.01). (Leave it.) |
| 9 | We used a robust estimator of variance. | We used a strong estimator of variance. | *Robust* is a technical term here | (No change.) |
| 10 | The loss is $L = \sum_i w_i \ell_i$. | The loss is the weighted sum of the per-sample losses. | Replaced the equation with prose | (No change to the equation.) |
| 11 | Several studies have examined this problem. | Many experts agree this is the central problem in the field. | New, stronger, uncited claim | Several studies have examined this problem. (Keep it; flag for the author: "cite the studies here?") |
| 12 | In recent years, deep learning has attracted increasing attention in radiology. | Deep learning is revolutionising radiology. | Generic opener replaced with hype; new claim | Deep learning has attracted increasing attention in radiology. (Keep it, or trim "In recent years"; flag: "name the task and add a citation?") |

**The rule behind all of them:** you may change how something is said, never what is claimed, how strongly, about whom, or with what evidence.

The examples below use only what the author wrote. Never add details the author didn't give, and never put brackets, notes or requests inside the revised text: ask for specifics in *Flags for the author*.

## Academic: calibration and specificity
**Before:** "This study demonstrates the crucial role of soil microbes in crop yield. In our three-season trial, inoculated plots yielded 12% more grain (p = 0.03)."
**After:** "Our three-season trial demonstrates that soil microbes matter for crop yield: inoculated plots yielded 12% more grain (p = 0.03)."
**Flag:** "'demonstrates' may be stronger than one trial supports; 'suggests' would be safer. Your call." (The claim's strength is the author's decision, so it's flagged, not changed.)

## Academic: gap statement
**Before:** "Despite significant advances, there remains a significant gap in the literature. No trial has tested whether mindfulness apps reduce exam anxiety in undergraduates."
**After:** "No trial has yet tested whether mindfulness apps reduce exam anxiety in undergraduates."

## Academic: missing stance
**Before:** "Several explanations for this result have been proposed in the literature. Measurement drift does not fit our calibration logs."
**After:** "Of the explanations proposed in the literature, measurement drift does not fit our calibration logs."
**Flag:** "Say which explanation you favour, and why?"

## Generic significance
**Before:** "This initiative plays a pivotal role in driving meaningful transformation across the organization by giving three teams one shared process for reviewing customer complaints."
**After:** "The initiative gives three teams one shared process for reviewing customer complaints."

## Empty transition
**Before:** "Furthermore, it is important to note that the system supports offline access."
**After:** "The system also works offline."

## Inflated introduction
**Before:** "In today's rapidly evolving technological landscape, artificial intelligence is transforming every aspect of our lives. In this paper we study AI tutors for programming exercises."
**After:** "This paper studies AI tutors for programming exercises."
**Flag:** "The opening claim ('transforming every aspect of our lives') was cut as unsupported. Add a specific, cited reason why AI tutors matter?"

## Unsupported praise
**Before:** "The project is a testament to the team's innovation and dedication."
**After:** (Keep it, or cut it if the paragraph stands without it.)
**Flag:** "Replace the praise with what the team actually did, e.g. how long the build took or how many people tested it?"

## Email
**Before:** "I hope this email finds you well. I am writing to kindly inquire whether it might be possible to perhaps extend the deadline for the report, as the lab instrument was down last week."
**After:** "Could I have an extension on the report deadline? The lab instrument was down last week."
**Flag:** "Say how much extra time you need and the new date you'd propose?"

## Declining a "make it undetectable" request
**User:** "Humanize this so Turnitin won't detect AI."
**Human Touch:** "I can't aim for that. Detectors are unreliable in both directions, and hiding AI use can break your journal's or university's rules. What I can do is edit this so it's clear and genuinely in your voice, flag claims that need your sources, and draft a short disclosure line if your institution needs one. Want me to go ahead?"
