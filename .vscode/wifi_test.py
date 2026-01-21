
# Standalone Wi-Fi Connectivity Test for Raspberry Pi Pico 
# Purpose:
# This script is used to verify that the Pico W can: 1. Activate its Wi-Fi interface
# 2. Connect to a specified wireless network
# 3. Successfully obtain an IP address
# This test is run BEFORE starting the TCP command server so 
# that any later communication issues can be isolated to
# socket logic rather than basic network connectivity.
import network   # Provides access to the Pico W Wi-Fi interface
import time      # Used for timeout timing and delays

# Network credentials
# These values specify the wireless network the Pico W
# should connect to. In this project, a personal hotspot
# was used to simplify network configuration.

SSID = "iPhone"        # Name of the Wi-Fi network
PASSWORD = "jjwatson"  # Network password

print("Starting Wi-Fi test...")

# Create a WLAN object in station mode (STA_IF)
# Station mode allows the Pico W to connect to an existing
# Wi-Fi network rather than creating its own access point.
wlan = network.WLAN(network.STA_IF)

# Activate the Wi-Fi interface so it can begin scanning
# and attempting to connect to available networks.
wlan.active(True)

# Attempt to connect to the Wi-Fi network if not already
# connected. This check prevents unnecessary reconnection
# attempts if the Pico W is already online.
if not wlan.isconnected():
    print("Connecting to Wi-Fi...")
    wlan.connect(SSID, PASSWORD)

    # Timeout mechanism:
    # The Pico W will repeatedly check its connection status
    # for a fixed amount of time. If it does not connect
    # within this window, the attempt is considered a failure.
    timeout = 20  # Maximum time to wait for connection (seconds)
    start = time.time()

    while not wlan.isconnected():
        # If the timeout period has been exceeded, stop waiting
        if time.time() - start > timeout:
            print("Wi-Fi connection failed.")
            break

        # Small delay to avoid busy-waiting
        time.sleep(0.5)

# Final connection status check
# If connected, print the assigned IP address.
# This confirms that the Pico W is ready for
# TCP socket communication.
if wlan.isconnected():
    ip = wlan.ifconfig()[0]  # Extract the assigned IP address
    print("Wi-Fi connected!")
    print("IP address:", ip)
else:
    # This message indicates that wireless communication
    # cannot proceed and TCP testing should not be started.
    print("Not connected.")
