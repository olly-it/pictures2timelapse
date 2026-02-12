# Pictures to Timelapse

This project allows you to create a timelapse video (MP4) from a folder of images, sorted by name.

## Requirements

- Python 3.x installed.
- Required libraries (see `requirements.txt`).

## Installation

1. Clone or download this project.
2. Open the terminal in the project folder.
3. Run the installation script:
   ```bash
   ./install.sh
   ```
   (This will automatically create the virtual environment and install dependencies).

## Usage

1. Start the program:
   ```bash
   ./run.sh
   ```
2. Follow the on-screen instructions:
   - Enter the path to the images folder.
   - Choose how many times to repeat each image (to slow down the video).

**Or** (advanced mode):
You can pass the folder and multiplier directly as arguments:
```bash
./run.sh /path/to/my/images 4
```
*(In this example, each image is repeated 4 times in the video)*.

## Notes
- The video is fixed at **30 FPS**.
- To make the video slower, increase the number of repetitions (e.g., 30 repetitions = 1 second per image).
- The video will have the resolution of the **first image** found.
- The output file will always be named `timelapse.mp4` in the source folder.

