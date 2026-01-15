#!/usr/bin/env python3
"""
Example usage of Facelooker library.
"""

from facelooker import Facelooker
from facelooker.models import FaceMotionData
import time
import multiprocessing as mp
import json

def print_stats_thread(data: FaceMotionData):
    print(f"Timestamp: {data.timestamp.time()}")
    print(f"Position: {data.position}")
    print(f"Movements: {data.motions}")
    print(f"Metadata: {json.dumps(data.metadata, indent=4)}")
    print("-" * 30)

    time.sleep(0.1)

def main():
    # Initialize Facelooker
    fl = Facelooker(
        camera_index=0,
        collect_stats=False,
        config_path='custom_config.toml',
        show_window=False,
    )

    # Start capturing
    fl.start()

    print("Facelooker started. Press Ctrl+C to stop.")

    try:
        while True:
            data = fl.get_data()
            if data:
                process = mp.Process(
                    target=print_stats_thread,
                    args=[data]
                )
                process.run()

    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        fl.stop()
        print("Facelooker stopped.")

if __name__ == "__main__":
    main()