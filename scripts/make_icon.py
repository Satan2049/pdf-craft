"""Generate assets/icon.ico from assets/logo.png, or a placeholder if missing."""

import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ICON = ASSETS / "icon.ico"
LOGO = ASSETS / "logo.png"


def _is_valid_ico(path: Path) -> bool:
    if not path.is_file():
        return False
    return path.read_bytes()[:4] != b"\x89PNG"


def _png_to_ico(png_path: Path, ico_path: Path) -> None:
    png_data = png_path.read_bytes()
    if png_data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{png_path.name} is not a PNG file")
    width, height = struct.unpack(">II", png_data[16:24])
    w_byte = 0 if width >= 256 else width
    h_byte = 0 if height >= 256 else height
    header = struct.pack("<HHH", 0, 1, 1)
    entry = struct.pack("<BBBBHHII", w_byte, h_byte, 0, 0, 1, 32, len(png_data), 22)
    ico_path.write_bytes(header + entry + png_data)


def _placeholder_ico(path: Path) -> None:
    from PIL import Image, ImageDraw

    size = 256
    img = Image.new("RGB", (size, size), "#2962FF")
    draw = ImageDraw.Draw(img)
    margin = 48
    draw.rounded_rectangle(
        (margin, margin, size - margin, size - margin),
        radius=24,
        fill="white",
    )
    draw.rectangle((72, 100, 184, 118), fill="#2962FF")
    draw.rectangle((72, 130, 160, 148), fill="#2962FF")
    draw.rectangle((72, 160, 140, 178), fill="#2962FF")
    img.save(path, format="ICO", sizes=[(256, 256), (64, 64), (32, 32), (16, 16)])


def main():
    ASSETS.mkdir(exist_ok=True)
    if LOGO.is_file():
        _png_to_ico(LOGO, ICON)
        print(f"Created {ICON} from {LOGO.name}")
        return
    if _is_valid_ico(ICON):
        return
    _placeholder_ico(ICON)
    print(f"Created {ICON}")


if __name__ == "__main__":
    main()
