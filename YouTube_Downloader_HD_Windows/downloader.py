import os
import sys
import threading
import queue
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    yt_dlp = None

APP_TITLE = "YouTube Downloader HD"
MAX_HEIGHTS = ["Best available", "2160p (4K)", "1440p (2K)", "1080p (Full HD)", "720p (HD)", "480p", "360p", "240p", "144p"]

class DownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("720x540")
        self.root.minsize(640, 480)
        self.events = queue.Queue()
        self.downloading = False
        self.output_dir = str(Path.home() / "Downloads" / "YouTube Downloads")
        os.makedirs(self.output_dir, exist_ok=True)

        style = ttk.Style()
        try:
            style.theme_use("vista")
        except tk.TclError:
            pass

        main = ttk.Frame(root, padding=18)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="YouTube Downloader HD", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Label(main, text="Download videos you own or have permission to save.", foreground="#555").pack(anchor="w", pady=(2, 16))

        ttk.Label(main, text="YouTube video URL").pack(anchor="w")
        urlrow = ttk.Frame(main)
        urlrow.pack(fill="x", pady=(5, 12))
        self.url_var = tk.StringVar()
        self.url_entry = ttk.Entry(urlrow, textvariable=self.url_var, font=("Segoe UI", 11))
        self.url_entry.pack(side="left", fill="x", expand=True)
        self.fetch_btn = ttk.Button(urlrow, text="Check qualities", command=self.fetch_formats)
        self.fetch_btn.pack(side="left", padx=(8, 0))

        row = ttk.Frame(main)
        row.pack(fill="x", pady=(0, 12))
        ttk.Label(row, text="Video quality").pack(side="left")
        self.quality_var = tk.StringVar(value="Best available")
        self.quality_box = ttk.Combobox(row, textvariable=self.quality_var, values=MAX_HEIGHTS, state="readonly", width=22)
        self.quality_box.pack(side="left", padx=10)
        ttk.Label(row, text="Format").pack(side="left", padx=(18, 0))
        self.format_var = tk.StringVar(value="MP4")
        ttk.Combobox(row, textvariable=self.format_var, values=["MP4", "Original"], state="readonly", width=12).pack(side="left", padx=10)

        ttk.Label(main, text="Save folder").pack(anchor="w")
        folderrow = ttk.Frame(main)
        folderrow.pack(fill="x", pady=(5, 14))
        self.folder_var = tk.StringVar(value=self.output_dir)
        ttk.Entry(folderrow, textvariable=self.folder_var, state="readonly").pack(side="left", fill="x", expand=True)
        ttk.Button(folderrow, text="Browse", command=self.choose_folder).pack(side="left", padx=(8, 0))

        self.download_btn = ttk.Button(main, text="Download video", command=self.start_download)
        self.download_btn.pack(fill="x", ipady=7)

        self.progress = ttk.Progressbar(main, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(18, 5))
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(main, textvariable=self.status_var).pack(anchor="w")
        self.log = tk.Text(main, height=10, wrap="word", state="disabled", font=("Consolas", 9))
        self.log.pack(fill="both", expand=True, pady=(10, 0))

        self.root.after(100, self.process_events)
        if yt_dlp is None:
            self.write_log("yt-dlp is not installed. Run INSTALL.bat first.")

    def write_log(self, message):
        self.log.configure(state="normal")
        self.log.insert("end", message + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.folder_var.get())
        if folder:
            self.folder_var.set(folder)

    def set_busy(self, busy):
        self.downloading = busy
        self.fetch_btn.configure(state="disabled" if busy else "normal")
        self.download_btn.configure(state="disabled" if busy else "normal")

    def fetch_formats(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Missing URL", "Paste a YouTube URL first.")
            return
        if yt_dlp is None:
            messagebox.showerror("Missing package", "Run INSTALL.bat, then reopen the app.")
            return
        self.set_busy(True)
        self.status_var.set("Checking available qualities...")
        threading.Thread(target=self._fetch_worker, args=(url,), daemon=True).start()

    def _fetch_worker(self, url):
        try:
            opts = {"quiet": True, "no_warnings": True, "noplaylist": True}
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
            heights = sorted({f.get("height") for f in info.get("formats", []) if f.get("height")}, reverse=True)
            title = info.get("title", "Video")
            self.events.put(("formats", (title, heights)))
        except Exception as e:
            self.events.put(("error", str(e)))
        finally:
            self.events.put(("busy", False))

    def start_download(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("Missing URL", "Paste a YouTube URL first.")
            return
        if yt_dlp is None:
            messagebox.showerror("Missing package", "Run INSTALL.bat, then reopen the app.")
            return
        folder = self.folder_var.get()
        os.makedirs(folder, exist_ok=True)
        quality = self.quality_var.get()
        fmt = self.format_var.get()
        self.set_busy(True)
        self.progress["value"] = 0
        self.status_var.set("Starting download...")
        threading.Thread(target=self._download_worker, args=(url, folder, quality, fmt), daemon=True).start()

    def _download_worker(self, url, folder, quality, fmt):
        heights = {"2160p (4K)": 2160, "1440p (2K)": 1440, "1080p (Full HD)": 1080,
                   "720p (HD)": 720, "480p": 480, "360p": 360, "240p": 240, "144p": 144}
        max_h = heights.get(quality)
        if max_h:
            video_expr = f"bestvideo[height<={max_h}]+bestaudio/best[height<={max_h}]"
        else:
            video_expr = "bestvideo+bestaudio/best"
        if fmt == "MP4":
            video_expr += "/best[ext=mp4]"
            merge = "mp4"
        else:
            merge = None

        def hook(data):
            if data.get("status") == "downloading":
                total = data.get("total_bytes") or data.get("total_bytes_estimate")
                done = data.get("downloaded_bytes", 0)
                pct = (done / total * 100) if total else 0
                speed = data.get("_speed_str", "")
                eta = data.get("_eta_str", "")
                self.events.put(("progress", (pct, f"Downloading... {pct:.1f}%  {speed}  ETA {eta}")))
            elif data.get("status") == "finished":
                self.events.put(("progress", (100, "Download complete. Processing file...")))

        opts = {
            "format": video_expr,
            "outtmpl": os.path.join(folder, "%(title).180B [%(id)s].%(ext)s"),
            "noplaylist": True,
            "progress_hooks": [hook],
            "windowsfilenames": True,
            "continuedl": True,
            "retries": 5,
            "fragment_retries": 5,
        }
        if merge:
            opts["merge_output_format"] = merge
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])
            self.events.put(("done", "Download finished successfully."))
        except Exception as e:
            self.events.put(("error", str(e)))
        finally:
            self.events.put(("busy", False))

    def process_events(self):
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "busy":
                    self.set_busy(value)
                elif kind == "progress":
                    pct, status = value
                    self.progress["value"] = pct
                    self.status_var.set(status)
                elif kind == "formats":
                    title, heights = value
                    self.status_var.set("Qualities checked.")
                    self.write_log(f"Video: {title}")
                    if heights:
                        self.write_log("Available heights: " + ", ".join(f"{h}p" for h in heights))
                        options = ["Best available"] + [f"{h}p" + (" (Full HD)" if h == 1080 else " (HD)" if h == 720 else " (4K)" if h == 2160 else " (2K)" if h == 1440 else "") for h in heights]
                        self.quality_box.configure(values=options)
                    else:
                        self.write_log("No video quality information was returned.")
                elif kind == "done":
                    self.progress["value"] = 100
                    self.status_var.set(value)
                    self.write_log(value)
                    messagebox.showinfo("Complete", value)
                elif kind == "error":
                    self.status_var.set("An error occurred.")
                    self.write_log("ERROR: " + value)
                    messagebox.showerror("Download error", value)
        except queue.Empty:
            pass
        self.root.after(100, self.process_events)

def main():
    root = tk.Tk()
    DownloaderApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
