from pathlib import Path

import cv2
import qrcode
from qrcode.image.svg import SvgPathImage


# Permanent URL of the public thesis repository.
URL = (
    "https://github.com/Blastys07/"
    "marine-biofouling-volcanic-ash-concrete"
)

# Create an output directory.
output_dir = Path("qr_output")
output_dir.mkdir(parents=True, exist_ok=True)

# Configure a static QR code with high error correction.
qr = qrcode.QRCode(
    version=None,
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=20,
    border=4
)

# Encode the repository URL.
qr.add_data(URL)
qr.make(fit=True)

# Generate a high-resolution PNG image.
png_path = output_dir / "thesis_github_qr.png"

png_image = qr.make_image(
    fill_color="black",
    back_color="white"
)

png_image.save(png_path, dpi=(600, 600))

# Generate a scalable vector image.
svg_path = output_dir / "thesis_github_qr.svg"

svg_image = qr.make_image(
    image_factory=SvgPathImage
)

svg_image.save(svg_path)

# Independently verify the encoded URL.
image = cv2.imread(str(png_path))

if image is None:
    raise RuntimeError("The QR image could not be loaded.")

detector = cv2.QRCodeDetector()
decoded_url, _, _ = detector.detectAndDecode(image)

if decoded_url != URL:
    raise RuntimeError(
        f"QR verification failed. Decoded value: {decoded_url!r}"
    )

# Save the verified destination and generation parameters.
verification_path = output_dir / "qr_verification.txt"

verification_path.write_text(
    f"Encoded URL: {URL}\n"
    f"Decoded URL: {decoded_url}\n"
    f"QR version: {qr.version}\n"
    "Error correction: H\n"
    "Border: 4 modules\n"
    "Verification: PASSED\n",
    encoding="utf-8"
)

print("QR code generated successfully.")
print(f"Verified URL: {decoded_url}")
print(f"PNG: {png_path.resolve()}")
print(f"SVG: {svg_path.resolve()}")
print(f"Verification: {verification_path.resolve()}")
