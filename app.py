import os
import re
import shutil
import yt_dlp

import streamlit as st

# Function to fetch available video formats
def get_available_formats(video_url):
    ydl_opts = {
        "quiet": True,
        "noplaylist": True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=False)  # Fetch info without downloading
            formats = []

            for f in info.get("formats", []):
                if f.get("height") and f.get("vcodec") != "none":
                    ext = (f.get("ext") or "unknown").upper()
                    has_audio = f.get("acodec") not in (None, "none")
                    label_suffix = "" if has_audio else " (audio merged)"
                    format_selector = f["format_id"] if has_audio else f"{f['format_id']}+bestaudio/best"
                    formats.append((f"{ext} - {f['height']}p{label_suffix}", format_selector, int(f["height"])))

            # Fall back to best if extractors do not expose height-based format options.
            if not formats and info.get("format_id"):
                ext = (info.get("ext") or "best").upper()
                height = info.get("height")
                label = f"{ext} - {height}p" if height else f"{ext} - best"
                formats = [(label, info["format_id"], int(height) if height else 0)]

            unique_by_selector = {}
            for label, format_selector, height in formats:
                if format_selector not in unique_by_selector:
                    unique_by_selector[format_selector] = (label, format_selector, height)

            sorted_formats = sorted(unique_by_selector.values(), key=lambda x: x[2], reverse=True)
            return [(label, format_selector) for label, format_selector, _ in sorted_formats]
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return []

# Function to download video in selected quality
def download_social_video(video_url, format_selector):
    has_js_runtime = any(shutil.which(runtime) for runtime in ("node", "deno", "bun"))

    if "youtube.com" in video_url or "youtu.be" in video_url:
        if not has_js_runtime:
            st.warning(
                "No JavaScript runtime found (node/deno/bun). YouTube may fail or offer fewer formats. "
                "Install one runtime for better reliability."
            )

    ydl_opts = {
        "format": format_selector,  # Download user-selected format (with audio merge when needed)
        "quiet": True,
        "noplaylist": True,
        "overwrites": True,
        "continuedl": False,
        "nopart": True,
        "retries": 10,
        "fragment_retries": 10,
        "file_access_retries": 3,
        "outtmpl": "social_video.%(ext)s",
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(video_url, download=True)
            video_file = ydl.prepare_filename(info)

            if os.path.exists(video_file):
                return video_file

            for file_name in os.listdir("."):
                if file_name.startswith("social_video."):
                    return file_name

            return None
    except Exception as e:
        error_msg = str(e)
        if "HTTP Error 416" in error_msg:
            st.error(
                "Download failed with HTTP 416 (invalid range). Retrying from scratch may help. "
                "If it persists, select another quality option."
            )
        else:
            st.error(f"Error: {error_msg}")
        return None

st.title("📹 Social Media Video Downloader")
st.write("Paste a social media video URL below, click 'Enter', choose a resolution, and download.")

# Store URL in session state to persist across reruns
if "video_url" not in st.session_state:
    st.session_state.video_url = ""

video_url = st.text_input("Enter video URL:", value=st.session_state.video_url)
if st.button("Enter"):
    st.session_state.video_url = video_url.strip()  # Save input in session state

def is_valid_url(url):
    return re.match(r"^https?://", url)

if st.session_state.video_url:
    if not is_valid_url(st.session_state.video_url):
        st.warning("Please enter a valid URL starting with http:// or https://")
    else:
        formats = get_available_formats(st.session_state.video_url)

        if formats:
            format_options = [f[0] for f in formats]
            selected_quality = st.selectbox("Select video quality:", format_options)
            format_selector = dict(formats)[selected_quality]

            if any("(audio merged)" in option for option in format_options):
                st.caption("Some high-quality formats are video-only; the app will merge best available audio automatically.")

            if st.button("Download Video"):
                video_file = download_social_video(st.session_state.video_url, format_selector)
                if video_file:
                    st.success("Download complete! Click below to get your video:")
                    output_name = os.path.basename(video_file)
                    with open(video_file, "rb") as f:
                        st.download_button("⬇ Download Video", f, output_name)
                else:
                    st.error("Failed to download video. Please check the URL.")
        else:
            st.warning("No valid video formats found. The URL might not be supported or downloadable.")

st.markdown("<br><p style='text-align: center; color: gray;'>Made with ❤️ using Streamlit</p>", unsafe_allow_html=True)
