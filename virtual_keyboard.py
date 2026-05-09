"""
Virtual Air Keyboard — OpenCV + CVZone + pynput
Pinch index finger to thumb to type. No physical contact needed.

Controls:
  - Hover index fingertip over a key to highlight it
  - Pinch (index tip close to thumb tip) to press
  - Open fingers apart to unlock for next keypress
  - Press 'q' to quit
"""

import cv2
from cvzone.HandTrackingModule import HandDetector
from pynput.keyboard import Controller

# ──────────────────────────────────────────────
# CONSTANTS
# ──────────────────────────────────────────────
CAM_W, CAM_H      = 1280, 720
DETECTION_CONF    = 0.7
PINCH_CLOSE_DIST  = 35   # pixels — triggers a keypress
PINCH_OPEN_DIST   = 55   # pixels — unlocks for next keypress
MAX_TEXT_CHARS    = 30   # characters shown in the output bar

LAYOUT = [
    ["Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P"],
    ["A", "S", "D", "F", "G", "H", "J", "K", "L", ";"],
    ["Z", "X", "C", "V", "B", "N", "M", ",", ".", "/"],
]

# Colour palette (BGR)
COL_DEFAULT  = (180,  50, 180)
COL_HOVER    = (140,   0, 140)
COL_PRESSED  = (  0, 220,  80)
COL_TEXT     = (255, 255, 255)
COL_BAR_BG   = ( 30,  30,  30)
COL_HINT     = (160, 160, 160)


# ──────────────────────────────────────────────
# BUTTON CLASS
# ──────────────────────────────────────────────
class Button:
    """A single key on the virtual keyboard."""

    def __init__(self, pos: list[int], label: str, size: list[int]):
        self.pos   = pos    # [x, y] top-left
        self.label = label
        self.size  = size   # [w, h]

    def is_hovered(self, px: int, py: int) -> bool:
        x, y = self.pos
        w, h = self.size
        return x < px < x + w and y < py < y + h

    def draw(self, img, hovered: bool = False, pressed: bool = False) -> None:
        x, y = self.pos
        w, h = self.size

        color = COL_PRESSED if pressed else (COL_HOVER if hovered else COL_DEFAULT)

        # Key body
        cv2.rectangle(img, (x, y), (x + w, y + h), color, cv2.FILLED)

        # Hover glow border
        if hovered:
            cv2.rectangle(img, (x - 4, y - 4), (x + w + 4, y + h + 4),
                          COL_TEXT, 2)

        # Centred label
        font_scale = 1.8 if len(self.label) > 1 else 3.5
        thickness  = 2    if len(self.label) > 1 else 3
        (tw, th), _ = cv2.getTextSize(
            self.label, cv2.FONT_HERSHEY_PLAIN, font_scale, thickness
        )
        tx = x + (w - tw) // 2
        ty = y + (h + th) // 2
        cv2.putText(img, self.label, (tx, ty),
                    cv2.FONT_HERSHEY_PLAIN, font_scale, COL_TEXT, thickness)


# ──────────────────────────────────────────────
# KEYBOARD BUILDER
# ──────────────────────────────────────────────
def build_keyboard(img_w: int, img_h: int) -> list[Button]:
    """Compute button positions dynamically from the frame size."""
    btn_w  = img_w // 11
    btn_h  = btn_w
    gap    = max(4, int(btn_w * 0.10))
    buttons: list[Button] = []

    # Alpha rows
    for row_i, row in enumerate(LAYOUT):
        for col_j, key in enumerate(row):
            x = col_j * (btn_w + gap) + gap
            y = row_i * (btn_h + gap) + gap
            buttons.append(Button([x, y], key, [btn_w, btn_h]))

    # Special keys row
    row_y    = 3 * (btn_h + gap) + gap
    space_w  = btn_w * 4 + gap * 3
    del_x    = gap + space_w + gap
    bksp_x   = del_x + btn_w * 2 + gap

    buttons.append(Button([gap,    row_y], "SPC",  [space_w,    btn_h]))
    buttons.append(Button([del_x,  row_y], "DEL",  [btn_w * 2,  btn_h]))
    buttons.append(Button([bksp_x, row_y], "CLR",  [btn_w * 2,  btn_h]))

    return buttons


# ──────────────────────────────────────────────
# HAND UTILITIES
# ──────────────────────────────────────────────
def get_pinch_distance(detector: HandDetector,
                       lm: list, img) -> tuple[float, object]:
    """Return (distance, annotated_img) between thumb tip and index tip."""
    dist, info, img = detector.findDistance(lm[4][:2], lm[8][:2], img)
    return dist, img


# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────
def main() -> None:
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH,  CAM_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)

    detector  = HandDetector(detectionCon=DETECTION_CONF, maxHands=1)
    kb        = Controller()

    buttons: list[Button] = []
    typed_text: str       = ""
    pinch_locked: bool    = False   # True while fingers are still close

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        frame = cv2.flip(frame, 1)
        h, w  = frame.shape[:2]

        # Build buttons once (or rebuild on resize)
        if not buttons or buttons[0].size[0] != w // 11:
            buttons = build_keyboard(w, h)

        # ── Hand detection ──────────────────────────────
        hands, frame = detector.findHands(frame, flipType=False)

        index_pos: tuple[int, int] | None = None
        pinch_dist: float                 = 999.0

        if hands:
            lm = hands[0]["lmList"]
            index_pos = (lm[8][0], lm[8][1])
            pinch_dist, frame = get_pinch_distance(detector, lm, frame)

        # ── Unlock when fingers open ────────────────────
        if pinch_dist > PINCH_OPEN_DIST:
            pinch_locked = False

        # ── Draw buttons & handle interaction ───────────
        for btn in buttons:
            hovered = bool(index_pos and btn.is_hovered(*index_pos))
            pressed = False

            if hovered and pinch_dist < PINCH_CLOSE_DIST and not pinch_locked:
                pressed      = True
                pinch_locked = True   # lock until fingers reopen

                match btn.label:
                    case "SPC":
                        kb.press(" "); kb.release(" ")
                        typed_text += " "
                    case "CLR":
                        typed_text = ""
                    case "DEL":
                        typed_text = typed_text[:-1]
                        kb.press("\b"); kb.release("\b")
                    case _:
                        kb.press(btn.label); kb.release(btn.label)
                        typed_text += btn.label

            btn.draw(frame, hovered=hovered, pressed=pressed)

        # ── Output bar ──────────────────────────────────
        bar_y = h - 80
        cv2.rectangle(frame, (4, bar_y), (w - 4, h - 4),
                      COL_BAR_BG, cv2.FILLED)
        display_text = typed_text[-MAX_TEXT_CHARS:]
        cv2.putText(frame, display_text, (20, h - 30),
                    cv2.FONT_HERSHEY_PLAIN, 3, COL_TEXT, 3)

        # ── Hint overlay ────────────────────────────────
        cv2.putText(frame, "Pinch to type  |  q = quit",
                    (w - 360, h - 90),
                    cv2.FONT_HERSHEY_PLAIN, 1.4, COL_HINT, 1)

        cv2.imshow("Virtual Air Keyboard", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
