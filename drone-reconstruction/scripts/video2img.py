"""
Video Frame Extraction Script

Extracts frames from video files for use in COLMAP 3D reconstruction.
Processes all projects in the projects directory, extracting every nth frame
from each video file found in the project's videos/ subdirectory.

Usage:
    python video2img.py --x_frame 30

Expected directory structure:
    projects/
        project_name/
            videos/
                video1.mp4
                video2.MP4
            extracted_frames/  (created automatically)
"""

import cv2
import os
import argparse

def save_image(image, output_dir, video_filename, frame_number):
    """
    Save a single frame as a JPEG image.

    Args:
        image: OpenCV image array (BGR format)
        output_dir: Directory path where the image will be saved
        video_filename: Name of the source video file (used in output filename)
        frame_number: Frame number from the video (used in output filename)
    """
    output_path = os.path.join(output_dir, f"img_{str(video_filename)}_{str(frame_number)}.jpg")
    cv2.imwrite(output_path, image)


def frame_extraction(project_path, frame_interval):
    """
    Extract frames from all video files in a project directory.

    Args:
        project_path: Path to the project directory
        frame_interval: Extract every nth frame (e.g., 30 means every 30th frame)

    Returns:
        None

    Behavior:
        - Skips extraction if videos/ directory doesn't exist
        - Creates extracted_frames/ directory if it doesn't exist
        - Skips extraction if extracted_frames/ already contains files (to avoid mixing projects)
        - Processes all .mp4 and .MP4 files found in videos/ directory
        - Saves extracted frames as img_<video_name>_<frame_number>.jpg
    """
    project_video_folder = os.path.join(project_path, "videos")
    project_image_folder = os.path.join(project_path, "extracted_frames")

    # Check if video folder exists
    if not os.path.isdir(project_video_folder):
        print("No project video files found")
        return

    # Create output directory if it doesn't exist
    if not os.path.isdir(project_image_folder):
        print("Creating frame extraction folder {}".format(project_image_folder))
        os.mkdir(project_image_folder)

    # Skip if output directory already contains files (prevents mixing different runs)
    if len(os.listdir(project_image_folder)) != 0:
        print("{} is not empty. Skipping to avoid mixing projects.".format(project_image_folder))
        return

    # Get all files and filter for video files
    all_files = os.listdir(project_video_folder)
    print("Files found in project: {}".format(all_files))
    # BUG FIX NOTE: Original code has incorrect logic - fname.endswith('.MP4' or '.mp4')
    # always evaluates to True. Should use tuple: fname.endswith(('.MP4', '.mp4'))
    video_files = [fname for fname in all_files if fname.endswith(('.MP4', '.mp4'))]

    # Process each video file
    for video_filename in video_files:
        print(f"Processing {video_filename}")
        video_path = os.path.join(project_video_folder, video_filename)
        video_capture = cv2.VideoCapture(video_path)

        frame_count = 0
        while True:
            success, frame = video_capture.read()
            frame_count += 1

            # Stop when no more frames
            if not success:
                break

            # Save every nth frame (frame_interval)
            if (frame_count - 1) % frame_interval == 0:
                save_image(frame, project_image_folder, video_filename, frame_count)

        video_capture.release()

    print(f"Finished extracting frames for {project_path}")


if __name__ == '__main__':
    """
    Main entry point for frame extraction script.
    
    Processes all projects found in the projects directory, extracting frames
    from videos in each project's videos/ subdirectory.
    """

    print("Starting frame extraction...")

    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description='Extract frames from video files for COLMAP reconstruction'
    )
    parser.add_argument(
        '--x_frame',
        default=35,
        type=int,
        help='Extract every nth frame (e.g., 30 = extract every 30th frame)'
    )
    args = parser.parse_args()

    # BUG FIX: Original has missing leading "/" which causes incorrect path
    # Should be "/home/drone-reconstruction/projects"
    projects_path = "/home/drone-reconstruction/projects"

    # Get all project directories
    project_names = os.listdir(projects_path)
    print(f"Projects found: {project_names}")

    # Process each project
    for project_name in project_names:
        # Skip hidden files and directories (e.g., .gitkeep)
        if project_name.startswith('.'):
            continue

        print(f"Processing project: {project_name}")
        project_path = os.path.join(projects_path, project_name)

        # Skip if not a directory
        if not os.path.isdir(project_path):
            print(f"Skipping {project_name} (not a directory)")
            continue

        frame_extraction(project_path, args.x_frame)
        print("---------------------------")
