import cv2
import os
import sys
import time
import numpy as np
from PIL import Image

def get_image_files(directory):
    """
    Scans the directory for image files and returns them sorted by name (alphabetical).
    """
    valid_extensions = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff')
    files = []
    
    print(f"Scanning directory: {directory}")
    
    for f in os.listdir(directory):
        if f.lower().endswith(valid_extensions) and not f.startswith('.'):
            full_path = os.path.join(directory, f)
            files.append(full_path)
            
    # Sort by name (alphabetical order)
    files.sort()
    return files

def resize_and_center_crop(image, target_width, target_height):
    """
    Resizes and center crops an image to match target dimensions.
    Returns a numpy array compatible with OpenCV.
    """
    # Using Pillow for better resizing quality and handling
    img_ratio = image.width / image.height
    target_ratio = target_width / target_height

    if img_ratio > target_ratio:
        # Image is wider than target: resize by height, then crop width
        new_height = target_height
        new_width = int(new_height * img_ratio)
    else:
        # Image is taller than target: resize by width, then crop height
        new_width = target_width
        new_height = int(new_width / img_ratio)

    resized = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
    
    # Center crop
    left = (new_width - target_width) / 2
    top = (new_height - target_height) / 2
    right = (new_width + target_width) / 2
    bottom = (new_height + target_height) / 2
    
    cropped = resized.crop((left, top, right, bottom))
    return cropped

def main():
    print("--- Timelapse Generator (CLI Mode) ---")
    
    # 1. Get parameters
    input_folder = ""
    frame_multiplier = 1
    
    # Case 1: ./run.sh folder [multiplier]
    if len(sys.argv) > 1:
        input_folder = sys.argv[1]
        if len(sys.argv) > 2:
            try:
                frame_multiplier = int(sys.argv[2])
                if frame_multiplier < 1: frame_multiplier = 1
            except ValueError:
                print("Warning: Invalid multiplier. Using default (1).")
    
    # Case 2: Interactive input if folder is missing
    while not input_folder or not os.path.isdir(input_folder):
        if input_folder:
            print(f"Error: The folder '{input_folder}' does not exist or is invalid.")
        
        input_folder = input("Enter the path to the images folder: ").strip()
        input_folder = input_folder.replace("'", "").replace('"', "")
    
    # If multiplier was not passed via CLI, ask for it (optional)
    if len(sys.argv) <= 2:
        mult_input = input("How many times to repeat each frame? (default: 1): ").strip()
        if mult_input.isdigit():
            frame_multiplier = int(mult_input)
            if frame_multiplier < 1: frame_multiplier = 1
    
    # 2. Automatic output configuration
    # Always save as timelapse.mp4 inside the input folder
    save_path = os.path.join(input_folder, "timelapse.mp4")
    
    print(f"\nInput folder: {input_folder}")
    print(f"Frame repetition: {frame_multiplier}x")
    print(f"Output file will be: {save_path}")

    # 3. Scan images
    images = get_image_files(input_folder)
    
    if not images:
        print("[ERROR] No images found in the selected folder.")
        return

    print(f"Found {len(images)} images.")
    
    # 4. Set resolution from first image
    first_image = Image.open(images[0])
    width, height = first_image.size
    print(f"Video resolution set to: {width}x{height} (based on first image)")

    # 5. Initialize VideoWriter
    # Try using 'avc1' (H.264) first as it is more compatible on macOS
    try:
        fourcc = cv2.VideoWriter_fourcc(*'avc1')
    except Exception:
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')

    fps = 30.0
    
    video = cv2.VideoWriter(save_path, fourcc, fps, (width, height))
    
    if not video.isOpened():
        print("\n[WARNING] Codec 'avc1' failed. Retrying with 'mp4v'...")
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        video = cv2.VideoWriter(save_path, fourcc, fps, (width, height))
        
        if not video.isOpened():
             print("[CRITICAL ERROR] Unable to create video file. Check permissions or codec.")
             return

    print(f"VideoWriter initialized correctly: {width}x{height} @ {fps}fps")
    print("Starting frame processing...")
    
    # 6. Processing Loop
    start_time = time.time()
    
    for i, img_path in enumerate(images):
        try:
            pil_img = Image.open(img_path)
            
            # Resize if necessary
            if pil_img.size != (width, height):
                pil_img = resize_and_center_crop(pil_img, width, height)
            
            # Convert for OpenCV (RGB -> BGR)
            open_cv_image = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
            
            # Write the same frame N times
            for _ in range(frame_multiplier):
                video.write(open_cv_image)
            
            # Simple progress bar
            if i % 10 == 0 or i == len(images) - 1:
                percent = (i + 1) * 100 // len(images)
                print(f"Progress: {percent}% ({i+1}/{len(images)})", end='\r')
                
        except Exception as e:
            print(f"\n[ERROR] Skipped file {img_path}: {e}")
            continue

    video.release()
    elapsed = time.time() - start_time
    print(f"\n\n--- COMPLETED in {elapsed:.1f} seconds ---")
    print(f"Video saved in: {save_path}")

if __name__ == "__main__":
    main()
