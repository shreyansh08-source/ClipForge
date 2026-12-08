import os
import sys
import shutil

# Ensure root in path
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from utils.downloader import download_youtube_video

def run_downloader_tests():
    print("=" * 60)
    print("RUNNING PHASE 2A DOWNLOADER TESTS")
    print("=" * 60)

    temp_dir = os.path.join(root_dir, "data", "temp")
    raw_dir = os.path.join(root_dir, "data", "raw")

    # 1. Test malformed/invalid URLs
    print("Test 1: Invalid URL Handling")
    res1 = download_youtube_video("not-a-url", temp_dir, raw_dir)
    print(f"Result: {res1}")
    assert res1["success"] == False
    print("PASS")

    # 2. Test unavailable video
    print("\nTest 2: Unavailable Video Handling")
    res2 = download_youtube_video("https://www.youtube.com/watch?v=invalidid123", temp_dir, raw_dir)
    print(f"Result: {res2}")
    assert res2["success"] == False
    print("PASS")

    # 3. Test overwrite protection (mock file in raw_dir)
    print("\nTest 3: Overwrite Protection")
    os.makedirs(raw_dir, exist_ok=True)
    with open(os.path.join(raw_dir, "test.mp4"), "w") as f: f.write("existing")

    # We don't have a download, just verifying unique path logic which is tested in test_phase2a
    # We can simulate the final move logic here if we wanted but unique_filepath is already verified.
    # Verification:
    from utils.storage import get_unique_filepath
    dest = get_unique_filepath(raw_dir, "test.mp4")
    assert os.path.basename(dest) == "test_1.mp4"
    print("PASS")

    print("\nTests complete.")
    print("=" * 60)

if __name__ == "__main__":
    run_downloader_tests()
