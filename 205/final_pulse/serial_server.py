import serial
import time

serial_port = serial.Serial("/dev/rfcomm0")
#serial_port.open()
count = 0

while(1):
    time.sleep(1)
    barr = bytearray(f"hello {count}", "utf-8")
    serial_port.write(barr)
    count += 1
