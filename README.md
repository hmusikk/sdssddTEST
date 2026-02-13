# WPLACE Auto Painter

Simple automation helper that samples the on-screen pixel color, switches to the color picker, clicks the matching palette swatch, and paints with the spacebar.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

1. Open WPLACE with the BLUE MARBLE overlay.
2. Hover your cursor over the target pixel you want to paint.
3. Press `F8` to trigger one paint cycle.
4. The script will:
   - Read the pixel color under the cursor
   - Press `I`
   - Click the closest palette color (configured)
   - Press `SPACE`

> Update palette coordinates in `config.json` to match your screen.

```bash
python wplace_auto_painter.py --config config.json
```

## Notes
- Coordinates are absolute screen pixels.
- You can run the helper in a loop with `--loop` and `--delay`.
