import os
import sys

# Ensure root in path
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from utils.downloader import download_youtube_video

def run_reliability_tests():
    print("=" * 60)
    print("RUNNING PHASE 2A RELIABILITY TESTS")
    print("=" * 60)

    temp_dir = os.path.join(root_dir, "data", "temp")
    raw_dir = os.path.join(root_dir, "data", "raw")

    # 1. Test malformed/invalid URLs (MOCKED)
    print("Test 1: URL Validation")
    res1 = download_youtube_video("invalid-url", temp_dir, raw_dir)
    print(f"Result: {res1['error']}")
    assert res1["success"] == False
    assert "error" in res1
    print("PASS")

    # 2. Test incomplete file cleanup (MOCKED Logic)
    # We create a dummy .part file in temp and trigger the download fail
    print("\nTest 2: Cleanup verification")
    dummy_part = os.path.join(temp_dir, "dummy_test_123.part")
    with open(dummy_part, "w") as f: f.write("dummy")

    # Trigger an error by passing a bad URL that might start a session
    res2 = download_youtube_video("https://www.youtube.com/watch?v=invalidid123", temp_dir, raw_dir)
    assert not os.path.exists(dummy_part) # Should be removed by our cleanup
    print("PASS")

    # 3. Test structure consistency on failure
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
