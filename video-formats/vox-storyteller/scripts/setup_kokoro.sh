#!/bin/bash
# One-time setup for build_vo.py: a Python venv with kokoro-onnx, and the Kokoro model files.
set -e
V=~/.cache/hf-kokoro/.venv
M=~/.cache/hyperframes/tts
if [ ! -x "$V/bin/python" ]; then
  uv venv --python 3.12 "$V"
  uv pip install --python "$V/bin/python" kokoro-onnx soundfile numpy
fi
if [ ! -f "$M/models/kokoro-v1.0.onnx" ] || [ ! -f "$M/voices/voices-v1.0.bin" ]; then
  # the HyperFrames CLI downloads the same model on first use
  npx hyperframes tts "Testing the voice." -v bm_george -o /tmp/kokoro-test.wav
fi
"$V/bin/python" -c "import kokoro_onnx; print('kokoro ok')"
ls "$M/models/kokoro-v1.0.onnx" "$M/voices/voices-v1.0.bin"
