import os
import shutil
import re

def sanitize_filename(filename):
    """
    Sanitizes filename to keep only safe characters.
    """
    base, ext = os.path.splitext(filename)
    # Remove unsafe characters
    base = re.sub(r'[^\w\-_.]', '_', base)
    return base + ext.lower()

def get_unique_filepath(directory, filename):
    """
    Handles duplicate filenames by appending a counter suffix.
    """
    safe_name = sanitize_filename(filename)
    base, ext = os.path.splitext(safe_name)
    counter = 1
    dest_path = os.path.join(directory, safe_name)

    while os.path.exists(dest_path):
        dest_path = os.path.join(directory, f"{base}_{counter}{ext}")
        counter += 1

    return dest_path

def save_uploaded_file_chunked(uploaded_file, dest_dir, chunk_size=1024 * 1024):
    """
    Saves an uploaded file (like Streamlit UploadedFile) chunk by chunk
    to prevent memory overload on 4GB RAM systems.
    Returns the path to the saved file, or raises an error.
    """
    os.makedirs(dest_dir, exist_ok=True)
    filename = getattr(uploaded_file, "name", "uploaded_video.mp4")
    dest_path = get_unique_filepath(dest_dir, filename)

    temp_path = dest_path + ".tmp"

    try:
        with open(temp_path, "wb") as f:
            # Check if uploaded_file supports read in chunks
            if hasattr(uploaded_file, "seek"):
                uploaded_file.seek(0)

            while True:
                chunk = uploaded_file.read(chunk_size)
                if not chunk:
                    break
                f.write(chunk)

        # Move temp file to final destination once successfully written
        if os.path.exists(dest_path):
            os.remove(dest_path)
        os.rename(temp_path, dest_path)
        return dest_path

    except Exception as e:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass
        raise RuntimeError(f"Failed to save uploaded file: {str(e)}")

def cleanup_temp_files(temp_dir, max_age_hours=24):
    """
    Cleans up temporary files in temp_dir.
    Only removes files ending in .tmp or .part (yt-dlp default).
    """
    if not os.path.exists(temp_dir):
        return

    for item in os.listdir(temp_dir):
        if item.endswith(".tmp") or item.endswith(".part"):
            item_path = os.path.join(temp_dir, item)
            try:
                if os.path.isfile(item_path):
                    os.remove(item_path)
            except Exception:
                pass
