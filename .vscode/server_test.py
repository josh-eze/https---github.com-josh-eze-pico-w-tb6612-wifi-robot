
# TCP Server Bring-Up Test for Raspberry Pi Pico W
#
# Purpose:
# This script verifies that the Pico W can:
# 1. Connect to a Wi-Fi network
# 2. Create a TCP server socket
# 3. Listen for incoming connections
# 4. Accept a client connection
# 5. Send data back to the client
#
# This test is performed BEFORE adding motor control logic
# to ensure that basic TCP communication works correctly.


import network        # Provides Wi-Fi networking functionality
import socket         # Used to create TCP server sockets
from time import sleep

print("Starting server test...")
# Wi-Fi Setup
# The Pico W connects to a personal hotspot so both the laptop
# and the Pico W are guaranteed to be on the same network.
wlan = network.WLAN(network.STA_IF)
wlan.active(True)

SSID = "iPhone"        # Personal hotspot name
PASSWORD = "jjwatson"  # Hotspot password

wlan.connect(SSID, PASSWORD)

print("Connecting to Wi-Fi...")
while not wlan.isconnected():
    # Wait until Wi-Fi connection is established
    sleep(0.5)

# Once connected, retrieve and display the assigned IP address
ip = wlan.ifconfig()[0]
print("Connected. IP address:", ip)

# TCP Server Setup
# The server listens on port 8080 for incoming client
# connections from the laptop.

# Create a socket address that binds to all interfaces
# on the specified port
addr = socket.getaddrinfo("0.0.0.0", 8080)[0][-1]

# Create a TCP socket
s = socket.socket()

# Bind the socket to the address and port
s.bind(addr)

# Begin listening for incoming connections
s.listen(1)

print("Server listening on port 8080...")

# Main Server Loop
# The server waits for a client to connect, sends a test
# message, and then closes the connection.
while True:
    # Accept an incoming client connection
    cl, addr = s.accept()
    print("Client connected from", addr)

    # Send a test message to the client
    cl.send(b"HELLO FROM PICO\n")

    # Close the client connection
    cl.close()
