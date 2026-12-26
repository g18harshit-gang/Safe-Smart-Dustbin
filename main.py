# ============================================================
# SAFE SMART DUSTBIN
# ESP32 + MicroPython + Firebase Realtime Database
# ============================================================

import network
import urequests
import time
import gc

from machine import Pin, PWM, ADC

from config import WIFI_SSID, WIFI_PASSWORD, FIREBASE_URL


# ============================================================
# 1. PIN CONFIGURATION
# ============================================================

# Ultrasonic Sensor HC-SR04
TRIG = Pin(5, Pin.OUT)
ECHO = Pin(18, Pin.IN)

# Servo Motor SG90
SERVO = PWM(Pin(13), freq=50)

# MQ-2 Smoke Sensor
SMOKE_ADC = ADC(Pin(34))
SMOKE_ADC.atten(ADC.ATTN_11DB)
SMOKE_ADC.width(ADC.WIDTH_12BIT)

# Buzzer
BUZZER = Pin(27, Pin.OUT)

# LED Indicators
LED_PINS = [
    Pin(2, Pin.OUT),
    Pin(4, Pin.OUT),
    Pin(19, Pin.OUT),
    Pin(21, Pin.OUT),
    Pin(26, Pin.OUT)
]


# ============================================================
# 2. CONFIGURATION
# ============================================================

BIN_MIN_DIST = 10.0
BIN_MAX_DIST = 35.0

LOCK_FILL_LEVEL = 90

SMOKE_THRESHOLD = 1800

SERVO_OPEN_ANGLE = 90
SERVO_LOCK_ANGLE = 0

LOOP_SLEEP = 1.5

# Firebase optimization
FIREBASE_MIN_INTERVAL = 5
FIREBASE_MAX_INTERVAL = 30

FILL_CHANGE_THRESHOLD = 2.0
SMOKE_CHANGE_THRESHOLD = 100

ULTRASONIC_TIMEOUT_US = 30000

# Sensor error handling
MAX_SENSOR_ERRORS = 3


# ============================================================
# 3. INITIALIZATION
# ============================================================

for led in LED_PINS:
    led.off()

BUZZER.off()

wlan = network.WLAN(network.STA_IF)


# ============================================================
# 4. WIFI CONNECTION
# ============================================================

def connect_wifi(timeout=15):

    wlan.active(True)

    if wlan.isconnected():
        return True

    print("Connecting to Wi-Fi...")

    try:
        wlan.disconnect()
    except:
        pass

    try:
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)

        start = time.time()

        while not wlan.isconnected():

            if time.time() - start >= timeout:
                print("Wi-Fi connection failed!")
                return False

            time.sleep(0.5)

        print("Wi-Fi Connected!")
        print("IP Address:", wlan.ifconfig()[0])

        return True

    except Exception as e:

        print("Wi-Fi Error:", e)
        return False


# ============================================================
# 5. ULTRASONIC DISTANCE MEASUREMENT
# ============================================================

def measure_distance():

    try:

        TRIG.value(0)
        time.sleep_us(5)

        TRIG.value(1)
        time.sleep_us(10)

        TRIG.value(0)

        start_wait = time.ticks_us()

        # Wait for Echo HIGH
        while ECHO.value() == 0:

            if time.ticks_diff(
                time.ticks_us(),
                start_wait
            ) > ULTRASONIC_TIMEOUT_US:

                return None

        pulse_start = time.ticks_us()

        # Wait for Echo LOW
        while ECHO.value() == 1:

            if time.ticks_diff(
                time.ticks_us(),
                pulse_start
            ) > ULTRASONIC_TIMEOUT_US:

                return None

        pulse_end = time.ticks_us()

        duration = time.ticks_diff(
            pulse_end,
            pulse_start
        )

        distance = (duration * 0.0343) / 2

        return distance

    except Exception as e:

        print("Ultrasonic Error:", e)
        return None


# ============================================================
# 6. SERVO MOTOR CONTROL
# ============================================================

def set_servo(angle):

    angle = max(0, min(180, angle))

    pulse_us = 500 + (angle / 180.0) * 2000

    duty = int((pulse_us / 20000) * 1023)

    try:
        SERVO.duty(duty)

    except Exception:

        try:
            SERVO.duty_u16(
                int((pulse_us / 20000) * 65535)
            )

        except Exception as e:
            print("Servo Error:", e)


# ============================================================
# 7. SMOKE SENSOR
# ============================================================

def read_smoke():

    try:
        return SMOKE_ADC.read()

    except Exception as e:

        print("Smoke Sensor Error:", e)
        return None


# ============================================================
# 8. FILL LEVEL CALCULATION
# ============================================================

def calculate_fill_percent(distance):

    if distance is None:
        return None

    if distance <= BIN_MIN_DIST:
        return 100.0

    if distance >= BIN_MAX_DIST:
        return 0.0

    fill = 100 - (
        (distance - BIN_MIN_DIST)
        / (BIN_MAX_DIST - BIN_MIN_DIST)
        * 100
    )

    return max(0.0, min(100.0, fill))


# ============================================================
# 9. LED INDICATORS
# ============================================================

