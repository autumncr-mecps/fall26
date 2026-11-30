import serial
import time

serial_port = serial.Serial("/dev/rfcomm0")
serial_port.open()

while(1):
    data = serial_port.read_until('\n').decode("utf-8")
    print(data)
