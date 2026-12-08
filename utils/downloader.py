import os
import sys
import yt_dlp
import shutil
import tempfile
from urllib.parse import urlparse
import re

# Ensure the root directory is in sys.path
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

import ffmpeg_config
from utils.video_info import get_video_metadata
from utils.storage import get_unique_filepath

def is_youtube_url(url):
    """Proper URL validation using parsing and hostname allowlist."""
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname
        if not hostname: return False

        allowed_hosts = [
            "youtube.com", "www.youtube.com", "m.youtube.com",
            "youtu.be", "www.youtu.be", "youtube-nocookie.com"
        ]
        if hostname not in allowed_hosts:
            return False

        if hostname == "youtu.be":
            return len(parsed.path.strip('/')) == 11
        else:
            return "v" in parsed.query or "v" in dict(re.findall(r'(\w+)=(\w+)', parsed.query))
    except:
        return False

def download_youtube_video(url, shared_temp_dir, raw_dir):
    """
    Downloads a YouTube video to a unique temp directory, validates, and moves to raw_dir.
    """
    result = {
        "success": False, "saved_path": None, "title": None,
        "duration": None, "resolution": None, "metadata": None, "error": None
    }

    if not url or not is_youtube_url(url):
        result["error"] = "Invalid or unsupported YouTube URL."
        return result

    os.makedirs(shared_temp_dir, exist_ok=True)
    os.makedirs(raw_dir, exist_ok=True)

    # 1. Create unique working directory
    work_dir = tempfile.mkdtemp(dir=shared_temp_dir)

    try:
        # 2. Setup yt-dlp
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(work_dir, '%(title)s.%(ext)s'),
            'ffmpeg_location': os.path.dirname(ffmpeg_config.get_ffmpeg_path()),
            'quiet': True,
            'js_runtime': 'node'
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = info.get('title', 'downloaded_video')
            downloaded_path = ydl.prepare_filename(info)

            # Handle extension mismatch
            if not os.path.exists(downloaded_path):
                base, _ = os.path.splitext(downloaded_path)
                for ext in ['.mp4', '.mkv', '.webm']:
                    if os.path.exists(base + ext):
                        downloaded_path = base + ext
                        break

        # 3. Validate
        if not downloaded_path or not os.path.exists(downloaded_path):
            result["error"] = "Download failed."
            return result

        meta = get_video_metadata(downloaded_path)
        if not meta["valid"]:
            result["error"] = f"Validation failed: {meta.get('error')}"
            return result

        # 4. Atomic-like move
        final_path = get_unique_filepath(raw_dir, os.path.basename(downloaded_path))
        shutil.move(downloaded_path, final_path)

        result.update({
            "success": True,
            "saved_path": final_path,
            "title": title,
            "duration": meta.get("duration"),
            "resolution": f"{meta.get('width')}x{meta.get('height')}",
            "metadata": meta
        })
        return result

    except Exception as e:
        result["error"] = str(e)
        return result
    finally:
        # 5. Cleanup ONLY the dedicated directory
        if os.path.exists(work_dir):
            shutil.rmtree(work_dir)
