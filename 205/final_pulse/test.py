import threading
from test1 import Tester

event = threading.Event()
tester = Tester(event)
tester.start_test()

def test1():
    while(1):
        event.wait()
        print(f"hi {tester.test_val}")

thread = threading.Thread(target=test1)
thread.start()
