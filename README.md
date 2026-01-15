# Facelooker

Facelooker is a Python library for real-time face capture, detection of facial movements, and recognition of face positions using computer vision.

## Features

- Real-time face capture from camera
- Detection of facial movements (e.g., blinks, smiles)
- Recognition of face positions (straight, left, right, up, down, tilted)
- Thread-safe queue for data storage and retrieval
- Optional real-time visualization with MediaPipe landmarks

## Visualization

To display the camera feed with MediaPipe face landmarks in real-time, set `show_window=True` when initializing:

```python
from facelooker import Facelooker

fl = Facelooker(camera_index=0, show_window=True)
fl.start()

# Your code here

fl.stop()
```

Press 'q' in the window to stop the capture.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/abdielsouza/facelooker.git
   cd facelooker
   ```

2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

   Or install the package:
   ```bash
   pip install .
   ```

## Configuration

Facelooker supports customizable thresholds via a TOML configuration file.

### Default Configuration

Create a `config.toml` file in your project directory:

```toml
[thresholds]
ear_blink = 0.35  # Eye Aspect Ratio threshold for blink detection
mar_smile = 0.3   # Mouth Aspect Ratio threshold for smile detection
yaw_straight = 30.0  # Degrees for straight position (yaw)
pitch_straight = 30.0  # Degrees for straight position (pitch)
```

### Usage with Custom Config

```python
from facelooker import Facelooker

# Use custom config
fl = Facelooker(camera_index=0, config_path='custom_config.toml')
```

See `custom_config.toml` for an example configuration file.

If no config_path is provided, default values are used.

## API
        print(f"Position: {data['position']}")
        print(f"Movements: {data['movements']}")
        print(f"Timestamp: {data['timestamp']}")

# Stop when done
fl.stop()
```

## API

### Facelooker class

- `__init__(camera_index=0, collect_stats=False, config_path=None, show_window=False)`: Initialize with camera index, optional stats collection, config file path, and window display option.
- `start()`: Start the capture thread.
- `stop()`: Stop the capture thread.
- `get_data()`: Get the latest data from the queue. Returns a dict with 'timestamp', 'movements' (list), 'position' (str).
- `print_stats()`: Print collected statistics (if collect_stats=True).

## Requirements

- Python 3.6+
- OpenCV
- MediaPipe
- NumPy

## License

MIT License