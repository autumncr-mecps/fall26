'''
    LightSwarm Raspberry Pi Logger 
    SwitchDoc Labs 
    December 2020
'''
from __future__ import print_function
from pathlib import Path
from builtins import chr
from builtins import range
import math
import time 
import datetime
from gpiozero import LED, Button
from netifaces import interfaces, ifaddresses, AF_INET
from socket import *
from luma.led_matrix.device import max7219
from luma.core.interface.serial import spi, noop
from luma.core.render import canvas
# imports for mongo
import os
from dotenv import load_dotenv
import pymongo

serial = spi(port=0, device=0, gpio=noop())
device = max7219(serial, rotate=1)

VERSIONNUMBER = 7
# packet type definitions
LIGHT_UPDATE_PACKET = 0
RESET_SWARM_PACKET = 1
CHANGE_TEST_PACKET = 2   # Not Implemented
RESET_ME_PACKET = 3
DEFINE_SERVER_LOGGER_PACKET = 4
LOG_TO_SERVER_PACKET = 5
MASTER_CHANGE_PACKET = 6
BLINK_BRIGHT_LED = 7

# I decided to have the server and the swarms communicate on separate ports.
# With the previous setup, the server was receiving every light update packet
# from every swarm member, which seemed to defeat the purpose of using a
# master/slave architecture for logging to the server.
MYPORT = 2910
SWARMPORT = 2911
SWARMSIZE = 3
LOGLENGTH = 32

# GPIO outputs
reset_button = Button(4)
reset_led = LED(12)
swarm_led = (LED(16), LED(20), LED(21))
swarm_ips = []
master = -1

# logging
start_time = time.time()
data_points = []
master_counts = [0, 0, 0]
master_counts_total = [0, 0, 0]
count = 0

# mongo stuff
load_dotenv()
MONGO_URI = os.getenv('MONGODB_URI')
db_client = pymongo.MongoClient(MONGO_URI)
a5_collection = db_client["UCI"]["CodeRed"]

# UDP Commands and packets
def defineServer(s):
    print("DEFINE_SERVER_LOGGER_PACKET Sent") 
    s.setsockopt(SOL_SOCKET, SO_BROADCAST, 1)

	# get IP address
    for ifaceName in interfaces():
        addresses = [i['addr'] for i in ifaddresses(ifaceName).setdefault(AF_INET, [{'addr':'No IP addr'}] )]
        print('%s: %s' % (ifaceName, ', '.join(addresses)))
  
    # last interface (wlan0) grabbed 
    print(addresses)
    myIP = addresses[0].split('.')
    print(myIP) 

    data = ["" for i in range(8)]
    data[0] = int("F0", 16).to_bytes(1,'little') 
    data[1] = int(DEFINE_SERVER_LOGGER_PACKET).to_bytes(1,'little')
    data[2] = int("FF", 16).to_bytes(1,'little') # swarm id (FF means not part of swarm)
    data[3] = int(VERSIONNUMBER).to_bytes(1,'little')
    data[4] = int(myIP[0]).to_bytes(1,'little') # 1 octet of ip
    data[5] = int(myIP[1]).to_bytes(1,'little') # 2 octet of ip
    data[6] = int(myIP[2]).to_bytes(1,'little') # 3 octet of ip
    data[7] = int(myIP[3]).to_bytes(1,'little') # 4 octet of ip
    mymessage = ''.encode()  	
    s.sendto(mymessage.join(data), ('<broadcast>'.encode(), SWARMPORT))

def resetSwarm(s):
    print("Resetting swarm")
    s.setsockopt(SOL_SOCKET, SO_BROADCAST, 1)

    data = ["" for i in range(8)]
    data[0] = int("F0", 16).to_bytes(1,'little')
    data[1] = int(RESET_SWARM_PACKET).to_bytes(1,'little')
    data[2] = int("FF", 16).to_bytes(1,'little') # swarm id (FF means not part of swarm)
    data[3] = int(VERSIONNUMBER).to_bytes(1,'little')
    data[4] = int(0x00).to_bytes(1,'little')
    data[5] = int(0x00).to_bytes(1,'little')
    data[6] = int(0x00).to_bytes(1,'little')
    data[7] = int(0x00).to_bytes(1,'little')
      	
    mymessage = ''.encode()  	
    s.sendto(mymessage.join(data), ('<broadcast>'.encode(), SWARMPORT))
    print("RESET_SWARM_PACKET Sent") 
    
    # Once we've sent the reset instruction, turn the LED on and sleep for
    # three seconds (to give swarm time to reset)
    reset_led.on()
    for led in swarm_led:
        led.off()

    time.sleep(3)
    reset_led.off()
    startLogFile()

