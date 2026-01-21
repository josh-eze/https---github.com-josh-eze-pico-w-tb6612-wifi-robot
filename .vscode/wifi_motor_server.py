#  Imports 
# network: handles Wi-Fi connectivity on the Pico W
# socket: used to create a TCP server for receiving commands
# time: used for delays and failsafe timing
# Pin, PWM: used for motor direction and speed control
import network
import socket
import time
from machine import Pin, PWM

# Onboard LED used as a visual indicator for Wi-Fi status
led = Pin("LED", Pin.OUT)

#  Wi-Fi Configuration 
# SSID and password for the wireless network
SSID = "iPhone"
PASSWORD = "jjwatson"

# TCP port that the Pico W will listen on for commands
PORT = 8080

#  Motor Pin Definitions 
# Standby pin for the TB6612 motor driver
STBY_PIN = 14

# Motor A (left motor) control pins
AIN1_PIN = 21
AIN2_PIN = 22
PWMA_PIN = 20

# Motor B (right motor) control pins
BIN1_PIN = 11
BIN2_PIN = 12
PWMB_PIN = 10

#  Motor Setup 
# Standby pin enables or disables the motor driver
STBY = Pin(STBY_PIN, Pin.OUT)

# Direction pins for Motor A
AIN1 = Pin(AIN1_PIN, Pin.OUT)
AIN2 = Pin(AIN2_PIN, Pin.OUT)

# PWM pin for Motor A speed control
PWMA = PWM(Pin(PWMA_PIN))
PWMA.freq(1000)  # Set PWM frequency to 1 kHz

# Direction pins for Motor B
BIN1 = Pin(BIN1_PIN, Pin.OUT)
BIN2 = Pin(BIN2_PIN, Pin.OUT)

# PWM pin for Motor B speed control
PWMB = PWM(Pin(PWMB_PIN))
PWMB.freq(1000)  # Set PWM frequency to 1 kHz

#  Motor Control Functions 
def stop():
    """
    Immediately stops both motors by:
    - Setting PWM duty cycles to zero
    - Turning off all direction pins
    """
    PWMA.duty_u16(0)
    PWMB.duty_u16(0)
    AIN1.off(); AIN2.off()
    BIN1.off(); BIN2.off()

def set_motor_a(fwd: bool, duty: int):
    """
    Controls Motor A (left motor).
    fwd: True for forward, False for backward
    duty: PWM duty cycle (0–65535)
    """
    # Clamp duty cycle to valid range
    duty = max(0, min(65535, duty))

    # If speed is zero, turn motor fully off
    if duty == 0:
        AIN1.off(); AIN2.off()
        PWMA.duty_u16(0)
        return

    # Set motor direction
    if fwd:
        AIN1.on(); AIN2.off()
    else:
        AIN1.off(); AIN2.on()

    # Apply PWM speed
    PWMA.duty_u16(duty)

def set_motor_b(fwd: bool, duty: int):
    """
    Controls Motor B (right motor).
    fwd: True for forward, False for backward
    duty: PWM duty cycle (0-65535)
    """
    duty = max(0, min(65535, duty))

    if duty == 0:
        BIN1.off(); BIN2.off()
        PWMB.duty_u16(0)
        return

    if fwd:
        BIN1.on(); BIN2.off()
    else:
        BIN1.off(); BIN2.on()

    PWMB.duty_u16(duty)

# High-Level Motion Commands 
def forward(speed=45000):
    """Move robot forward by driving both motors forward."""
    set_motor_a(True, speed)
    set_motor_b(True, speed)

def backward(speed=45000):
    """Move robot backward by driving both motors in reverse."""
    set_motor_a(False, speed)
    set_motor_b(False, speed)

def left(speed=45000):
    """
    Rotate robot left in place by:
    - Left motor backward
    - Right motor forward
    """
    set_motor_a(False, speed)
    set_motor_b(True, speed)

def right(speed=45000):
    """
    Rotate robot right in place by:
    - Left motor forward
    - Right motor backward
    """
    set_motor_a(True, speed)
    set_motor_b(False, speed)

#  Wi-Fi Connection 
def wifi_connect():
    """
    Connects the Pico W to the specified Wi-Fi network.
    Turns LED on when connected.
    Returns the WLAN object if successful, otherwise None.
    """
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)

    # LED off means not connected
    led.off()

    if not wlan.isconnected():
        wlan.connect(SSID, PASSWORD)
        t0 = time.time()

        # Wait up to 25 seconds for connection
        while not wlan.isconnected():
            if time.time() - t0 > 25:
                return None
            time.sleep(0.25)

    # LED on indicates successful Wi-Fi connection
    led.on()
    return wlan

# Attempt Wi-Fi connection
wlan = wifi_connect()
if wlan is None:
    print("Wi-Fi failed. Check SSID/password.")
else:
    print("Wi-Fi OK:", wlan.ifconfig()[0])

#  TCP Socket Server Setup 
# Stop motors before enabling driver
stop()
STBY.on()  # Enable TB6612 motor driver

# Bind server to all interfaces on specified port
addr = ("0.0.0.0", PORT)
s = socket.socket()
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(addr)
s.listen(1)

# Timeout allows loop to continue even if no client connects
s.settimeout(1.0)

print("Command server listening on port", PORT)
print("Commands: F,B,L,R,S  |  SPEED n  (0-65535)")

# Default motor speed
speed = 45000

# Timestamp of last received command (used for failsafe)
last_cmd_time = time.time()

#  Main Server Loop 
while True:
    # Failsafe: stop motors if no command received for 2 seconds
    if time.time() - last_cmd_time > 2.0:
        stop()

    try:
        # Accept incoming TCP connection
        conn, client = s.accept()
        conn.settimeout(1.0)

        # Receive up to 128 bytes of data
        data = conn.recv(128)
        conn.close()

        if not data:
            continue

        # Decode and normalize command
        msg = data.decode().strip().upper()
        last_cmd_time = time.time()

        # Interpret command
        if msg == "F":
            forward(speed)
        elif msg == "B":
            backward(speed)
        elif msg == "L":
            left(speed)
        elif msg == "R":
            right(speed)
        elif msg == "S":
            stop()
        elif msg.startswith("SPEED"):
            # Example command: "SPEED 40000"
            parts = msg.split()
            if len(parts) == 2 and parts[1].isdigit():
                speed = max(0, min(65535, int(parts[1])))
                print("Speed set to", speed)
        else:
            # Unknown command will just stop motors for safety
            stop()

    except OSError:
        # This ignores timeout errors and continue looping
        pass

