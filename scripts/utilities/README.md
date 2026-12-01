# Generation of the thesis QR code

The static QR code is intended to link to the public repository:

https://github.com/Blastys07/marine-biofouling-volcanic-ash-concrete

The repository URL was selected rather than a specific commit or GitHub Pages deployment so that the reader can access the current code, documentation and history without replacing the QR image when files change.

## Reproduce the generation procedure

In a dedicated Conda environment (Linux/WSL):

```bash
conda create -n thesis-qr python=3.11 -y
conda activate thesis-qr
python -m pip install "qrcode[pil]==8.2" opencv-python-headless
python generate_thesis_qr.py
```

Run the script from a writable directory. It creates a PNG and an SVG in qr_output, and uses OpenCV to decode the PNG and check the URL. A verification text file is written only if the comparison succeeds. The generation procedure uses a four-module quiet zone, black-on-white contrast and level H error correction. The SVG is recommended for the thesis, subject to a final scan test of the exported PDF. The PNG is an alternative.

This document describes the reproducible procedure, not a certification that the thesis author has already executed it. Generated files need not be committed. A static QR code has no subscription or expiry date; continued access depends on the destination remaining available at the same address.
