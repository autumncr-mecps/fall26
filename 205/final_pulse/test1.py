import threading
import time

class Tester(threading.Event):
    def __init__(self, event: threading.Event):
        self.event = event
        self.test_val = 0

    def run_test(self):
        while not self._thread.stopped:
            print("here\n")
            self.event.clear()
            time.sleep(1)
            self.test_val += 1
            self.event.set()
    
    def start_test(self):
        self._thread = threading.Thread(target=self.run_test)
        self._thread.stopped = False
        self._thread.start()
