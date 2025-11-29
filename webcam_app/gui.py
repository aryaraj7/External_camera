"""Graphical interface using tkinter with YES/NO buttons.

Click YES: capture an image and save it
Click NO: ask to close / show cancel message
"""

import tkinter as tk
from tkinter import messagebox
from .camera import capture_image, detect_available_cameras
from .storage import save_image

# Preview uses OpenCV frames converted to Pillow ImageTk for display inside tkinter
import cv2
from PIL import Image, ImageTk


def run_app():
    root = tk.Tk()
    root.title("Webcam Capture")
    # Make space for a small live preview above the controls
    root.geometry("480x420")

    label = tk.Label(root, text="Take a photo using your webcam?", font=(None, 12))
    label.pack(pady=(10, 5))

    # Camera device selector
    available_cameras = detect_available_cameras()
    device_frame = tk.Frame(root)
    device_frame.pack(pady=(0, 5))
    device_label = tk.Label(device_frame, text="Camera:", font=(None, 10))
    device_label.pack(side=tk.LEFT, padx=5)
    device_var = tk.StringVar(value=str(available_cameras[0]) if available_cameras else "0")
    device_menu = tk.OptionMenu(device_frame, device_var, *[str(i) for i in available_cameras])
    device_menu.config(width=8)
    device_menu.pack(side=tk.LEFT, padx=5)
    device_info = tk.Label(device_frame, text=f"({len(available_cameras)} found)", font=(None, 9), fg="#666")
    device_info.pack(side=tk.LEFT, padx=5)

    # Live preview area
    preview = tk.Label(root)
    preview.pack(pady=(6, 4))

    # holder for preview state
    cap = None
    current_frame = None
    preview_running = False
    current_device = available_cameras[0] if available_cameras else 0

    def restart_preview():
        """Stop current preview and start with newly selected device."""
        nonlocal current_device, preview_running
        stop_preview()
        try:
            current_device = int(device_var.get())
        except ValueError:
            current_device = 0
        start_preview(device=current_device)

    def start_preview(device: int = 0, width: int = 1280, height: int = 720):
        nonlocal cap, current_frame, preview_running
        if preview_running:
            return
        try:
            cap = cv2.VideoCapture(device)
            if not cap.isOpened():
                cap.open(device)
        except Exception:
            cap = None
            return

        # try to set high resolution for capture quality
        try:
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        except Exception:
            pass

        preview_running = True

        def update():
            nonlocal cap, current_frame, preview_running
            if not preview_running or cap is None:
                return

            ret, frame = cap.read()
            if not ret or frame is None:
                # schedule next attempt
                root.after(100, update)
                return

            # keep current frame to save when YES is pressed (full resolution)
            current_frame = frame

            # convert BGR -> RGB and to PIL image for display (downscale for preview only)
            try:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil = Image.fromarray(rgb)
                # resize to fit preview region (maintain aspect ratio) - display only
                pil.thumbnail((420, 240))
                imgtk = ImageTk.PhotoImage(pil)
                preview.config(image=imgtk)
                # keep a reference to avoid GC
                preview.image = imgtk
            except Exception:
                # ignore conversion errors
                pass

            root.after(40, update)

        update()

    def stop_preview():
        nonlocal cap, preview_running
        preview_running = False
        if cap is not None:
            try:
                cap.release()
            except Exception:
                pass
        cap = None

    # start preview with selected device
    start_preview(device=current_device)

    # bind device selector to restart preview when changed
    device_var.trace('w', lambda *args: restart_preview())

    # frame for buttons
    buttons = tk.Frame(root)
    buttons.pack(pady=5)

    def on_yes():
        # Capture immediately (buttons disabled to avoid double-clicks)
        yes_btn.config(state=tk.DISABLED)
        no_btn.config(state=tk.DISABLED)

        # Use the current preview frame if available so the user sees what will be saved
        messagebox.showinfo("Info", "Capturing current preview image...")
        frame = current_frame
        if frame is None:
            # fallback to camera capture if preview wasn't available
            frame = capture_image(camera_index=current_device)
        if frame is None:
            messagebox.showerror("Error", "Unable to capture an image from the webcam.")
            yes_btn.config(state=tk.NORMAL)
            no_btn.config(state=tk.NORMAL)
            return

        try:
            path = save_image(frame)
            messagebox.showinfo("Saved", f"Image saved to:\n{path}")
        except Exception as exc:
            messagebox.showerror("Error", f"Failed to save image: {exc}")

        yes_btn.config(state=tk.NORMAL)
        no_btn.config(state=tk.NORMAL)

    def on_no():
        # Ask to close or show cancel
        if messagebox.askyesno("Cancel", "Cancel and close the app?"):
            # stop preview and close
            stop_preview()
            root.destroy()
        else:
            messagebox.showinfo("Cancelled", "Action was cancelled.")

    # Make colours consistent and visible across platforms
    yes_btn = tk.Button(buttons, text="YES", width=12, bg="#28a745", fg="white",
                        activebackground="#1e7e34", activeforeground="white",
                        font=(None, 10, 'bold'), command=on_yes)
    no_btn = tk.Button(buttons, text="NO", width=12, bg="#dc3545", fg="white",
                       activebackground="#b02a37", activeforeground="white",
                       font=(None, 10, 'bold'), command=on_no)
    yes_btn.grid(row=0, column=0, padx=12)
    no_btn.grid(row=0, column=1, padx=12)

    def on_close():
        # ensure preview resources are released when the window is closed
        stop_preview()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()
