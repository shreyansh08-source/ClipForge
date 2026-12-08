import subprocess
import json
import os
import sys

# Ensure the root directory is in sys.path to import ffmpeg_config
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

import ffmpeg_config

def get_video_metadata(file_path):
    """
    Extracts metadata from a video file using ffprobe.
    Returns a dictionary with validation status and metadata details.
    """
    ffprobe_path = ffmpeg_config.get_ffprobe_path()

    if not os.path.exists(file_path):
        return {"valid": False, "error": "File not found"}

    cmd = [
        ffprobe_path,
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        file_path
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)

        metadata = {
            "valid": True,
            "format": data.get("format", {}).get("format_long_name"),
            "duration": float(data.get("format", {}).get("duration", 0)),
            "size_bytes": int(data.get("format", {}).get("size", 0)),
            "video_codec": None,
            "audio_codec": None,
            "width": None,
            "height": None,
            "fps": None
        }

        for stream in data.get("streams", []):
            if stream.get("codec_type") == "video" and not metadata["video_codec"]:
                metadata["video_codec"] = stream.get("codec_name")
                metadata["width"] = int(stream.get("width", 0))
                metadata["height"] = int(stream.get("height", 0))
                # Handle frame rate (e.g., "30/1")
                fps_raw = stream.get("avg_frame_rate", "0/0")
                if "/" in fps_raw:
                    num, den = map(int, fps_raw.split("/"))
                    if den > 0:
                        metadata["fps"] = round(num / den, 2)

            elif stream.get("codec_type") == "audio" and not metadata["audio_codec"]:
                metadata["audio_codec"] = stream.get("codec_name")

        # Basic validation check
        if not metadata["video_codec"]:
            return {"valid": False, "error": "No video stream found"}

        return metadata

    except (subprocess.CalledProcessError, json.JSONDecodeError, ValueError) as e:
        return {"valid": False, "error": str(e)}

def is_valid_video(file_path):
    """Simple boolean check for video validity."""
    return get_video_metadata(file_path).get("valid", False)
