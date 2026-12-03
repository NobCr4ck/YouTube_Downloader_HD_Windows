YOUTUBE DOWNLOADER HD — WINDOWS

REQUIREMENTS
- Windows 10 or Windows 11
- Python 3.10 or newer
- Internet connection
- FFmpeg (recommended for combining separate HD video + audio streams)

INSTALL
1. Extract the ZIP to a normal folder, for example Desktop\YouTube_Downloader_Windows.
2. Install Python from https://www.python.org/downloads/windows/
   During setup, enable "Add python.exe to PATH".
3. Install FFmpeg:
   - Open PowerShell as your normal user.
   - If winget is available, run: winget install Gyan.FFmpeg
   - Close and reopen PowerShell after installation.
4. Double-click INSTALL.bat.
5. Double-click RUN.bat.

USE
1. Paste a YouTube video URL.
2. Click "Check qualities" to inspect available resolutions.
3. Choose Best available, 4K, 2K, 1080p, 720p, etc.
4. Choose MP4 for an MP4 output when available, or Original.
5. Choose a folder and click Download video.

NOTES
- 1080p/1440p/4K may be offered as separate video and audio streams; FFmpeg combines them.
- Actual available quality depends on the source video and your access.
- This tool does not bypass DRM, login restrictions, or paid access.
- Use it only for videos you own, have permission to download, or are otherwise legally entitled to save. Follow YouTube's Terms of Service and applicable law.
- YouTube may change its delivery systems. If downloads stop working, update yt-dlp by running: python -m pip install -U yt-dlp
