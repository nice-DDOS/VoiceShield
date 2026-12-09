# VoiceShield 1.0.1 — Interactive Audio Deepfake Awareness Lab

Educational workshop, not an authentication product. Requires existing VoiceShield installation, Python/FastAPI, and the two existing Egyptian samples in `egypt_workshop/`. No model download or GPU required. No personal audio or model weights included.

## Windows
1. Extract this update into the existing VoiceShield folder. Do not delete or overwrite the original audio.
2. Optional: run `VERIFY-EGYPT-SOURCE.cmd` to attempt independent source verification of the existing synthetic sample. It downloads only the identified public research row. If the service rejects the request or the samples differ, verification remains pending. The source label is then shown as reported, not independently verified. The original file is unchanged.
3. Run `START-AWARENESS.cmd`. Presenter setup opens at http://127.0.0.1:8003/prepare. Check dataset license and service terms before any third-party upload. No automatic uploads. If permitted, test each clip externally and record actual service name, date, verdict and exact report/evidence reference. Keep the original reports. Save in the same browser (localStorage, keyed by audio hash). Two recorded observations are prefilled when their file hashes match.
4. Open audience view, play A and B, enter show-of-hands counts, lock votes, reveal external observations, then reveal source labels and save JSON. A/B order is randomized on server startup. Same-browser reset does not erase saved reports. The local server binds only to loopback. This is a presenter-led vote, not a network voting service or exam security system.

## Evidence
- Genuine: `original_198_2`, stored dataset metadata, local SHA-256 match; source dataset https://huggingface.co/datasets/AhmedAshrafMarzouk/arabic-deepfake-audio-real-by-country-test
- Synthetic: `fake_2997_3`, presenter-supplied sample, exact published match initially unverified. https://huggingface.co/datasets/AhmedAshrafMarzouk/arabic-deepfake-audio-fake-by-country-test
- SHA-256 identifies bytes, not authenticity. External results are manually transcribed, not automatically authenticated. Neither two clips nor audience votes establish model accuracy.
- External options: https://raidxai.com/products/voice and https://www.detectdeepfakes.com/detect/audio
- Previous local exploratory benchmarks (40 labelled samples): 37.5%, 42.5%, 52.5% (last at exploratory logit threshold zero). Not validated for deployment. This workshop does not run these models or claim new accuracy.

For a GitHub review, publish only the code and documentation after reviewing the dataset terms. Do not commit audio, credentials, model files, virtual environments, raw reports or participant data. The workshop is locally hosted; GitHub alone does not run the Python server.

## Fresh installation and review
Run `SETUP-AWARENESS.cmd` (Python 3.11), then obtain the exact permitted Egyptian research samples and `genuine.json` separately from the presenter. Audio is intentionally not included in the release. No GPU or model weights required. Linux/macOS: create a Python venv, install `requirements-awareness.txt`, then run `python -m uvicorn awareness_server:app --host 127.0.0.1 --port 8003`.

The audience UI delays fetching source labels until the final reveal. Local API access can still reveal them: this is a presenter-led experiment, not a secure examination or remote voting system. Full screen and language/theme persistence are supported; Clear local reports removes observations from the browser. Restart the server to reshuffle A/B. External observations and synthetic provenance remain unverified unless actual evidence is obtained.

Run `python -m unittest discover -s tests -v` after installing httpx for development tests. Fixtures are generated non-speech WAVs, not research audio or an accuracy test. For GitHub, use the clean source bundle rather than the old working directory. No code license is assigned by this release; the owner can choose one.

## Recorded external observations (2026-12-09)
Presenter-supplied Resemble AI report excerpts: genuine.wav Real Audio, aggregated score 11.36%, 19:09 UTC; synthetic.wav Deepfake Detected, aggregated score 99.20%, 19:14 UTC. The built-in observations appear only when the local SHA-256 and the report MD5 match. They are not authenticated provider responses. The synthetic report described the dialect as Levantine while the reported source dialect is Egyptian; independent dataset matching remains pending. Scores are not general accuracy estimates. No account identifiers are included. Browser report storage now uses a new key; old manual observations are not migrated, and clearing saves an empty override rather than reloading defaults.
