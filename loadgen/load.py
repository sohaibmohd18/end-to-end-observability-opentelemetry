import os
import time
import requests

TARGET = os.getenv("TARGET", "http://service-a:8000/hello")

def main():
    while True:
        try:
            r = requests.get(TARGET, timeout=3)
            print("status", r.status_code)
        except Exception as e:
            print("error", e)
        time.sleep(0.5)

if __name__ == "__main__":
    main()
