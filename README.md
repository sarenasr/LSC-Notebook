# LSC 50 Vision - Sign Language Landmark Extractor

This project extracts landmarks from sign language videos using MediaPipe Holistic.

## Setup

### Prerequisites
- Python 3.8 or higher

### Installation

Since this project lives outside the main Linux partition and you may have space constraints on your main drive, we're using a virtual environment directly in the project directory.

#### Using the Virtual Environment (Recommended)

1. **Activate the virtual environment:**
   ```bash
   source .venv/bin/activate
   ```

2. **Run the script:**
   ```bash
   python sign_language_landmark_extractor.py
   ```

3. **Deactivate when done:**
   ```bash
   deactivate
   ```

#### Fresh Installation

If you need to reinstall or set up on another machine:

```bash
# Create virtual environment
python3 -m venv .venv

# Activate it
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### If you want to use Poetry (when disk space is available)

```bash
# Configure Poetry to use in-project virtual environments
poetry config virtualenvs.in-project true

# Install dependencies
poetry install

# Run the script
poetry run python sign_language_landmark_extractor.py
```

## Project Structure

```
LSC 50 Vision/
├── Videos/               # Input video files organized by sign
│   ├── Gracias/
│   ├── Hola/
│   └── ...
├── Landmarks/            # Output landmark files (auto-created)
│   ├── Gracias/
│   ├── Hola/
│   └── ...
├── sign_language_landmark_extractor.py  # Main script
├── pyproject.toml        # Poetry configuration
├── requirements.txt      # Pip dependencies
└── README.md            # This file
```

## Usage

The script processes all videos in the `Videos/` directory and saves the extracted landmarks to the `Landmarks/` directory, maintaining the same folder structure.

```bash
# Activate virtual environment
source .venv/bin/activate

# Run the script
python sign_language_landmark_extractor.py
```

## Dependencies

- **mediapipe**: For holistic landmark detection (pose, face, hands)
- **opencv-python**: For video processing
- **numpy**: For numerical operations

## Notes

- The script automatically skips already processed videos
- Landmarks are saved as `.npy` files (NumPy arrays)
- Press ESC during processing to stop early
- The script displays the video with landmarks overlaid during processing

## Configuration

You can modify these settings in `sign_language_landmark_extractor.py`:

- `TARGET_FPS`: Target frames per second (default: 30)
- `TARGET_WIDTH`: Target video width (default: 640)
- `TARGET_HEIGHT`: Target video height (default: 480)
- Model complexity and confidence thresholds