# Calculates the speed of blinking as well as which LED to blink
def calcLogInfo(message, swarmSize, data_points, master_counts, master_counts_total):
    print("Log From SwarmID:",(message[2]))

    logString = ""
    for i in range(0,(message[3])):
        logString += chr((message[i+5]))

    swarmList = logString.split("|")
    # find the master and the average light value across the swarm
    master = -1
    light_val = 0
    for i in range(0, swarmSize):
        swarmElement = swarmList[i].split(",")
        print(swarmElement)
        if (swarmElement[4] == "PR"):
            # Which LED is associated with which IP will depend on their order
            # in the received packet
            if swarmElement[5] not in swarm_ips:
                swarm_ips.append(swarmElement[5])
                print(f"Found new IP: {swarmElement[5]}")
            
            if swarmElement[1] == "1":
                master = swarm_ips.index(swarmElement[5])
                light_val = int(swarmElement[3])
                data_points.append((light_val, master, round(time.time() - start_time)))
                master_counts[master] += 1
                master_counts_total[master] += 1
                global current_log
                log_val = { 
                    "log_id": current_log,
                    "val": light_val,
                    "master": swarm_ips[master].strip(),
                    "time_as_master": master_counts_total[master],
                    "timestamp": round(time.time() - start_time)
                }
                a5_collection.insert_one(log_val)
    
    for led in swarm_led:
        led.off()
    swarm_led[master].on()

    # update the graph
    if len(data_points) > LOGLENGTH:
        removed_point = data_points[0]
        del data_points[0]
        master_counts[removed_point[1]] -= 1
        global count
        if count == 0:
            with canvas(device) as draw:
                for i in range(0, LOGLENGTH, 4):
                    s = slice(i, i + 4)
                    vals = data_points[s]
                    val_avg = (vals[0][0] + vals[1][0] + vals[2][0] + vals[3][0])/4
                    line_height = math.floor((val_avg/4096) * 8);
                    draw.rectangle((i/4, 0, i/4, line_height), fill="white")
        count = (count + 1) % 4

def startLog():
    global current_log
    current_log = datetime.datetime.now().strftime("%m_%d_%Y__%H_%M_%S")

# set up sockets for UDP
s=socket(AF_INET, SOCK_DGRAM)
host = "localhost"
s.bind(("",MYPORT))
s.settimeout(0.1)

print("--------------")
print("LightSwarm Logger")
print("Version ", VERSIONNUMBER)
print("--------------")

# first send out DEFINE_SERVER_LOGGER_PACKET to tell swarm where to send logging information 
defineServer(s)
time.sleep(3)
defineServer(s)
# swarmStatus
swarmStatus = [[0 for x  in range(6)] for x in range(SWARMSIZE)]

# 6 items per swarm item

# 0 - NP  Not present, P = present, TO = time out
# 1 - timestamp of last LIGHT_UPDATE_PACKET received
# 2 - Master or slave status   M S
# 3 - Current Test Item - 0 - CC 1 - Lux 2 - Red 3 - Green  4 - Blue
# 4 - Current Test Direction  0 >=   1 <=
# 5 - IP Address of Swarm
for i in range(0,SWARMSIZE):
	swarmStatus[i][0] = "NP"
	swarmStatus[i][5] = 0

# 300 seconds round
seconds_300_round = time.time() + 300.0

#reset_button.when_pressed = lambda: resetSwarm(s)
startLogFile()

while(1) :
    if reset_button.is_pressed:
        resetSwarm(s)

    if (time.time() >  seconds_300_round):
        print(">>>>doing 300 second task")
        defineServer(s)
        seconds_300_round = time.time() + 300.0	

    try:
        d =  s.recvfrom(1024)
    except TimeoutError:
        continue

    message = d[0]
    addr = d[1]
    if ((message[1]) == LOG_TO_SERVER_PACKET):
        # process the Log Packet
        calcLogInfo(message, SWARMSIZE, data_points, master_counts, master_counts_total)
    else:
        print("error message length = ",len(message))
