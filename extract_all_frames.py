"""
Extract frames from ALL videos in a folder automatically.
Usage:
    python extract_all_frames.py --real path/to/real/videos --fake path/to/fake/videos
"""
import cv2
import os
import argparse

def extract_frames_from_folder(folder_path, label, output_dir="frames", max_frames_per_video=100):
    out_folder = os.path.join(output_dir, label)
    os.makedirs(out_folder, exist_ok=True)

    videos = [f for f in os.listdir(folder_path) if f.endswith(('.mp4', '.avi', '.mov'))]
    
    if not videos:
        print(f"No videos found in {folder_path}")
        return

    total_frames = 0

    for video_name in videos:
        video_path = os.path.join(folder_path, video_name)
        cap = cv2.VideoCapture(video_path)
        count = 0

        print(f"Processing: {video_name}")

        while count < max_frames_per_video:
            ret, frame = cap.read()
            if not ret:
                break
            frame_name = f"{label}_{video_name[:-4]}_frame_{count}.jpg"
            cv2.imwrite(os.path.join(out_folder, frame_name), frame)
            count += 1

        cap.release()
        total_frames += count
        print(f"  → {count} frames extracted")

    print(f"\nDone! Total {label} frames: {total_frames} saved to {out_folder}/")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", required=True, help="Folder containing REAL videos")
    parser.add_argument("--fake", required=True, help="Folder containing FAKE videos")
    parser.add_argument("--max", type=int, default=100, help="Max frames per video (default 100)")
    args = parser.parse_args()

    print("=== Extracting REAL frames ===")
    extract_frames_from_folder(args.real, "real", max_frames_per_video=args.max)

    print("\n=== Extracting FAKE frames ===")
    extract_frames_from_folder(args.fake, "fake", max_frames_per_video=args.max)

    print("\nAll done! Now run: python train.py")
