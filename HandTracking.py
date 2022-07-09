"""Read gestures off the game thread so a slow camera can't slow down flight."""

from queue import SimpleQueue
from threading import Event, Thread


def raised_fingers(points):
    # Ignore the thumb so the same gestures work with either hand.
    return sum(points[tip].y < points[tip - 2].y for tip in (8, 12, 16, 20))


class Camera:
    def __init__(self):
        self.actions = SimpleQueue()
        self.status = "Starting camera..."
        self.stop = Event()
        self.thread = Thread(target=self.capture, daemon=True)
        self.thread.start()

    def close(self):
        self.stop.set()
        self.thread.join(timeout=2)

    def capture(self):
        try:
            import cv2
            import mediapipe as mp
        except ImportError:
            self.status = "Install requirements.txt for gestures"
            return

        camera = cv2.VideoCapture(0)
        try:
            with mp.solutions.hands.Hands(max_num_hands=1, model_complexity=0) as hands:
                previous = stable = None
                while not self.stop.is_set():
                    ok, frame = camera.read()
                    if not ok:
                        self.status = "Camera unavailable"
                        return
                    result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                    if not result.multi_hand_landmarks:
                        self.status = "Show your hand"
                        previous = stable = None
                        continue

                    count = raised_fingers(result.multi_hand_landmarks[0].landmark)
                    self.status = f"Fingers: {count}"
                    # Require two matching frames and only fire on a change.
                    if count == previous and count != stable:
                        stable = count
                        if count in (1, 3):
                            self.actions.put(count)
                    previous = count
        finally:
            camera.release()
