
import time
import threading
import urllib.request
from concurrent.futures import ThreadPoolExecutor

URL = "http://127.0.0.1:50846/work?seconds=5"

DURATION_SECONDS = 180
CONCURRENT_REQUESTS = 20

success_count = 0
failure_count = 0
lock = threading.Lock()


def send_load(end_time):
    global success_count, failure_count

    while time.monotonic() < end_time:
        try:
            with urllib.request.urlopen(URL, timeout=12) as response:
                response.read()

                with lock:
                    success_count += 1

        except Exception as error:
            with lock:
                failure_count += 1

            print("Request error:", error)


def main():
    end_time = time.monotonic() + DURATION_SECONDS

    print("Starting CPU load test...")
    print("Target:", URL)
    print("Concurrent workers:", CONCURRENT_REQUESTS)
    print("Duration:", DURATION_SECONDS, "seconds")

    with ThreadPoolExecutor(max_workers=CONCURRENT_REQUESTS) as executor:
        futures = [
            executor.submit(send_load, end_time)
            for _ in range(CONCURRENT_REQUESTS)
        ]

        while time.monotonic() < end_time:
            time.sleep(10)

            with lock:
                print(
                    "Successful requests:", success_count,
                    "| Failed requests:", failure_count
                )

        for future in futures:
            future.result()

    print("\nLoad test completed.")
    print("Total successful requests:", success_count)
    print("Total failed requests:", failure_count)


if __name__ == "__main__":
    main()
