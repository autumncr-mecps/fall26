import asyncio
import time
from bleak import BleakClient
from bleak import BleakScanner

# MAC for server RPi
DEVICE = "88:A2:9E:D4:7D:B9"
CHARACTERISTIC = "e33baffb-ce8e-4640-b038-b9aa832bf37f"
connected = False

async def main():
    foundDevices = await BleakScanner.discover()
    for d in foundDevices:
        print(d.address)
    #last_val = 0
    async with BleakClient(DEVICE) as client:
        print("found client")
        while True:
            time.sleep(1)
            dev_value = await client.read_gatt_char(CHARACTERISTIC)
            print(dev_value)
            #dev_value = struct.unpack('f', dev_value)
            #if last_val != dev_value:
            #    print(f"Heart rate data: {dev_value}")
            #last_val = dev_value;

asyncio.run(main())
