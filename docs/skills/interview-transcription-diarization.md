---
title: "interview-transcription-diarization — AI agent skill for multimodal and emerging"
description: "Transcribe interview or focus-group audio locally with WhisperX (faster-whisper plus pyannote speaker diarization), then quality-check the JSON transcript…"
keywords: ["transcription", "diarization", "WhisperX", "pyannote", "faster-whisper", "interviews", "focus groups", "qualitative", "speaker labels"]
---

# `interview-transcription-diarization`

**Category:** [multimodal-and-emerging](/skills#multimodal-and-emerging) · **License:** MIT · **Version:** 1.0 · **Includes scripts**

**Tags:** transcription, diarization, WhisperX, pyannote, faster-whisper, interviews, focus groups, qualitative, speaker labels

## When to use it

Transcribe interview or focus-group audio locally with WhisperX (faster-whisper plus pyannote speaker diarization), then quality-check the JSON transcript (unlabelled segments, wrong speaker count, repetition loops, low-confidence words, gaps) and produce a speaker-labelled text transcript ready for redaction and coding. Use when someone asks to transcribe interviews, label who is speaking, run WhisperX or pyannote, fix speaker labels, or check a transcript before analysis. Not for removing names and identifiers (use deidentification-anonymization), coding themes (use qualitative-coding), or live captioning and meeting-bot services.

## Example requests

Ask your agent in plain language, for example:

- *"Transcribe interview01.wav (English, two speakers) with speaker labels, on my laptop without GPU."*
- *"Check transcripts/a.json from WhisperX: are the speakers right? We expect 2 speakers and the recording is 2700 seconds."*
- *"Make a readable transcript where SPEAKER_00 is the interviewer and SPEAKER_01 is P01."*

## Install

```bash
# skills.sh (Claude Code, Codex, Cursor, Gemini CLI, Copilot and more)
npx skills add KalarisLabs/research-agent-skills --skill interview-transcription-diarization

# GitHub CLI
gh skill install KalarisLabs/research-agent-skills interview-transcription-diarization
```

In Claude Code you can also add the marketplace with `/plugin marketplace add KalarisLabs/research-agent-skills` and install the whole `multimodal-and-emerging` category with `/plugin install multimodal-and-emerging@research-agent-skills`.

## Related

- [`whisper`](/skills/whisper)
- [Skills for AI research](/fields/artificial-intelligence)

## Full playbook

Read [SKILL.md](https://github.com/KalarisLabs/research-agent-skills/blob/main/skills/interview-transcription-diarization/SKILL.md) for the complete workflow, references and any scripts. The agent installer copies the full skill folder.
