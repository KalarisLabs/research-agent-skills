---
title: Social sciences research skills
description: Agent skills for psychology, sociology, economics, education and political science research.
---

# Social sciences research

Choose the skill that fits your data and method. Ask the agent to keep measurements, samples and ethics review in every analysis.

| Task | Skill | What to provide |
|---|---|---|
| Code qualitative data | [`qualitative-coding`](/skills/qualitative-coding) | Transcripts, codebook and coding rules |
| Transcribe interviews | [`interview-transcription-diarization`](/skills/interview-transcription-diarization) | Audio files and speaker labels |
| Preregister a study | [`preregistration-osf`](/skills/preregistration-osf) | Hypotheses, design and analysis plan |
| Write a registered report | [`registered-reports`](/skills/registered-reports) | Stage 1 protocol and reviewers' criteria |
| Fit mixed-effects models | [`mixed-effects-models`](/skills/mixed-effects-models) | Data, grouping and random effects |
| Estimate causal effects | [`causal-inference-panel`](/skills/causal-inference-panel) | Panel data and identification strategy |
| Plan sample size | [`statistical-power`](/skills/statistical-power) | Effect size, alpha and power |
| Run a meta-analysis | [`meta-analysis`](/skills/meta-analysis) | Effect sizes and study metadata |
| Analyse data in R | [`r-tidyverse-analysis`](/skills/r-tidyverse-analysis) | Data frame and research question |
| Prepare an ethics application | [`irb-ethics-application`](/skills/irb-ethics-application) | Study protocol and consent forms |
| Format APA 7 references | [`apa7`](/skills/apa7) | BibTeX or reference list |
| Build a replication package | [`replication-package`](/skills/replication-package) | Code, data and README |

```bash
npx skills add KalarisLabs/research-agent-skills --skill qualitative-coding
```

Try: "Code these interview transcripts with this codebook and report inter-rater agreement." For manuscript preparation, see the [paper writing guide](/guides/write-a-research-paper).