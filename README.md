# AI Human Detection System with Telegram Notifications

A real-time human detection system using computer vision and MediaPipe and a Tensorflowlite model, designed for Raspberry Pi with Telegram notifications and buzzer alerts.

## Features

- Real-time human detection using webcam
- Telegram notifications when humans are detected
- Buzzer alerts for local warning system
- Live FPS counter
- Configurable detection parameters
- GPIO integration for Raspberry Pi

## Prerequisites

### Hardware Requirements
- Raspberry Pi (preferrably raspberry pi 4 and above)
- USB Webcam or Raspberry Pi Camera
- Buzzer (connected to GPIO pin 18 by default)

### Software Requirements
```bash
pip install opencv-python
pip install mediapipe
pip install cvzone
pip install requests
pip install RPi.GPIO
```
#### EXTERNALLY-MANAGED
The EXTERNALLY-MANAGED error can be removed by running the line of code in the file rpi4.txt

### Telegram Setup

#### Getting Your Bot Token
1. Open Telegram and search for `@BotFather`
2. Start a chat with BotFather and send `/newbot`
3. Follow the prompts:
   - Enter a name for your bot
   - Choose a username (must end in 'bot')
4. BotFather will provide a token that looks like this: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`
5. Copy this token and keep it secure

#### Getting Your Chat ID
1. Start a chat with your new bot
2. Send a message to your bot
3. Open this URL in your browser (replace with your bot token):
   ```
   https://api.telegram.org/bot<YourBotToken>/getUpdates
   ```
4. Look for the "chat" object in the response. The "id" field is your chat ID
5. The chat ID will be a number like: `123456789`

#### Update Configuration
Update the following constants in the code:
```python
TELEGRAM_BOT_TOKEN = 'your-bot-token'  # The token from BotFather
TELEGRAM_CHAT_ID = 'your-chat-id'      # The chat ID from getUpdates

## Configuration

The following parameters can be configured via command-line arguments:

- `--model`: Path to the TFLite model file (default: 'efficientdet_lite0.tflite')
- `--maxResults`: Maximum number of detection results (default: 5)
- `--scoreThreshold`: Minimum score threshold for detections (default: 0.5)
- `--frameWidth`: Camera frame width (default: 640)
- `--frameHeight`: Camera frame height (default: 480)

## Usage

Basic usage with default parameters:
```bash
python main.py
```

Custom configuration example:
```bash
python Maindetectioncode.py --model efficientdet_lite0.tflite --maxResults 10 --scoreThreshold 0.6 --frameWidth 1280 --frameHeight 720
```

## Features Details

- **Human Detection**: Uses MediaPipe's object detection to identify humans in the camera feed
- **Telegram Notifications**: Sends alerts with timestamps when humans are detected (3-second cooldown)
- **Buzzer Alerts**: Activates a buzzer when humans are detected (2-second cooldown)
- **Visual Display**: Shows real-time camera feed with detection boxes and FPS counter
- **GPIO Cleanup**: Automatically cleans up GPIO connections on program exit

## Controls

- Press `ESC` to exit the program

## Safety Notes

- Keep your Telegram bot token and chat ID secure
- Ensure proper GPIO connections to avoid hardware damage
- The system is designed for basic surveillance 
