import argparse
import sys
import time
import cv2
import mediapipe as mp
import cvzone
import requests
import RPi.GPIO as GPIO  # For Raspberry Pi GPIO

from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from datetime import datetime
from utils import visualize

# Telegram setup
TELEGRAM_BOT_TOKEN = '7914335206:AAHcjW6-qzizi5s8SAc7b0QIJKJUrFzC92o'
TELEGRAM_CHAT_ID = '5362827665'
TELEGRAM_COOLDOWN = 3  # Minimum seconds between notifications

# GPIO setup for buzzer
BUZZER_PIN = 18  # GPIO pin for buzzer (change as needed)
BUZZER_COOLDOWN = 2  # 2 second cooldown for buzzer
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZER_PIN, GPIO.OUT)

COUNTER, FPS = 0, 0
START_TIME = time.time()
last_telegram_sent = 0
last_buzzer_activation = 0


def activate_buzzer(duration=0.5):
    """Activate the buzzer for a short duration"""
    GPIO.output(BUZZER_PIN, GPIO.HIGH)
    time.sleep(duration)
    GPIO.output(BUZZER_PIN, GPIO.LOW)


def send_telegram_message(bot_token, chat_id, message):
    current_time = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    message_with_time = f"🚨 Alert Time (UTC): {current_time}\n{message}"
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    data = {"chat_id": chat_id, "text": message_with_time}
    try:
        requests.post(url, data=data, timeout=5)
    except Exception as e:
        print(f"Failed to send Telegram message: {e}")


def run(model: str, max_results: int, score_threshold: float,
        width: int, height: int) -> None:
    global COUNTER, FPS, START_TIME, last_telegram_sent, last_buzzer_activation

    # Fixed camera ID (using camera 0)
    camera_id = 0

    cap = cv2.VideoCapture(camera_id)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
    fps_avg_frame_count = 10

    detection_frame = None
    detection_result_list = []

    def save_result(result: vision.ObjectDetectorResult, unused_output_image: mp.Image, timestamp_ms: int):
        global FPS, COUNTER, START_TIME
        if COUNTER % fps_avg_frame_count == 0:
            FPS = fps_avg_frame_count / (time.time() - START_TIME)
            START_TIME = time.time()
        detection_result_list.append(result)
        COUNTER += 1

    base_options = python.BaseOptions(model_asset_path=model)
    options = vision.ObjectDetectorOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.LIVE_STREAM,
        max_results=max_results,
        score_threshold=score_threshold,
        result_callback=save_result
    )
    detector = vision.ObjectDetector.create_from_options(options)

    try:
        while cap.isOpened():
            success, image = cap.read()
            image = cv2.resize(image, (width, height))
            if not success:
                sys.exit('ERROR: Unable to read from webcam. Please verify your webcam settings.')

            image = cv2.flip(image, 1)
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)
            detector.detect_async(mp_image, time.time_ns() // 1_000_000)

            current_time = time.time()
            fps_text = f'FPS: {FPS:.1f}'
            image = cvzone.putTextRect(
                image, fps_text, (20, 40), scale=2, thickness=2, colorT=(255, 255, 255), colorR=(0, 0, 0),
                font=cv2.FONT_HERSHEY_SIMPLEX
            )[0]

            if detection_result_list:
                detections = detection_result_list[0].detections
                for detection in detections:
                    label = detection.categories[0].category_name if detection.categories else "Unknown"
                    if label.lower() == "person":
                        print(f"Person detected at {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC!")

                        # Handle Telegram notification with cooldown
                        if current_time - last_telegram_sent > TELEGRAM_COOLDOWN:
                            send_telegram_message(
                                TELEGRAM_BOT_TOKEN,
                                TELEGRAM_CHAT_ID,
                                f'🚨 Human detected by {sys.argv[0]}!'
                            )
                            last_telegram_sent = current_time

                        # Handle buzzer with separate cooldown
                        if current_time - last_buzzer_activation > BUZZER_COOLDOWN:
                            activate_buzzer()
                            last_buzzer_activation = current_time

                image = visualize(image, detection_result_list[0])
                detection_frame = image
                detection_result_list.clear()

            if detection_frame is not None:
                cv2.imshow('object_detection', detection_frame)
            else:
                cv2.imshow('object_detection', image)

            if cv2.waitKey(1) == 27:
                break
    finally:
        detector.close()
        cap.release()
        cv2.destroyAllWindows()
        GPIO.cleanup()  # Clean up GPIO on exit


def main():
    parser = argparse.ArgumentParser(
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('--model', required=False, default='efficientdet_lite0.tflite')
    parser.add_argument('--maxResults', required=False, default=5)
    parser.add_argument('--scoreThreshold', required=False, type=float, default=0.5)
    parser.add_argument('--frameWidth', required=False, type=int, default=640)
    parser.add_argument('--frameHeight', required=False, type=int, default=480)
    args = parser.parse_args()

    run(args.model, int(args.maxResults), args.scoreThreshold, args.frameWidth, args.frameHeight)


if __name__ == '__main__':
    main()