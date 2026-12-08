import os
import sys
import shutil
import subprocess

# Add project root to sys.path
root_dir = os.path.dirname(os.path.abspath(__file__))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

import ffmpeg_config
from utils.storage import sanitize_filename, get_unique_filepath, save_uploaded_file_chunked, cleanup_temp_files
from utils.video_info import get_video_metadata, is_valid_video

def run_tests():
    print("=" * 60)
    print("RUNNING PHASE 2A MODULE FUNCTIONAL TESTS")
    print("=" * 60)

    # Mock object for chunked upload testing
    class MockUploadedFile:
        def __init__(self, name, content):
            self.name = name
            self._content = content
            self._pos = 0

        def read(self, size=-1):
            if self._pos >= len(self._content):
                return b""
            if size == -1:
                res = self._content[self._pos:]
                self._pos = len(self._content)
                return res
            else:
                res = self._content[self._pos:self._pos + size]
                self._pos += size
                return res

        def seek(self, pos):
            self._pos = pos

    results = {}

    # 1. Test sanitize_filename()
    try:
        t1 = sanitize_filename("my video file (1).mp4")
        t2 = sanitize_filename("video@#$file!2.MKV")
        t3 = sanitize_filename("normal_file.mov")
        assert t1 == "my_video_file__1_.mp4", f"Got {t1}"
        assert t2 == "video___file_2.mkv", f"Got {t2}"
        assert t3 == "normal_file.mov", f"Got {t3}"
        results["1. sanitize_filename"] = "PASS"
    except Exception as e:
        results["1. sanitize_filename"] = f"FAIL: {e}"

    # 2. Test get_unique_filepath()
    try:
        test_dir = os.path.join(root_dir, "data", "temp", "test_storage")
        os.makedirs(test_dir, exist_ok=True)

        # Create a dummy file
        dummy_name = "test.mp4"
        dummy_path = os.path.join(test_dir, dummy_name)
        with open(dummy_path, "wb") as f:
            f.write(b"existing")

        path1 = get_unique_filepath(test_dir, "test.mp4")
        assert os.path.basename(path1) == "test_1.mp4", f"Got {path1}"

        with open(path1, "wb") as f:
            f.write(b"existing 1")

        path3 = get_unique_filepath(test_dir, "test.mp4")
        assert os.path.basename(path3) == "test_2.mp4", f"Got {path3}"

        shutil.rmtree(test_dir)
        results["2. get_unique_filepath"] = "PASS"
    except Exception as e:
        results["2. get_unique_filepath"] = f"FAIL: {e}"

    # 3. Test save_uploaded_file_chunked()
    try:
        test_dir = os.path.join(root_dir, "data", "temp", "test_upload")
        os.makedirs(test_dir, exist_ok=True)

        content = b"ABC123XYZ" * 1000 # ~9KB
        mock_file = MockUploadedFile("test clip #1.mp4", content)

        saved_path = save_uploaded_file_chunked(mock_file, test_dir, chunk_size=1024)

        assert os.path.exists(saved_path), "Saved file missing"
        expected_name = "test_clip__1.mp4"
        actual_name = os.path.basename(saved_path)
        assert actual_name == expected_name, f"Expected {expected_name}, got {actual_name}"

        with open(saved_path, "rb") as f:
            read_content = f.read()

        assert read_content == content, "Content mismatch"

        shutil.rmtree(test_dir)
        results["3. save_uploaded_file_chunked"] = "PASS"
    except Exception as e:
        results["3. save_uploaded_file_chunked"] = f"FAIL: {e}"

    # 4. Test cleanup_temp_files()
    try:
        test_dir = os.path.join(root_dir, "data", "temp", "test_cleanup")
        os.makedirs(test_dir, exist_ok=True)

        f1 = os.path.join(test_dir, "temp1.tmp")
        f2 = os.path.join(test_dir, "temp2.log")
        with open(f1, "w") as f: f.write("t1")
        with open(f2, "w") as f: f.write("t2")

        cleanup_temp_files(test_dir)

        assert not os.path.exists(f1), "temp1.tmp not removed"
        assert os.path.exists(f2), "temp2.log incorrectly removed"

        shutil.rmtree(test_dir)
        results["4. cleanup_temp_files"] = "PASS"
    except Exception as e:
        results["4. cleanup_temp_files"] = f"FAIL: {e}"

    # 5 & 6. Test get_video_metadata() and video validation (Valid & Invalid & Missing)
    try:
        test_dir = os.path.join(root_dir, "data", "temp", "test_video")
        os.makedirs(test_dir, exist_ok=True)

        valid_video_path = os.path.join(test_dir, "sample.mp4")
        ffmpeg_bin = ffmpeg_config.get_ffmpeg_path()

        # Generate a tiny valid 1-second video using FFmpeg colorart
        cmd = [
            ffmpeg_bin,
            "-y",
            "-f", "lavfi",
            "-i", "color=c=blue:s=320x240:d=1",
            "-f", "lavfi",
            "-i", "anullsrc=r=44100:cl=mono",
            "-shortest",
            "-c:v", "libx264",
            "-c:a", "aac",
            valid_video_path
        ]

        subprocess.run(cmd, capture_output=True, check=True)

        # Test valid video metadata
        meta = get_video_metadata(valid_video_path)
        assert meta["valid"] == True, f"Valid video reported invalid: {meta}"
        assert meta["width"] == 320, f"Width incorrect: {meta['width']}"
        assert meta["height"] == 240, f"Height incorrect: {meta['height']}"
        assert meta["video_codec"] == "h264", f"Video codec incorrect: {meta['video_codec']}"
        assert meta["duration"] >= 0.9, f"Duration incorrect: {meta['duration']}"
        assert is_valid_video(valid_video_path) == True

        # Test invalid video (text file renamed or corrupted)
        invalid_video_path = os.path.join(test_dir, "fake.mp4")
        with open(invalid_video_path, "w") as f:
            f.write("This is not a video file.")

        inv_meta = get_video_metadata(invalid_video_path)
        assert inv_meta["valid"] == False, "Invalid video reported valid"
        assert is_valid_video(invalid_video_path) == False

        # Test missing file
        missing_meta = get_video_metadata(os.path.join(test_dir, "nonexistent.mp4"))
        assert missing_meta["valid"] == False, "Missing file reported valid"

        shutil.rmtree(test_dir)
        results["5 & 6. video validation & metadata"] = "PASS"
    except Exception as e:
        results["5 & 6. video validation & metadata"] = f"FAIL: {e}"

    # Print summary
    print("\n" + "=" * 60)
    print("TEST RESULTS SUMMARY")
    print("=" * 60)
    for test_name, res in results.items():
        print(f"{test_name}: {res}")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
