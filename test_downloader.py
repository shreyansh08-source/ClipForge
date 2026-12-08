import os
import sys
import shutil

# Ensure the root directory is in sys.path
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from utils.downloader import download_youtube_video
from utils.video_info import get_video_metadata
from utils.storage import get_unique_filepath

def test_downloader():
    print("=" * 60)
    print("TESTING YOUTUBE DOWNLOADER INTEGRATION")
    print("=" * 60)

    temp_dir = os.path.join(root_dir, "data", "temp")
    raw_dir = os.path.join(root_dir, "data", "raw")

    # 1. Test invalid URL
    print("Test 1: Invalid URL Handling")
    res = download_youtube_video("not-a-url", temp_dir)
    print(f"Result: {res}")
    assert res["success"] == False, "Expected failure for invalid URL"
    print("PASS")

    # 2. Test unavailable video (Private/Invalid)
    # Using a known-invalid YouTube ID for testing
    print("\nTest 2: Unavailable Video Handling")
    res = download_youtube_video("https://www.youtube.com/watch?v=invalidid123", temp_dir)
    print(f"Result: {res}")
    assert res["success"] == False, "Expected failure for unavailable video"
    print("PASS")

    print("\nTests complete. Note: Skipping actual download test to conserve RAM and bandwidth.")
    print("=" * 60)

if __name__ == "__main__":
    test_downloader()
