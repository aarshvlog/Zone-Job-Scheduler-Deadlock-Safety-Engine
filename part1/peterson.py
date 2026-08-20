"""Race-condition demonstration and Peterson's Algorithm fix."""
import threading
import time

def unsynchronized_once():
    counter = {"value": 100}
    barrier = threading.Barrier(2)

    def subtract():
        barrier.wait()
        value = counter["value"]
        time.sleep(0.002)
        counter["value"] = value - 40

    def add():
        barrier.wait()
        value = counter["value"]
        time.sleep(0.002)
        counter["value"] = value + 25

    t1 = threading.Thread(target=subtract)
    t2 = threading.Thread(target=add)
    t1.start(); t2.start()
    t1.join(); t2.join()
    return counter["value"]

class PetersonLock:
    def __init__(self):
        self.flag = [False, False]
        self.turn = 0

    def acquire(self, me):
        other = 1 - me
        self.flag[me] = True
        self.turn = other
        while self.flag[other] and self.turn == other:
            time.sleep(0)

    def release(self, me):
        self.flag[me] = False

def peterson_once():
    counter = {"value": 100}
    lock = PetersonLock()
    barrier = threading.Barrier(2)

    def subtract():
        barrier.wait()
        lock.acquire(0)
        value = counter["value"]
        time.sleep(0.002)
        counter["value"] = value - 40
        lock.release(0)

    def add():
        barrier.wait()
        lock.acquire(1)
        value = counter["value"]
        time.sleep(0.002)
        counter["value"] = value + 25
        lock.release(1)

    t1 = threading.Thread(target=subtract)
    t2 = threading.Thread(target=add)
    t1.start(); t2.start()
    t1.join(); t2.join()
    return counter["value"]

if __name__ == "__main__":
    print("Unsynchronized race-condition runs:")
    unsafe = [unsynchronized_once() for _ in range(5)]
    for i, value in enumerate(unsafe, 1):
        print(f"Run {i}: {value}")

    print("\nPeterson-protected runs:")
    safe = [peterson_once() for _ in range(5)]
    for i, value in enumerate(safe, 1):
        print(f"Run {i}: {value}")
