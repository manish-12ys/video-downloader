

# Social Media Video Downloader

A simple Streamlit web app to download videos from social media links supported by yt-dlp.

## Features
- Paste a social media video URL
- Choose from available video formats
- Download the video

## How to Run (uv only)
1. Install uv (one-time):
   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
2. Sync dependencies and create a virtual environment:
   ```bash
   uv sync
   ```
3. Start the app:
   ```bash
   uv run streamlit run app.py
   ```

## Notes
- Works with public URLs supported by yt-dlp extractors.
- For YouTube links, installing a JavaScript runtime (node, deno, or bun) improves reliability and available formats.
- If a download fails with HTTP 416, try another quality option and retry (the app now forces fresh downloads instead of resume).
- For some high-resolution formats, yt-dlp may need FFmpeg to merge video and audio into one file.


