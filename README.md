# RocketBlast

I made this game for National Video Game Day in July 2022. I wanted to see if I could fly a rocket with one finger in front of a webcam.

Raise one finger to fire the thruster. Close your fist to get ready for the next boost. Each pair of rocks you clear earns a point, and the more you clear, the faster the cave scrolls.

![RocketBlast gameplay showing the rocket climbing and diving through the gaps](flight.gif)

## Launch

From the project folder, use Python 3.11 and a virtual environment.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python Warbler.py

On Windows, activate with `.venv\Scripts\activate` instead. If you only want keyboard and mouse controls, install `pygame==2.6.1` in place of the full requirements.

## Fly

| Action | Controls |
| --- | --- |
| Launch or boost | Space, left click, or raise one finger |
| Toggle webcam | C |
| Return to the launch screen after a crash | R, click **Try again**, or raise three fingers |
| Pause or resume | P |
| Toggle boost sound | M |

The camera starts off. Press **C** and allow camera access when prompted. Face your palm toward the camera with your fingers pointing up. Either hand works. The counter ignores your thumb.

OpenCV reads the camera locally and MediaPipe tracks the fingertips. The game waits for two matching frames before it accepts a new gesture, so holding one finger up gives you a single boost. Frames stay on your computer and the game doesn't save them.

## A note on the refresh

I kept the original rocket, stars, rocks and jump sound. In a later pass I separated the camera from the flight loop, added the keyboard and mouse controls, and gave the rocket a trail that follows its climb and dive. The best score lasts until you close the game.

[See the original July 2022 version](https://github.com/Taz33m/RocketBlast/tree/806837d939dd52d8711725c801e8501719acac05)
