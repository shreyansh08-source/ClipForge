import os
import sys
import shutil

# Ensure root in path
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from utils.downloader import is_youtube_url, download_youtube_video
import utils.video_info as video_info
import utils.storage as storage

def run_integration_tests():
    print("=" * 60)
    print("RUNNING FINAL PHASE 2A INTEGRATION TESTS")
    print("=" * 60)

    # 1. URL Validation Tests
    print("Test 1: URL Validation")
    assert is_youtube_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == True
    assert is_youtube_url("https://youtu.be/dQw4w9WgXcQ") == True
    assert is_youtube_url("https://invalid.com/watch?v=dQw4w9WgXcQ") == False
    assert is_youtube_url("https://youtube.com/watch?v=short") == False # ID < 11 chars
    print("PASS")

    # 2. Collision Test
    print("\nTest 2: Destination Collision Preservation")
    raw_dir = os.path.join(root_dir, "data", "raw")
    os.makedirs(raw_dir, exist_ok=True)

    # Create an existing file
    existing_file = os.path.join(raw_dir, "test.mp4")
    with open(existing_file, "w") as f: f.write("keep")

    # Simulate move of a file named "test.mp4"
    dest = storage.get_unique_filepath(raw_dir, "test.mp4")
    assert dest == os.path.join(raw_dir, "test_1.mp4")
    assert os.path.exists(existing_file) # Should NOT have been overwritten
    print("PASS")

    # 3. Temp Directory Isolation Test
    print("\nTest 3: Temp Directory Isolation")
    temp_dir = os.path.join(root_dir, "data", "temp")
    os.makedirs(temp_dir, exist_ok=True)

    # Unrelated file in shared temp dir
    unrelated = os.path.join(temp_dir, "unrelated.part")
    with open(unrelated, "w") as f: f.write("save")

    # Mock download attempt (triggering failure)
    download_youtube_video("https://youtube.com/watch?v=invalidid123", temp_dir, raw_dir)

    # Verify unrelated survived
    assert os.path.exists(unrelated)
    os.remove(unrelated)
    print("PASS")

    print("\nTests complete.")
    print("=" * 60)

if __name__ == "__main__":
    run_integration_tests()
