import os
import sys
import shutil

# Ensure root in path
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from utils.downloader import download_youtube_video

def run_reliability_tests():
    print("=" * 60)
    print("RUNNING PHASE 2A RELIABILITY TESTS (V2)")
    print("=" * 60)

    temp_dir = os.path.join(root_dir, "data", "temp")
    raw_dir = os.path.join(root_dir, "data", "raw")
    os.makedirs(temp_dir, exist_ok=True)
    os.makedirs(raw_dir, exist_ok=True)

    # 1. URL Validation
    print("Test 1: URL Validation")
    res1 = download_youtube_video("invalid-url", temp_dir, raw_dir)
    assert res1["success"] == False
    assert res1["error"] == "Invalid or unsupported YouTube URL."
    print("PASS")

    # 2. Test temp isolation (Ensure shared temp isn't wiped)
    print("\nTest 2: Temp isolation")
    unrelated_file = os.path.join(temp_dir, "unrelated.part")
    with open(unrelated_file, "w") as f: f.write("keep")

    # Should fail due to invalid ID but cleanup shouldn't touch unrelated_file
    download_youtube_video("https://www.youtube.com/watch?v=invalidid123", temp_dir, raw_dir)
    assert os.path.exists(unrelated_file)
    os.remove(unrelated_file)
    print("PASS")

    # 3. Structure consistency
    print("\nTest 3: Structure consistency")
    keys = ["success", "saved_path", "title", "duration", "resolution", "metadata", "error"]
    res3 = download_youtube_video("invalid", temp_dir, raw_dir)
    for k in keys:
        assert k in res3
    print("PASS")

    print("\nTests complete.")
    print("=" * 60)

if __name__ == "__main__":
    run_reliability_tests()