def update_leds(fill_percent):

    thresholds = [20, 40, 60, 80, 100]

    for i in range(5):

        if fill_percent >= thresholds[i]:
            LED_PINS[i].on()

        else:
            LED_PINS[i].off()


# ============================================================
# 10. FIREBASE OPTIMIZATION
# ============================================================

last_firebase_time = time.ticks_ms()

last_uploaded = None


def should_upload(payload):

    global last_firebase_time

    now = time.ticks_ms()

    if last_uploaded is None:
        return True

    elapsed = time.ticks_diff(
        now,
        last_firebase_time
    ) / 1000

    # Force update after 30 seconds
    if elapsed >= FIREBASE_MAX_INTERVAL:
        return True

    # Minimum 5-second interval
    if elapsed < FIREBASE_MIN_INTERVAL:
        return False

    # Immediate important state change after minimum interval
    if payload["status"] != last_uploaded["status"]:
        return True

    if payload["buzzer"] != last_uploaded["buzzer"]:
        return True

    # Fill level change
    if abs(
        payload["fillPercent"]
        - last_uploaded["fillPercent"]
    ) >= FILL_CHANGE_THRESHOLD:
        return True

    # Smoke change
    if abs(
        payload["smokeValue"]
        - last_uploaded["smokeValue"]
    ) >= SMOKE_CHANGE_THRESHOLD:
        return True

    return False


def send_to_firebase(payload):

    global last_firebase_time
    global last_uploaded

    if not should_upload(payload):
        return

    if not wlan.isconnected():

        print("Wi-Fi disconnected. Reconnecting...")

        if not connect_wifi():
            return

    response = None

    try:

        gc.collect()

        response = urequests.patch(
            FIREBASE_URL,
            json=payload,
            headers={
                "Content-Type": "application/json"
            }
        )

        if response.status_code == 200:

            print("Firebase Updated Successfully")

            last_firebase_time = time.ticks_ms()

            last_uploaded = payload.copy()

        else:

            print(
                "Firebase HTTP Error:",
                response.status_code
            )

    except Exception as e:

        print("Firebase Error:", e)

    finally:

        if response is not None:

            try:
                response.close()
            except:
                pass

        gc.collect()


# ============================================================
# 11. MAIN PROGRAM
# ============================================================

print("\n================================")
print("     SAFE SMART DUSTBIN")
print("     ESP32 + FIREBASE")
print("================================\n")

connect_wifi()

set_servo(SERVO_OPEN_ANGLE)

sensor_errors = 0

last_status = None

try:

    while True:

        # --------------------------------
        # DISTANCE MEASUREMENT
        # --------------------------------

        dist = measure_distance()

        if dist is None:

            sensor_errors += 1

            print("Ultrasonic Sensor Error!")

            fill_percent = None

        else:

            sensor_errors = 0

            fill_percent = calculate_fill_percent(dist)


        # --------------------------------
        # SMOKE MEASUREMENT
        # --------------------------------

        smoke = read_smoke()

        if smoke is None:
            smoke = 0


        # --------------------------------
        # SMOKE DETECTION
        # --------------------------------

        if smoke > SMOKE_THRESHOLD:

            BUZZER.on()
            buzzer_state = "On"

        else:

            BUZZER.off()
            buzzer_state = "Off"


        # --------------------------------
        # DUSTBIN FILL / LOCK LOGIC
        # --------------------------------

        if fill_percent is None:

            status = "Sensor Error"

            # Preserve last known servo position.
            # After repeated failures, require inspection.
            for led in LED_PINS:
                led.off()

        elif fill_percent >= LOCK_FILL_LEVEL:

            status = "Locked (Full)"

            set_servo(SERVO_LOCK_ANGLE)

            update_leds(fill_percent)

        else:

            status = "Open"

            set_servo(SERVO_OPEN_ANGLE)

            update_leds(fill_percent)


        # --------------------------------
        # FIREBASE DATA
        # --------------------------------

        if fill_percent is not None:

            payload = {

                "distance": round(dist, 2),

                "fillPercent": round(
                    fill_percent, 1
                ),

                "smokeValue": smoke,

                "status": status,

                "buzzer": buzzer_state

            }

            send_to_firebase(payload)


        # --------------------------------
        # SERIAL MONITOR
        # --------------------------------

        if dist is None:

            print(
                "Distance: ERROR | "
                "Smoke: {} | "
                "Status: {} | "
                "Buzzer: {}".format(
                    smoke,
                    status,
                    buzzer_state
                )
            )

        else:

            print(
                "Distance: {:.1f} cm | "
                "Fill: {:.1f}% | "
                "Smoke: {} | "
                "Status: {} | "
                "Buzzer: {}".format(
                    dist,
                    fill_percent,
                    smoke,
                    status,
                    buzzer_state
                )
            )


        time.sleep(LOOP_SLEEP)


except KeyboardInterrupt:

    print("\nProgram stopped manually.")


finally:

    BUZZER.off()

    for led in LED_PINS:
        led.off()

    SERVO.deinit()

    print("Safe Smart Dustbin Shutdown Complete!")