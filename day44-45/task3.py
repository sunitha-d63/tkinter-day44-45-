import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import requests
import os
from urllib.parse import urlparse
import time

class FileDownloader:
    def __init__(self, root):
        self.root = root
        self.root.title("Multi-threaded File Downloader")
        self.root.geometry("600x400")
        self.root.resizable(False, False)

        self.download_thread = None
        self.stop_download = False
        self.downloading = False

        style = ttk.Style()
        style.configure("TLabel", font=("Arial", 10))
        style.configure("TButton", font=("Arial", 10, "bold"))
        style.configure("Title.TLabel", font=("Arial", 14, "bold"))
        
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        title_label = ttk.Label(main_frame, text="File Downloader", style="Title.TLabel")
        title_label.pack(pady=(0, 20))
        url_frame = ttk.Frame(main_frame)
        url_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(url_frame, text="Download URL:").pack(anchor=tk.W)
        
        self.url_var = tk.StringVar()
        url_entry = ttk.Entry(url_frame, textvariable=self.url_var, width=60)
        url_entry.pack(fill=tk.X, pady=5)
        save_frame = ttk.Frame(main_frame)
        save_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(save_frame, text="Save Location:").pack(anchor=tk.W)
        
        location_frame = ttk.Frame(save_frame)
        location_frame.pack(fill=tk.X, pady=5)
        
        self.save_path_var = tk.StringVar()
        path_entry = ttk.Entry(location_frame, textvariable=self.save_path_var, width=50)
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        browse_btn = ttk.Button(location_frame, text="Browse", command=self.browse_save_location)
        browse_btn.pack(side=tk.RIGHT, padx=(5, 0))

        progress_frame = ttk.Frame(main_frame)
        progress_frame.pack(fill=tk.X, pady=20)
        
        self.progress_var = tk.DoubleVar()
        progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        progress_bar.pack(fill=tk.X, pady=5)
        
        self.status_var = tk.StringVar(value="Ready to download")
        status_label = ttk.Label(progress_frame, textvariable=self.status_var)
        status_label.pack(anchor=tk.CENTER)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        self.download_btn = ttk.Button(button_frame, text="Start Download", command=self.toggle_download)
        self.download_btn.pack(side=tk.LEFT, padx=5)
        
        self.cancel_btn = ttk.Button(button_frame, text="Cancel", command=self.cancel_download, state=tk.DISABLED)
        self.cancel_btn.pack(side=tk.LEFT, padx=5)

        recent_frame = ttk.LabelFrame(main_frame, text="Recent Downloads", padding="10")
        recent_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        columns = ("filename", "size", "status", "time")
        self.download_tree = ttk.Treeview(recent_frame, columns=columns, show="headings", height=5)
        
        self.download_tree.heading("filename", text="Filename")
        self.download_tree.heading("size", text="Size")
        self.download_tree.heading("status", text="Status")
        self.download_tree.heading("time", text="Time")
        
        self.download_tree.column("filename", width=200)
        self.download_tree.column("size", width=100)
        self.download_tree.column("status", width=100)
        self.download_tree.column("time", width=150)
        scrollbar = ttk.Scrollbar(recent_frame, orient=tk.VERTICAL, command=self.download_tree.yview)
        self.download_tree.configure(yscrollcommand=scrollbar.set)
        
        self.download_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.set_default_save_location()
    
    def set_default_save_location(self):
        downloads_path = os.path.join(os.path.expanduser("~"), "Downloads")
        self.save_path_var.set(downloads_path)
    
    def browse_save_location(self):
        directory = filedialog.askdirectory(initialdir=self.save_path_var.get())
        if directory:
            self.save_path_var.set(directory)
    
    def toggle_download(self):
        if not self.downloading:
            self.start_download()
        else:
            self.pause_download()
    
    def start_download(self):
        url = self.url_var.get().strip()
        save_path = self.save_path_var.get().strip()
        
        if not url:
            messagebox.showerror("Error", "Please enter a download URL")
            return
        
        if not save_path:
            messagebox.showerror("Error", "Please select a save location")
            return
        
        if not os.path.exists(save_path):
            messagebox.showerror("Error", "The selected save location does not exist")
            return

        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename:
            filename = "downloaded_file"
        
        full_path = os.path.join(save_path, filename)

        if os.path.exists(full_path):
            result = messagebox.askyesno("File Exists", 
                                        f"The file '{filename}' already exists. Overwrite?")
            if not result:
                return

        self.downloading = True
        self.stop_download = False
        self.download_btn.config(text="Pause Download")
        self.cancel_btn.config(state=tk.NORMAL)
        
        self.download_thread = threading.Thread(
            target=self.download_file, 
            args=(url, full_path),
            daemon=True
        )
        self.download_thread.start()
    
    def pause_download(self):
        self.downloading = False
        self.download_btn.config(text="Resume Download")
        self.status_var.set("Download paused")
    
    def cancel_download(self):
        self.stop_download = True
        self.downloading = False
        self.reset_ui()
        self.status_var.set("Download cancelled")
    
    def download_file(self, url, filepath):
        try:
            with requests.Session() as session:
                response = session.head(url, allow_redirects=True)
                total_size = int(response.headers.get('content-length', 0))
                downloaded_size = 0
                self.progress_var.set(0)
                with session.get(url, stream=True) as r:
                    r.raise_for_status()
                    
                    with open(filepath, 'wb') as f:
                        for chunk in r.iter_content(chunk_size=8192):
                            if self.stop_download:
                                if os.path.exists(filepath):
                                    os.remove(filepath)
                                return
                            
                            if not self.downloading:

                                while not self.downloading and not self.stop_download:
                                    time.sleep(0.1)
                                if self.stop_download:
                                    if os.path.exists(filepath):
                                        os.remove(filepath)
                                    return
                            
                            if chunk:
                                f.write(chunk)
                                downloaded_size += len(chunk)

                                if total_size > 0:
                                    progress = (downloaded_size / total_size) * 100
                                    self.progress_var.set(progress)
                                    self.status_var.set(
                                        f"Downloading: {progress:.1f}% "
                                        f"({downloaded_size//1024}KB / {total_size//1024}KB)"
                                    )
                                else:
                                    self.status_var.set(f"Downloading: {downloaded_size//1024}KB")
    
                self.root.after(0, self.download_completed, filepath, downloaded_size)
                
        except Exception as e:
            self.root.after(0, self.download_failed, str(e))
    
    def download_completed(self, filepath, file_size):
        self.reset_ui()
        self.status_var.set("Download completed successfully")

        filename = os.path.basename(filepath)
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        size_str = f"{file_size//1024}KB" if file_size < 1024*1024 else f"{file_size//(1024*1024)}MB"
        
        self.download_tree.insert("", "end", values=(filename, size_str, "Completed", timestamp))
        
        messagebox.showinfo("Success", f"File downloaded successfully!\n\n{filename}")
    
    def download_failed(self, error_msg):
        self.reset_ui()
        self.status_var.set("Download failed")
        messagebox.showerror("Download Error", f"The download failed:\n{error_msg}")
    
    def reset_ui(self):
        self.downloading = False
        self.stop_download = False
        self.download_btn.config(text="Start Download")
        self.cancel_btn.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = FileDownloader(root)
    root.mainloop()