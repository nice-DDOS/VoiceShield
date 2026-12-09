# VoiceShield — local audio forensics workshop prototype

A defensive educational tool. Records human speech locally, accepts WAV/FLAC/OGG files, compares actual waveforms and STFT spectrograms, displays audio metadata, SHA-256 and optional offline neural-model scores. No speaker cloning, biometric enrollment, or external audio transmission. Use an authorized adult synthetic sample for the demonstration. The model is not bundled and the application cannot certify authenticity or identify a speaker.

## Windows (Python 3.11+)

Run these commands in PowerShell:

    py -3.11 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe setup_model.py
    .\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000

Open http://127.0.0.1:8000. Internet is required for dependency/model installation only. The optional model download is about 355 MB according to its model card. Recordings are not intentionally persisted on the server; the upload library can temporarily spool large files to disk. Do not bind to a public interface. Keep microphone permissions limited to this session. Exported reports may contain file fingerprints, not audio samples. No automatic external requests in the app.

## Workshop, 10 minutes

1. Instructor asks whether recognizing a voice proves identity (1 min).
2. Record an ordinary sentence from a consenting participant and load a pre-arranged synthetic sample from an authorized adult (2 min).
3. Play the two samples; audience guesses which is synthetic (2 min).
4. Run both analyses; discuss actual waveforms, spectrograms, metadata and AI scores (3 min).
5. Reveal known sample labels independently of detector; discuss mistakes and verify sensitive requests via a separate trusted channel (2 min).

## Scientific limits and validation

The candidate model uses XLS-R and returns two logits (0 = synthetic, 1 = genuine). Raw softmax scores per non-overlapping window (up to 4 s; trailing windows shorter than 2 s skipped) are displayed only as research signals. No thresholds or automatic authenticity verdict are supplied until validated locally. Speech detection is not implemented; noise/music may produce meaningless scores. Hashes show byte equality, not origin; STFT features are descriptive, not proof. Do not use scores for disciplinary/legal decisions. No claim of Iraqi Arabic accuracy or inference speed.

Before the workshop: collect consented adult Iraqi Arabic genuine and synthetic speech, separate by speaker and generator; include clean and compressed/noisy samples. Use a development set for thresholds, freeze them, then evaluate independent test data. Report confusion matrix, false positive/negative rates, precision, recall, EER, and latency p50/p95, with sample count and uncertainty. Treat inconclusive cases separately. A small 50-clip pilot cannot establish general accuracy. Run the live demo offline before presenting, prepare backup audio examples, and disclose any misclassifications.

Sources:
- https://huggingface.co/Tamarillo/voice-deepfake-guard-base (candidate model, self-reported metrics; Apache-2.0)
- https://huggingface.co/ArabicSpeech/ArA-DF-Baseline (Arabic baseline)
- https://aclanthology.org/2026.arabicnlp-sharedtasks.189/ (Arabic dialect and acoustic robustness)
- https://arxiv.org/abs/2503.02857 (real-world generalization)

## Tests

Run python -m unittest discover -s tests -v to check audio math, input limits, unavailable model and a mocked inference interface. Mocked inference is not an accuracy test. The real ONNX model and browser microphone must still be tested on your machine.

## Private GitHub

Clone this private repository using GitHub authentication. Do not commit recordings, model weights or secrets. Keep repository visibility private.
