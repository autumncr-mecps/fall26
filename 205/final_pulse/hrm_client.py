# sudo rfcomm watch hci0
import serial

serial_port = serial.Serial("/dev/rfcomm0")

while(1):
    data = serial_port.readline().decode("utf-8").split()
    bpm = float(data[0])
    spo2 = float(data[1])
    rmssd = float(data[2])
    print(f"BPM: {bpm:.2f}, SPO2: {spo2:.2f}, RMSSD: {rmssd:.2f}")
