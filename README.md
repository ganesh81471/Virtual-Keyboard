# ✋ Virtual Air Keyboard

Type in mid-air using just your webcam. No physical keyboard needed — hover your index finger over a key and pinch to press it.

---

## ✨ Features

- **Pinch-to-type** — index tip + thumb tip proximity triggers a keypress
- **Debounce lock** — one press per pinch; fingers must reopen before the next letter
- **Real keystrokes** — types into any focused application via `pynput`
- **Responsive layout** — key grid scales to your webcam resolution
- **Special keys** — Space, Delete (backspace), Clear
- **Output bar** — scrolling text preview at the bottom of the frame
- **Hover glow** — visual feedback when your finger is over a key

---

## 🔧 Requirements

- Python 3.10+ (uses `match` statement)
- Webcam

### Install dependencies

```bash
pip install opencv-python cvzone mediapipe pynput
```

> **Linux users:** `pynput` may need `python3-xlib` or `python3-evdev` depending on your display server.

---

## 🚀 Usage

```bash
python virtual_keyboard.py
```

| Action | Gesture |
|--------|---------|
| **Hover** | Move index fingertip over a key |
| **Type** | Pinch — bring index tip close to thumb tip |
| **Unlock** | Open fingers apart (resets for next letter) |
| **Space** | Pinch the `SPC` key |
| **Backspace** | Pinch `DEL` |
| **Clear all** | Pinch `CLR` |
| **Quit** | Press `q` in the OpenCV window |

---

## 🗂️ Code Structure

```
virtual_keyboard.py
 ├── Constants          — camera resolution, pinch thresholds, colours, layout
 ├── Button             — pos/size/label, hover check, draw (default/hover/pressed)
 ├── build_keyboard()   — computes all button positions from frame dimensions
 ├── get_pinch_distance() — thin wrapper around cvzone findDistance
 └── main()             — capture loop → detect → interact → render
```

Key design decisions:

- **`pinch_locked` flag** replaces the old `counter` int — boolean is clearer.
- **`Button.is_hovered(px, py)`** encapsulates hit-testing so the main loop stays clean.
- **`match`/`case`** (Python 3.10+) replaces chained `if/elif` for special keys.
- **`build_keyboard()` is resolution-aware** — keys recompute if the frame size changes.

---

## 📐 Tuning

Edit the constants at the top of `virtual_keyboard.py`:

| Constant | Default | Effect |
|----------|---------|--------|
| `PINCH_CLOSE_DIST` | `35` px | Lower = needs tighter pinch to type |
| `PINCH_OPEN_DIST` | `55` px | Higher = must open fingers more before next letter |
| `DETECTION_CONF` | `0.7` | Higher = fewer false hand detections |
| `MAX_TEXT_CHARS` | `30` | Characters visible in the output bar |

---

## 💡 Customisation Ideas

- Add a **Numbers row** (`1–9, 0`) above QWERTY
- Swap `pynput` for **clipboard injection** (faster for long words)
- Add **word prediction** using a trie or `pyspellchecker`
- Add a **dwell timer** mode (no pinch needed — just hover long enough)
- Record a **typing sound** SFX per keypress

---

## 📄 License

MIT — use freely, attribution appreciated.
