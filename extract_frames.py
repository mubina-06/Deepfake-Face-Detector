"""
PHASE 3: Extract frames from videos for dataset building.
Usage:
    python extract_frames.py --video path/to/video.mp4 --label fake --out frames/
"""
import cv2
import os
import argparse

def extract_frames(video_path, output_dir, label, max_frames=300):
    os.makedirs(os.path.join(output_dir, label), exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    count = 0

    while count < max_frames:
        ret, frame = cap.read()
        if not ret:
            break
        out_path = os.path.join(output_dir, label, f"frame_{count}.jpg")
        cv2.imwrite(out_path, frame)
        count += 1

    cap.release()
    print(f"Extracted {count} frames → {output_dir}/{label}/")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True, help="Path to input video")
    parser.add_argument("--label", required=True, choices=["real", "fake"])
    parser.add_argument("--out", default="frames", help="Output directory")
    parser.add_argument("--max", type=int, default=300)
    args = parser.parse_args()

    extract_frames(args.video, args.out, args.label, args.max)
