import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk
import cv2
from image_utils import open_image, count_raindrops

class RaindropApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Raindrop Counter")
        
        self.label_font = ("Helvetica", 14, "bold")
        self.button_font = ("Helvetica", 12)
        self.slider_font = ("Helvetica", 12)
        
        # Load image button
        self.load_btn = tk.Button(master, text="Load Image", command=self.load_image, font=self.button_font)
        self.load_btn.pack(padx=10, pady=10)
        
        # Canvas for image display
        self.canvas = tk.Canvas(master, width=600, height=400)
        self.canvas.pack(padx=10, pady=10)
        
        # Label for count
        self.count_label = tk.Label(master, text="Raindrops: 0", font=self.label_font)
        self.count_label.pack(padx=10, pady=10)
        
        # --- Sliders Frame ---
        sliders_frame = tk.Frame(master)
        sliders_frame.pack(padx=10, pady=10, fill=tk.X)

        # Scale slider
        self.resize_slider = tk.Scale(sliders_frame, from_=0.25, to=1.0, resolution=0.25,
                                      orient=tk.HORIZONTAL, label="Scale",
                                      command=self.update_image, digits=3,
                                      font=self.slider_font, length=200)
        self.resize_slider.set(1.0)
        self.resize_slider.grid(row=0, column=0, padx=10, pady=10)

        # Min size slider
        self.min_size_slider = tk.Scale(sliders_frame, from_=1, to=100,
                                        orient=tk.HORIZONTAL, label="Min Size",
                                        command=self.update_image,
                                        font=self.slider_font, length=200)
        self.min_size_slider.set(10)
        self.min_size_slider.grid(row=0, column=1, padx=10, pady=10)

        # Blur slider
        self.blur_slider = tk.Scale(sliders_frame, from_=1, to=5, orient=tk.HORIZONTAL,
                                    label="Blur Level", command=self.update_image,
                                    font=self.slider_font, length=200)
        self.blur_slider.set(2)
        self.blur_slider.grid(row=1, column=0, padx=10, pady=10)

        # Contour thickness slider
        self.thickness_slider = tk.Scale(sliders_frame, from_=1, to=5, orient=tk.HORIZONTAL,
                                         label="Contour Thickness", command=self.update_image,
                                         font=self.slider_font, length=200)
        self.thickness_slider.set(2)
        self.thickness_slider.grid(row=1, column=1, padx=10, pady=10)
        
        # Internal state
        self.images = {
            1.0: None,
            0.75: None,
            0.5: None,
            0.25: None
        }
        self.tk_img = None
        
    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg")])
        if file_path:
            self.images[1.0] = open_image(file_path)
            self.images[0.75] = cv2.resize(self.images[1.0], (0,0), fx=0.75, fy=0.75)
            self.images[0.5] = cv2.resize(self.images[1.0], (0,0), fx=0.5, fy=0.5)
            self.images[0.25] = cv2.resize(self.images[1.0], (0,0), fx=0.25, fy=0.25)
            self.display_image(self.images[1.0])
            self.update_image()
    
    def update_image(self, event=None):
        if self.images is None:
            return
        
        downsize = self.resize_slider.get()
        img = self.images[downsize]
        min_size = self.min_size_slider.get()
        blur_level = self.blur_slider.get() * 2 - 1
        contour_thickness = self.thickness_slider.get()
        
        try:
            num_drops, overlay = count_raindrops(img, min_size, blur_level, contour_thickness)
            self.count_label.config(text=f"Raindrops: {num_drops}")
            self.display_image(overlay)
        except Exception as e:
            print("Error:", e)
    
    def display_image(self, cv_img):
        # Resize for display
        h, w = cv_img.shape[:2]
        scale = min(600/w, 400/h)
        resized = cv2.resize(cv_img, (int(w*scale), int(h*scale)))
        img_rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(img_rgb)
        self.tk_img = ImageTk.PhotoImage(pil_img)
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.tk_img)

if __name__ == "__main__":
    root = tk.Tk()
    app = RaindropApp(root)
    root.mainloop()
