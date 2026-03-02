import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import shutil
from PIL import Image, ImageTk  # Requires: pip install Pillow

# --- Configuration ---
DATA_FILE = "data/spare-parts.json"
IMAGE_DIR = "data/images"

# Categories for the Dropdown
CATEGORIES = ["Membranes", "Pumps", "Filters", "Housings", "Electrical", "Accessories", "Tubing"]

# Ensure directories exist
os.makedirs("data", exist_ok=True)
os.makedirs(IMAGE_DIR, exist_ok=True)

# Initialize JSON if missing
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w') as f:
        json.dump([], f)

class SparePartsManager:
    def __init__(self, root):
        self.root = root
        self.root.title("Spare Parts Manager (Lightweight)")
        self.root.geometry("900x600")
        
        # Data store
        self.products = []
        self.current_index = None
        self.current_image_filename = None # Tracks current image (saved or unsaved)

        # Style
        style = ttk.Style()
        style.theme_use('clam')

        # --- LAYOUT ---
        # 1. Left Panel (List)
        self.left_panel = ttk.Frame(root, padding=10, width=300)
        self.left_panel.pack(side=tk.LEFT, fill=tk.Y)
        
        ttk.Label(self.left_panel, text="Parts Inventory", font=("Arial", 12, "bold")).pack(pady=5)
        
        self.listbox = tk.Listbox(self.left_panel, font=("Arial", 10))
        self.listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        self.listbox.bind('<<ListboxSelect>>', self.on_select)

        # Buttons (Left)
        btn_frame = ttk.Frame(self.left_panel)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="+ New Part", command=self.new_product).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_product).pack(fill=tk.X, pady=2)

        # 2. Right Panel (Form + Preview)
        self.right_panel = ttk.Frame(root, padding=15)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # --- IMAGE PREVIEW AREA (Top Right) ---
        self.img_frame = ttk.LabelFrame(self.right_panel, text="Image Preview", padding=10)
        self.img_frame.pack(side=tk.TOP, fill=tk.X, pady=(0, 10))

        # The Image Label
        self.lbl_image = ttk.Label(self.img_frame, text="No Image Selected", anchor="center")
        self.lbl_image.pack(pady=5)

        # Upload Button
        ttk.Button(self.img_frame, text="Upload / Change Image", command=self.upload_image).pack()

        # --- FORM FIELDS (Bottom Right) ---
        self.form_frame = ttk.Frame(self.right_panel)
        self.form_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Define Variables
        self.vars = {
            "id": tk.StringVar(),
            "name": tk.StringVar(),
            "category": tk.StringVar(),
            "price": tk.StringVar(),
            "old_price": tk.StringVar(),
            "badge": tk.StringVar(),
        }

        # Grid Layout for Inputs
        # Row 0: ID & Category
        ttk.Label(self.form_frame, text="ID:").grid(row=0, column=0, sticky="w")
        ttk.Entry(self.form_frame, textvariable=self.vars["id"], state="readonly", width=10).grid(row=0, column=1, sticky="w", pady=5)
        
        ttk.Label(self.form_frame, text="Category:").grid(row=0, column=2, sticky="e", padx=5)
        self.cat_combo = ttk.Combobox(self.form_frame, textvariable=self.vars["category"], values=CATEGORIES, state="readonly")
        self.cat_combo.grid(row=0, column=3, sticky="w", pady=5)

        # Row 1: Name
        ttk.Label(self.form_frame, text="Part Name:").grid(row=1, column=0, sticky="w")
        ttk.Entry(self.form_frame, textvariable=self.vars["name"], width=40).grid(row=1, column=1, columnspan=3, sticky="we", pady=5)

        # Row 2: Price & Old Price
        ttk.Label(self.form_frame, text="Price:").grid(row=2, column=0, sticky="w")
        ttk.Entry(self.form_frame, textvariable=self.vars["price"], width=15).grid(row=2, column=1, sticky="w", pady=5)

        ttk.Label(self.form_frame, text="Old Price:").grid(row=2, column=2, sticky="e", padx=5)
        ttk.Entry(self.form_frame, textvariable=self.vars["old_price"], width=15).grid(row=2, column=3, sticky="w", pady=5)

        # Row 3: Badge
        ttk.Label(self.form_frame, text="Badge:").grid(row=3, column=0, sticky="w")
        ttk.Entry(self.form_frame, textvariable=self.vars["badge"], width=20).grid(row=3, column=1, sticky="w", pady=5)

        # Row 4: Description
        ttk.Label(self.form_frame, text="Description:").grid(row=4, column=0, sticky="nw", pady=5)
        self.txt_desc = tk.Text(self.form_frame, height=5, width=40, font=("Arial", 10))
        self.txt_desc.grid(row=4, column=1, columnspan=3, sticky="we", pady=5)

        # Save Button
        ttk.Button(self.right_panel, text="SAVE PART", command=self.save_product).pack(fill=tk.X, pady=10)

        # Initial Load
        self.load_data()

    # ==========================
    # LOGIC: DATA HANDLING
    # ==========================
    def load_data(self):
        try:
            with open(DATA_FILE, 'r') as f:
                self.products = json.load(f)
            self.refresh_list()
        except Exception as e:
            self.products = []
            messagebox.showerror("Error", str(e))

    def refresh_list(self):
        self.listbox.delete(0, tk.END)
        for p in self.products:
            self.listbox.insert(tk.END, f"{p['id']} - {p['name']}")

    # ==========================
    # LOGIC: SELECTION & PREVIEW
    # ==========================
    def on_select(self, event):
        selection = self.listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        self.current_index = index
        data = self.products[index]

        # 1. Fill Fields
        self.vars["id"].set(data.get("id"))
        self.vars["name"].set(data.get("name"))
        self.vars["category"].set(data.get("category", ""))
        self.vars["price"].set(data.get("price"))
        self.vars["old_price"].set(data.get("old_price") if data.get("old_price") else "")
        self.vars["badge"].set(data.get("badge") if data.get("badge") else "")
        
        self.txt_desc.delete("1.0", tk.END)
        self.txt_desc.insert(tk.END, data.get("description", ""))

        # 2. Handle Image Preview
        self.current_image_filename = data.get("image")
        self.show_image_preview(self.current_image_filename)

    def show_image_preview(self, filename):
        """Displays image if exists, else clears label"""
        if filename:
            path = os.path.join(IMAGE_DIR, filename)
            if os.path.exists(path):
                try:
                    # Load and Resize with Pillow
                    img = Image.open(path)
                    img.thumbnail((200, 200)) # Resize to max 200x200
                    
                    self.photo = ImageTk.PhotoImage(img) # Keep reference
                    self.lbl_image.config(image=self.photo, text="")
                    return
                except Exception as e:
                    print(f"Image Error: {e}")

        # Fallback if no image or error
        self.lbl_image.config(image="", text="[No Image Available]")

    # ==========================
    # LOGIC: ACTIONS
    # ==========================
    def upload_image(self):
        filepath = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png *.webp *.jpeg")])
        if filepath:
            filename = os.path.basename(filepath)
            dest = os.path.join(IMAGE_DIR, filename)
            
            try:
                # Copy file
                shutil.copy(filepath, dest)
                # Update variable and preview immediately
                self.current_image_filename = filename
                self.show_image_preview(filename)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to upload: {e}")

    def new_product(self):
        self.listbox.selection_clear(0, tk.END)
        self.current_index = None
        self.current_image_filename = None
        
        # Clear fields
        for key in self.vars:
            self.vars[key].set("")
        self.txt_desc.delete("1.0", tk.END)
        self.lbl_image.config(image="", text="[New Part - Upload Image]")

        # Auto ID
        new_id = 1
        if self.products:
            new_id = max(p['id'] for p in self.products) + 1
        self.vars["id"].set(str(new_id))

    def save_product(self):
        try:
            # Handle Old Price Logic (Empty string -> None)
            op_raw = self.vars["old_price"].get()
            op_val = float(op_raw) if op_raw.strip() else None

            # Handle Badge Logic (Empty string -> None)
            bg_raw = self.vars["badge"].get()
            bg_val = bg_raw if bg_raw.strip() else None

            product_obj = {
                "id": int(self.vars["id"].get()),
                "name": self.vars["name"].get(),
                "category": self.vars["category"].get(),
                "price": float(self.vars["price"].get()),
                "old_price": op_val,
                "image": self.current_image_filename, # Uses the uploaded/selected filename
                "badge": bg_val,
                "description": self.txt_desc.get("1.0", tk.END).strip()
            }

            if self.current_index is not None:
                self.products[self.current_index] = product_obj
            else:
                self.products.append(product_obj)
                self.current_index = len(self.products) - 1

            # Save to JSON
            with open(DATA_FILE, 'w') as f:
                json.dump(self.products, f, indent=4)
            
            self.refresh_list()
            messagebox.showinfo("Saved", "Part saved successfully!")

        except ValueError:
            messagebox.showerror("Error", "Price must be a number.")

    def delete_product(self):
        if self.current_index is not None:
            if messagebox.askyesno("Confirm", "Delete this part?"):
                del self.products[self.current_index]
                with open(DATA_FILE, 'w') as f:
                    json.dump(self.products, f, indent=4)
                self.new_product()
                self.refresh_list()

if __name__ == "__main__":
    root = tk.Tk()
    app = SparePartsManager(root)
    root.mainloop()