# Client-Side Control Program for LilyBot
# Purpose:
# This script runs on a laptop and allows the user to send
# motion commands to the Raspberry Pi Pico W over TCP.
# Keyboard inputs are translated into single-character
# commands that control robot movement wirelessly.
#
# This program confirms that the Pico W operates as a
# standalone embedded system and does not require a USB
# connection during runtime.
import socket  # Provides TCP socket functionality

# Network configuration
# These values specify the Pico W server address and port.
# The IP address must match the one printed by the Pico W
# when it successfully connects to Wi-Fi.
PICO_IP = "172.20.10.4"   # Pico W IP address
PORT = 8080              # TCP port the server is listening on

# send(cmd)
# Purpose:
# Creates a TCP connection to the Pico W, sends a single
# command, and then closes the connection.
# Design choice:
# A new connection is created for each command to keep the
# protocol simple and avoid stale or broken connections.
def send(cmd):
    try:
        # Create a TCP socket
        s = socket.socket()

        # Connect to the Pico W server
        s.connect((PICO_IP, PORT))

        # Send the command as encoded bytes
        s.send(cmd.encode())

        # Close the socket immediately after sending
        s.close()

        # Print confirmation for user feedback
        print("Sent:", cmd)

    except Exception as e:
        # Catch and report any connection or transmission errors
        print("Error:", e)

# User interface initialization
# This output confirms that the program is running and
# informs the user of the available keyboard controls.
print("Control Panel Ready")
print("Commands:")
print("  w = forward")
print("  s = backward")
print("  a = left")
print("  d = right")
print("  x = stop")
print("  q = quit")
# Main input loop
# The program waits for keyboard input, maps each valid
# key to a corresponding robot command, and sends it
# to the Pico W. Invalid inputs are ignored safely.
while True:
    # Read user input and normalize to lowercase
    key = input("> ").lower()

    if key == "w":
        # Forward motion
        send("F")

    elif key == "s":
        # Backward motion
        send("B")

    elif key == "a":
        # Rotate left
        send("L")

    elif key == "d":
        # Rotate right
        send("R")

    elif key == "x":
        # Stop all motor motion
        send("S")

    elif key == "q":
        # Exit the control program
        break

    else:
        # Handle unrecognized input safely
        print("Unknown command")
