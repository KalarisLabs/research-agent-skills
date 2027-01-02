# Setup (read before step 2)

Everything runs locally. Consent forms must say recordings are processed on the researcher's machine (or say what else happens).

1. `ffmpeg` on PATH (`ffmpeg -version`).
2. `pip install whisperx` in a fresh virtual environment. Check the Python range and version in `facts.yaml` (`whisperx.pypi`); on an
   unsupported Python, create an environment with a supported one.
3. For diarization: create a Hugging Face account, open the pyannote community-1 model page and accept its conditions
   (the user must do this while logged in), create a *read* token, and `export HF_TOKEN=...` (PowerShell: `$env:HF_TOKEN="..."`).
   Never write the token into files, commit it, or paste it into chat.
4. CPU speed, measured 2027-01-02 (whisperx 3.8.6, `--device cpu --compute-type int8`, models already downloaded, 4 vCPU
   Intel Xeon GitHub runner, 276 s of clear two-voice synthetic speech, ASR without diarization): `small` 62 s (0.22x the
   audio length), `medium` 115 s (0.42x), `large-v2` 179 s (0.65x), `large-v3` 175 s (0.64x). The first run also downloads
   the model. Noisy recordings, crosstalk, diarization and slower machines take longer, so time a 5-minute sample of your
   own audio before planning a batch. Use `--device cuda --compute-type float16` with an NVIDIA GPU.
5. Alternative without diarization: faster-whisper (MIT) for ASR only, then label speakers by hand.

Choosing the model: larger models are more accurate but slower; for non-English or accented speech test a 5-minute sample and
check it by ear before batch runs. WhisperX alignment models exist for a limited language list; see its README.

What diarization can and cannot do: it separates voices into SPEAKER_nn labels. It does not know who is who, miscounts speakers when
voices are similar or audio is noisy, and handles overlapping speech poorly. Set `--min-speakers/--max-speakers` when known (interview = 2).
Voice recordings are personal data (voice is an identifier); handle audio like the raw data it is.
