"""
AR: Based on Bless example code found here:
https://github.com/kevincar/bless/blob/master/examples/server.py
"""

import logging
import asyncio
import threading
import time
from max30102.heartrate_monitor import HeartRateMonitor

from bless import (  # type: ignore
    BlessServer,
    BlessGATTCharacteristic,
    GATTCharacteristicProperties,
    GATTAttributePermissions,
)

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(name=__name__)

trigger = asyncio.Event()
hrm_data_event = asyncio.Event()

hrm = HeartRateMonitor(hrm_data_event)
hrm.start_sensor()

def readRequest(characteristic: BlessGATTCharacteristic, **kwargs) -> bytearray:
    logger.debug(f"Reading {characteristic.value}")
    return characteristic.value

# AR: thread for updating the characteristic whenever we get new data from the sensor
def updateCharacteristic():
    global characteristic
    while 'characteristic' not in globals():
        time.sleep(1)
    while True:
        hrm_data_event.wait()
        characteristic.value = f"{hrm.bpm} {hrm.spo2} {hrm.rmssd}"

async def run(loop):
    global characteristic
    trigger.clear()
    # Instantiate the server
    my_service_name = "Heartbeat Service"
    server = BlessServer(name=my_service_name, loop=loop)
    server.read_request_func = readRequest

    # Add Service
    hr_service = "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
    await server.add_new_service(hr_service)

    # Add a Characteristic to the service
    hr_characteristic = "e33baffb-ce8e-4640-b038-b9aa832bf37f"
    char_flags = (
        GATTCharacteristicProperties.read
        | GATTCharacteristicProperties.indicate
    )
    permissions = GATTAttributePermissions.readable
    await server.add_new_characteristic(
        hr_service, hr_characteristic, char_flags, None, permissions
    )

    characteristic = server.get_characteristic(hr_characteristic)
    logger.debug(characteristic)
    await server.start()

# start monitoring data from the heart rate sensor
hrm_data_thread = threading.Thread(target=updateCharacteristic)
hrm_data_thread.start()

loop = asyncio.new_event_loop()
loop.run_until_complete(run(loop))
