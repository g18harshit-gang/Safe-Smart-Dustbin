🗑️ Safe Smart Dustbin Using ESP32

An IoT-based Smart Dustbin built using ESP32 and MicroPython that monitors waste levels, detects smoke and automatically locks the dustbin when it reaches its maximum capacity. It uses Firebase Realtime Database to upload sensor readings and system status.

 🚀 Features

- Waste Level Monitoring: HC-SR04 ultrasonic sensor measures the distance and calculates the dustbin fill percentage.
- Automatic Locking: Servo motor locks the dustbin when the fill level reaches 90%.
- Smoke Detection: MQ-2 sensor monitors smoke levels.
- Buzzer Alert: Automatically activates when the smoke reading exceeds the configured threshold.
- LED Indicators: Five LEDs indicate the dustbin fill level (20%, 40%, 60%, 80% and 100%).
- Firebase Integration: Sends real-time sensor readings and dustbin status to Firebase Realtime Database.
- Optimized Firebase Updates: Reduces unnecessary database requests by uploading data when significant changes occur or at periodic intervals.
- Wi-Fi Connectivity: Connects ESP32 to the internet for cloud-based monitoring.

 🛠️ Hardware Components

| ESP32 Development Board | 1 |
| HC-SR04 Ultrasonic Sensor | 1 |
| MQ-2 Smoke Sensor | 1 |
| SG90 Servo Motor | 1 |
| Buzzer | 1 |
| LEDs | 5 |
| Resistors | As required |
| Jumper Wires | As required |
| Breadboard | 1 |

 🔌 Pin Configuration

| Ultrasonic TRIG | GPIO 5 |
| Ultrasonic ECHO | GPIO 18 |
| Servo Motor | GPIO 13 |
| MQ-2 Analog Output | GPIO 34 |
| Buzzer | GPIO 27 |
| LED 1 (20%) | GPIO 2 |
| LED 2 (40%) | GPIO 4 |
| LED 3 (60%) | GPIO 19 |
| LED 4 (80%) | GPIO 21 |
| LED 5 (100%) | GPIO 26 |

Hardware Safety Notes:
- Use a voltage divider for the HC-SR04 ECHO pin to protect the ESP32's 3.3V GPIO.
- Power the servo using a suitable external 5V supply and connect common GND.
- Ensure the MQ-2 analog output voltage does not exceed 3.3V.
- Use a suitable transistor driver if the buzzer requires more current than an ESP32 GPIO can supply.

 ⚙️ Software Requirements

- MicroPython firmware for ESP32
- Thonny IDE
- Python
- Firebase Realtime Database
- Wi-Fi connection

 🔥 Working Principle

1. The HC-SR04 ultrasonic sensor measures the distance between the sensor and the waste surface.
2. ESP32 calculates the dustbin fill percentage.
3. Five LEDs indicate the current fill level.
4. When the fill level reaches 90%, the servo motor locks the dustbin.
5. The MQ-2 sensor continuously monitors smoke levels.
6. If the smoke reading exceeds the configured threshold, the buzzer activates.
7. ESP32 connects to Firebase through Wi-Fi and uploads sensor readings and system status.
8. Firebase updates are optimized to minimize unnecessary network requests.

 📊 Fill Level Calculation

The fill percentage is calculated using a distance range of 10 cm to 35 cm.

| 35 cm or above | 0% |
| 30 cm | 20% |
| 25 cm | 40% |
| 20 cm | 60% |
| 15 cm | 80% |
| 10 cm or below | 100% |

 ☁️ Firebase Realtime Database

The ESP32 sends the following information to Firebase:

json
{
  "bin": {
    "distance": 20.5,
    "fillPercent": 58.0,
    "smokeValue": 450,
    "status": "Open",
    "buzzer": "Off"
  }
}

Firebase fields:

- `distance` – Measured distance in centimetres.
- `fillPercent` – Calculated waste level.
- `smokeValue` – Analog smoke sensor reading.
- `status` – Dustbin locking status.
- `buzzer` – Buzzer operating status.

 🔧 Configuration and Setup

 1. Install MicroPython

Flash MicroPython firmware onto your ESP32 development board.

 2. Install Thonny IDE

Download and install Thonny IDE.

 3. Configure Wi-Fi and Firebase

Open `config.py` and enter your Wi-Fi credentials and Firebase database URL.

python
WIFI_SSID = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"

FIREBASE_URL = "YOUR_FIREBASE_DATABASE_URL"

 4. Upload the Code

Upload both files to ESP32 using Thonny:

- `main.py`
- `config.py`

 5. Run the Project

Restart ESP32. The program will automatically connect to Wi-Fi, read sensor values, control the servo and buzzer, and update Firebase.

<img width="2398" height="1696" alt="diagram" src="https://github.com/user-attachments/assets/5dcecb0d-6223-4577-b652-7763af59b745" />
 📈 Future Improvements

- Automatic lid opening using an additional proximity sensor.
- Mobile application for remote monitoring.
- Email and notification alerts.
- Waste classification using AI.
- Battery level monitoring.
- Multiple smart dustbin monitoring.
