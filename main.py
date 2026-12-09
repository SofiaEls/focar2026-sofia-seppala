# Sofia's final FoCar Control Code 
# 9.12.2026 

# Let's import the necessary libraries
import network
import time
import socket 
import machine 
import dht 
from umqtt.simple import MQTTClient
from machine import Pin, PWM


# Motor A 
e1 = PWM(Pin(28))
m1 = Pin(27, Pin.OUT)

# Motor B
e2 = PWM(Pin(26))
m2 = Pin(22, Pin.OUT)

# Set PWM frequency to 1000 Hz
e1.freq(1000)
e2.freq(1000)

# Define motor control functions
# Moving forward, backward, left, right and stopping
def forward():
    m1.value(1)
    m2.value(1)
    e1.duty_u16(32767)
    e2.duty_u16(32767)

def reverse():
    m1.value(0)
    m2.value(0)
    e1.duty_u16(32767)
    e2.duty_u16(32767)

def left():
    m1.value(0)
    m2.value(1)
    e1.duty_u16(32767)
    e2.duty_u16(32767)

def right():
    m1.value(1)
    m2.value(0)
    e1.duty_u16(32767)
    e2.duty_u16(32767)

def stop():
    e1.duty_u16(0)
    e2.duty_u16(0)

# Initialize DHT22 sensor and LED
sensor = dht.DHT22(machine.Pin(21))
# Initialize the onboard LED
led = machine.Pin("LED", machine.Pin.OUT)

# Wi-Fi name and password
SSID = 'Sofia'
PASSWORD = 'miumau' # replaced with a placeholder

# Connect to Wi-Fi
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Connecting to Wi-Fi...")
while not wlan.isconnected():
    time.sleep(1)

while not wlan.isconnected():
    time.sleep(1)

# Get the IP address of the Pico W
ip = wlan.ifconfig()[0]
print("IP Address:", ip)

# Connect to MQTT broker
BROKER = "iot.research.hamk.fi"
client = MQTTClient("pico_w_2606460", BROKER, port=1883, keepalive=60)
client.connect()

# Define MQTT topics for temperature and humidity
temperature_topic = b"HAMK/Fo/DTH22/2606460/temperature"
humidity_topic = b"HAMK/Fo/DTH22/2606460/humidity"

# Create HTTP server
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)

print("HTTP server is running...")

# HTML page to be displayed in the browser
while True:
# Wait for a client to connect
    conn,addr = server.accept()
    request = conn.recv(1024).decode()

# Handle HTTP requests and control the car
    if "GET /forward" in request:
        forward()
    elif "GET /reverse" in request:
        reverse()
    elif "GET /left" in request:
        left()
    elif "GET /right" in request:
        right()
    elif "GET /stop" in request:
        stop()
    elif "GET /send" in request:
        sensor.measure()
        temperature = sensor.temperature()
        humidity = sensor.humidity()

    # Publish temperature and humidity to MQTT topics
        client.publish(temperature_topic, str(temperature))
        client.publish(humidity_topic, str(humidity))

        led.on()
        time.sleep(0.5)
        led.off()

# Create HTML page with buttons for controlling the car and measuring temperature and humidity
    html = """
    <html>
    <body> style="text-align: center;">
    <h1>FoCar Control</h1>
    <p> IP Address: """ + ip + """</p>


    <button onpointerdown="fetch('/forward')"
    onpointerup="fetch('/stop')"
    onpointerleave="fetch('/stop')">
    Forward</button>

    <br><br>

    <button onpointerdown="fetch('/left')"
    onpointerup="fetch('/stop')"
    onpointerleave="fetch('/stop')">
    Left</button>

    <button onclick="fetch('/stop')">Stop</button>

    <button onpointerdown="fetch('/right')"
    onpointerup="fetch('/stop')"
    onpointerleave="fetch('/stop')">
    Right</button>

    <br><br>

    <button onpointerdown="fetch('/reverse')"
    onpointerup="fetch('/stop')"
    onpointerleave="fetch('/stop')">
    Reverse</button>

    <br><br>
    <button onclick="fetch('/send')">Measure</button>
    <p id="result"></p>

    </body>
    </html>
    """

# Send the HTML page to the client
    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)

    conn.close()
