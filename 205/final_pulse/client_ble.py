import asyncio
import time
from bleak import BleakClient
from bleak import BleakScanner

# MAC for server RPi
DEVICE = "88:A2:9E:D4:7D:B9"
CHARACTERISTIC = "e33baffb-ce8e-4640-b038-b9aa832bf37f"
SERVICE = "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
connected = False

async def main():
    async with BleakClient(DEVICE) as client:
        print("found client")
        while True:
            time.sleep(1)
            #print(client.services[0])
            dev_value = await client.read_gatt_char(CHARACTERISTIC)
            print(dev_value)
            #dev_value = struct.unpack('f', dev_value)
            #if last_val != dev_value:
            #    print(f"Heart rate data: {dev_value}")
            #last_val = dev_value;

asyncio.run(main())
