import tkinter as tk
from tkinter import ttk, colorchooser

class DrawingCanvas:
    def __init__(self, root):
        self.root = root
        self.root.title("Drawing Canvas")
        self.root.geometry("800x600")

        self.drawing = False
        self.last_x, self.last_y = None, None
        self.brush_color = "black"
        self.brush_size = 2

        main_frame = ttk.Frame(root)
        main_frame.pack(fill=tk.BOTH, expand=True)

        toolbar = ttk.Frame(main_frame)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)

        color_btn = ttk.Button(toolbar, text="Color", command=self.choose_color)
        color_btn.pack(side=tk.LEFT, padx=5)

        ttk.Label(toolbar, text="Brush Size:").pack(side=tk.LEFT, padx=(20, 5))
        self.size_var = tk.StringVar(value="2")
        sizes = [1, 2, 3, 4, 5, 6, 8, 10]
        size_combo = ttk.Combobox(toolbar, textvariable=self.size_var, 
                                 values=sizes, state="readonly", width=5)
        size_combo.pack(side=tk.LEFT, padx=5)
        size_combo.bind("<<ComboboxSelected>>", self.change_brush_size)

        clear_btn = ttk.Button(toolbar, text="Clear Canvas", command=self.clear_canvas)
        clear_btn.pack(side=tk.RIGHT, padx=5)

        self.canvas = tk.Canvas(main_frame, bg="white", cursor="dot")
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=(0, 5))

        self.canvas.bind("<Button-1>", self.start_drawing)
        self.canvas.bind("<B1-Motion>", self.draw)
        self.canvas.bind("<ButtonRelease-1>", self.stop_drawing)
        self.canvas.bind("<Enter>", self.on_enter)
        self.canvas.bind("<Leave>", self.on_leave)

        self.status_var = tk.StringVar(value="Ready to draw")
        status_bar = ttk.Label(root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def choose_color(self):
        color = colorchooser.askcolor(title="Choose brush color", initialcolor=self.brush_color)
        if color[1]:
            self.brush_color = color[1]
            self.status_var.set(f"Selected color: {self.brush_color}")
    
    def change_brush_size(self, event=None):
        self.brush_size = int(self.size_var.get())
        self.status_var.set(f"Brush size: {self.brush_size}px")
    
    def clear_canvas(self):
        self.canvas.delete("all")
        self.status_var.set("Canvas cleared")
    
    def start_drawing(self, event):
        self.drawing = True
        self.last_x, self.last_y = event.x, event.y
        self.status_var.set("Drawing...")
    
    def draw(self, event):
        if self.drawing and self.last_x is not None and self.last_y is not None:
            self.canvas.create_line(self.last_x, self.last_y, event.x, event.y,
                                   width=self.brush_size, fill=self.brush_color,
                                   capstyle=tk.ROUND, smooth=tk.TRUE)
            self.last_x, self.last_y = event.x, event.y
    
    def stop_drawing(self, event):
        self.drawing = False
        self.last_x, self.last_y = None, None
        self.status_var.set("Ready to draw")
    
    def on_enter(self, event):
        self.canvas.config(cursor="dot")
        self.status_var.set("Hovering over canvas - click and drag to draw")
    
    def on_leave(self, event):
        self.canvas.config(cursor="")
        self.status_var.set("Ready to draw")

if __name__ == "__main__":
    root = tk.Tk()
    app = DrawingCanvas(root)
    root.mainloop()