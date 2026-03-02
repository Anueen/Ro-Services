import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import shutil
from datetime import datetime
from PIL import Image, ImageTk  # REQUIRED: pip install Pillow

# --- CONFIGURATION (Updated based on your file tree) ---
DATA_FILE = "data/products.json"
IMAGE_DIR = "assets/images"      # Your main product images folder

# Ensure directories exist
os.makedirs("data", exist_ok=True)
os.makedirs(IMAGE_DIR, exist_ok=True)

# Initialize JSON if missing
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, 'w') as f:
        json.dump([], f)

class ProductManagerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Full Product Manager (With Image Preview)")
        self.root.geometry("1100x750") # Slightly wider for image preview
        
        # Data store
        self.products = []
        self.current_product_index = None

        # Style
        style = ttk.Style()
        style.theme_use('clam')

        # --- Main Layout ---
        # Left Panel: Product List
        self.left_panel = ttk.Frame(root, padding=10)
        self.left_panel.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(self.left_panel, text="Product List", font=("Arial", 12, "bold")).pack(pady=5)
        
        self.product_listbox = tk.Listbox(self.left_panel, width=30)
        self.product_listbox.pack(fill=tk.BOTH, expand=True)
        self.product_listbox.bind('<<ListboxSelect>>', self.on_product_select)

        btn_frame = ttk.Frame(self.left_panel)
        btn_frame.pack(pady=10, fill=tk.X)
        ttk.Button(btn_frame, text="+ New Product", command=self.new_product).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="Save Changes", command=self.save_product).pack(fill=tk.X, pady=2)
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_product).pack(fill=tk.X, pady=2)

        # Right Panel: Editor
        self.right_panel = ttk.Frame(root, padding=10)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.notebook = ttk.Notebook(self.right_panel)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # --- TABS ---
        self.init_general_tab()
        self.init_specs_tab()
        self.init_features_tab()
        self.init_reviews_tab()
        self.init_faqs_tab()

        # Load Data
        self.load_data()

    # ==========================
    # UI INITIALIZATION
    # ==========================

    def init_general_tab(self):
        self.tab_general = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_general, text="General Info")

        # --- Layout: Columns ---
        # Left col: Inputs
        # Right col: Image Preview
        
        form_frame = ttk.Frame(self.tab_general)
        form_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        preview_frame = ttk.LabelFrame(self.tab_general, text="Image Preview", padding=10)
        preview_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10)

        # --- INPUT FIELDS (Left) ---
        fields = [
            ("ID (Auto):", "id_var", True),
            ("Name:", "name_var", False),
            ("Brand:", "brand_var", False),
            ("Price:", "price_var", False),
            ("Old Price:", "old_price_var", False),
            ("Badge:", "badge_var", False),
            ("Rating:", "rating_var", False),
        ]

        self.vars = {}
        for i, (label, var_name, readonly) in enumerate(fields):
            ttk.Label(form_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=5)
            self.vars[var_name] = tk.StringVar()
            entry = ttk.Entry(form_frame, textvariable=self.vars[var_name], width=35)
            if readonly:
                entry.configure(state='readonly')
            entry.grid(row=i, column=1, sticky=tk.W, pady=5)

        # Image Filename (Read-onlyish, edited via upload)
        ttk.Label(form_frame, text="Image File:").grid(row=8, column=0, sticky=tk.W, pady=5)
        self.vars["image_var"] = tk.StringVar()
        ttk.Entry(form_frame, textvariable=self.vars["image_var"], width=35).grid(row=8, column=1, sticky=tk.W)

        # Description
        ttk.Label(form_frame, text="Description:").grid(row=9, column=0, sticky=tk.NW, pady=5)
        self.desc_text = tk.Text(form_frame, height=5, width=35)
        self.desc_text.grid(row=9, column=1, pady=5)

        # --- IMAGE PREVIEW AREA (Right) ---
        self.lbl_image_preview = ttk.Label(preview_frame, text="No Image", anchor="center", width=25)
        self.lbl_image_preview.pack(pady=10)
        
        ttk.Button(preview_frame, text="Upload / Change Image", command=self.upload_image).pack(fill=tk.X)

    def init_specs_tab(self):
        self.tab_specs = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_specs, text="Specifications")
        input_frame = ttk.Frame(self.tab_specs)
        input_frame.pack(fill=tk.X, pady=5)
        self.spec_key_var = tk.StringVar()
        self.spec_val_var = tk.StringVar()
        ttk.Label(input_frame, text="Key:").pack(side=tk.LEFT)
        ttk.Entry(input_frame, textvariable=self.spec_key_var, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Label(input_frame, text="Value:").pack(side=tk.LEFT)
        ttk.Entry(input_frame, textvariable=self.spec_val_var, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(input_frame, text="Add", command=self.add_spec).pack(side=tk.LEFT)
        ttk.Button(input_frame, text="Remove", command=self.remove_spec).pack(side=tk.LEFT, padx=5)
        self.specs_tree = ttk.Treeview(self.tab_specs, columns=("Key", "Value"), show='headings')
        self.specs_tree.heading("Key", text="Key"); self.specs_tree.heading("Value", text="Value")
        self.specs_tree.pack(fill=tk.BOTH, expand=True)

    def init_features_tab(self):
        self.tab_features = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_features, text="Features")
        input_frame = ttk.Frame(self.tab_features)
        input_frame.pack(fill=tk.X, pady=5)
        self.feat_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.feat_var, width=50).pack(side=tk.LEFT, padx=5)
        ttk.Button(input_frame, text="Add", command=self.add_feature).pack(side=tk.LEFT)
        ttk.Button(input_frame, text="Remove", command=self.remove_feature).pack(side=tk.LEFT, padx=5)
        self.features_list = tk.Listbox(self.tab_features)
        self.features_list.pack(fill=tk.BOTH, expand=True)

    def init_reviews_tab(self):
        self.tab_reviews = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_reviews, text="Reviews")
        btn_frame = ttk.Frame(self.tab_reviews)
        btn_frame.pack(fill=tk.X, pady=5)
        ttk.Button(btn_frame, text="Add Review", command=self.popup_add_review).pack(side=tk.LEFT)
        ttk.Button(btn_frame, text="Delete Review", command=self.delete_review).pack(side=tk.LEFT, padx=5)
        self.reviews_tree = ttk.Treeview(self.tab_reviews, columns=("Name", "Rating", "Title", "Date"), show='headings')
        for c in ("Name", "Rating", "Title", "Date"): self.reviews_tree.heading(c, text=c)
        self.reviews_tree.pack(fill=tk.BOTH, expand=True)
        self.current_reviews_data = []

    def init_faqs_tab(self):
        self.tab_faqs = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_faqs, text="FAQs")
        input_frame = ttk.Frame(self.tab_faqs)
        input_frame.pack(fill=tk.X, pady=5)
        self.faq_q_var = tk.StringVar()
        self.faq_a_var = tk.StringVar()
        ttk.Label(input_frame, text="Q:").pack(side=tk.LEFT)
        ttk.Entry(input_frame, textvariable=self.faq_q_var, width=20).pack(side=tk.LEFT, padx=2)
        ttk.Label(input_frame, text="A:").pack(side=tk.LEFT)
        ttk.Entry(input_frame, textvariable=self.faq_a_var, width=20).pack(side=tk.LEFT, padx=2)
        ttk.Button(input_frame, text="Add", command=self.add_faq).pack(side=tk.LEFT)
        ttk.Button(input_frame, text="Remove", command=self.remove_faq).pack(side=tk.LEFT, padx=2)
        self.faq_tree = ttk.Treeview(self.tab_faqs, columns=("Q", "A"), show='headings')
        self.faq_tree.heading("Q", text="Question"); self.faq_tree.heading("A", text="Answer")
        self.faq_tree.pack(fill=tk.BOTH, expand=True)

    # ==========================
    # LOGIC: DATA & PREVIEW
    # ==========================

    def load_data(self):
        try:
            with open(DATA_FILE, 'r') as f:
                self.products = json.load(f)
            self.refresh_listbox()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load JSON: {e}")

    def refresh_listbox(self):
        self.product_listbox.delete(0, tk.END)
        for p in self.products:
            self.product_listbox.insert(tk.END, f"{p.get('id')} - {p.get('name')}")

    def on_product_select(self, event):
        selection = self.product_listbox.curselection()
        if not selection: return
        index = selection[0]
        self.current_product_index = index
        self.populate_fields(self.products[index])

    def populate_fields(self, data):
        # General Fields
        self.vars['id_var'].set(data.get('id', ''))
        self.vars['name_var'].set(data.get('name', ''))
        self.vars['brand_var'].set(data.get('brand', ''))
        self.vars['price_var'].set(data.get('price', 0))
        self.vars['old_price_var'].set(data.get('old_price') or '')
        self.vars['badge_var'].set(data.get('badge', ''))
        self.vars['rating_var'].set(data.get('rating', 0))
        
        # Image Handling (Text + Preview)
        img_name = data.get('image', '')
        self.vars['image_var'].set(img_name)
        self.show_image_preview(img_name)

        self.desc_text.delete("1.0", tk.END)
        self.desc_text.insert(tk.END, data.get('description', ''))

        # Tables
        self.specs_tree.delete(*self.specs_tree.get_children())
        for k, v in data.get('specifications', {}).items():
            self.specs_tree.insert('', tk.END, values=(k, v))

        self.features_list.delete(0, tk.END)
        for feat in data.get('features', []):
            self.features_list.insert(tk.END, feat)

        self.reviews_tree.delete(*self.reviews_tree.get_children())
        self.current_reviews_data = data.get('reviews', [])
        for r in self.current_reviews_data:
            self.reviews_tree.insert('', tk.END, values=(r.get('name'), r.get('rating'), r.get('title'), r.get('date')))

        self.faq_tree.delete(*self.faq_tree.get_children())
        for faq in data.get('faqs', []):
            self.faq_tree.insert('', tk.END, values=(faq.get('q'), faq.get('a')))

    # --- IMAGE LOGIC ---
    def show_image_preview(self, filename):
        """Displays image if exists, else clears label"""
        if filename:
            path = os.path.join(IMAGE_DIR, filename)
            if os.path.exists(path):
                try:
                    img = Image.open(path)
                    img.thumbnail((200, 200)) # Limit size
                    self.photo = ImageTk.PhotoImage(img) # Keep ref
                    self.lbl_image_preview.config(image=self.photo, text="")
                    return
                except Exception as e:
                    print(f"Image Error: {e}")
        
        # Fallback
        self.lbl_image_preview.config(image="", text="[No Image / File Missing]")

    def upload_image(self):
        filepath = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.png *.webp *.jpeg")])
        if filepath:
            filename = os.path.basename(filepath)
            dest = os.path.join(IMAGE_DIR, filename)
            try:
                shutil.copy(filepath, dest)
                # Update UI immediately
                self.vars["image_var"].set(filename)
                self.show_image_preview(filename)
                messagebox.showinfo("Success", f"Image copied to {dest}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not copy image: {e}")

    # ==========================
    # LOGIC: EDITING SUB-ITEMS
    # ==========================
    def add_spec(self):
        k, v = self.spec_key_var.get(), self.spec_val_var.get()
        if k and v:
            self.specs_tree.insert('', tk.END, values=(k, v))
            self.spec_key_var.set(""); self.spec_val_var.set("")

    def remove_spec(self):
        for s in self.specs_tree.selection(): self.specs_tree.delete(s)

    def add_feature(self):
        f = self.feat_var.get()
        if f: self.features_list.insert(tk.END, f); self.feat_var.set("")

    def remove_feature(self):
        if self.features_list.curselection(): self.features_list.delete(self.features_list.curselection()[0])

    def add_faq(self):
        q, a = self.faq_q_var.get(), self.faq_a_var.get()
        if q and a:
            self.faq_tree.insert('', tk.END, values=(q, a))
            self.faq_q_var.set(""); self.faq_a_var.set("")

    def remove_faq(self):
        for s in self.faq_tree.selection(): self.faq_tree.delete(s)

    def popup_add_review(self):
        top = tk.Toplevel(self.root)
        top.title("Add Review")
        fields = ["Name", "Rating", "Title", "Comment"]
        entries = {}
        for i, f in enumerate(fields):
            tk.Label(top, text=f).grid(row=i, column=0)
            entries[f] = tk.Entry(top); entries[f].grid(row=i, column=1)
        
        def save():
            new_rev = {
                "name": entries["Name"].get(), "date": datetime.now().strftime("%Y-%m-%d"),
                "rating": float(entries["Rating"].get() or 0), "title": entries["Title"].get(),
                "comment": entries["Comment"].get()
            }
            self.current_reviews_data.append(new_rev)
            self.reviews_tree.insert('', tk.END, values=(new_rev['name'], new_rev['rating'], new_rev['title'], new_rev['date']))
            top.destroy()
        tk.Button(top, text="Save", command=save).grid(row=4, column=0, columnspan=2)

    def delete_review(self):
        sel = self.reviews_tree.selection()
        if sel:
            idx = self.reviews_tree.index(sel[0])
            del self.current_reviews_data[idx]
            self.reviews_tree.delete(sel[0])

    # ==========================
    # LOGIC: GENERAL ACTIONS
    # ==========================
    def new_product(self):
        self.product_listbox.selection_clear(0, tk.END)
        self.current_product_index = None
        for v in self.vars.values(): v.set("")
        self.desc_text.delete("1.0", tk.END)
        self.specs_tree.delete(*self.specs_tree.get_children())
        self.features_list.delete(0, tk.END)
        self.reviews_tree.delete(*self.reviews_tree.get_children())
        self.faq_tree.delete(*self.faq_tree.get_children())
        self.current_reviews_data = []
        self.lbl_image_preview.config(image="", text="[New - Upload Image]") # Clear preview

        # Auto ID
        new_id = 1000
        if self.products:
            new_id = max(p.get('id', 0) for p in self.products) + 1
        self.vars['id_var'].set(str(new_id))

    def save_product(self):
        try:
            specs_dict = {self.specs_tree.item(c)['values'][0]: self.specs_tree.item(c)['values'][1] for c in self.specs_tree.get_children()}
            features_list = self.features_list.get(0, tk.END)
            faqs_list = [{"q": self.faq_tree.item(c)['values'][0], "a": self.faq_tree.item(c)['values'][1]} for c in self.faq_tree.get_children()]
            op = self.vars['old_price_var'].get()

            product_obj = {
                "id": int(self.vars['id_var'].get()),
                "name": self.vars['name_var'].get(),
                "brand": self.vars['brand_var'].get(),
                "price": float(self.vars['price_var'].get() or 0),
                "old_price": float(op) if op else None,
                "image": self.vars['image_var'].get(),
                "badge": self.vars['badge_var'].get(),
                "rating": float(self.vars['rating_var'].get() or 0),
                "reviews_count": len(self.current_reviews_data),
                "description": self.desc_text.get("1.0", tk.END).strip(),
                "specifications": specs_dict,
                "features": list(features_list),
                "reviews": self.current_reviews_data,
                "faqs": faqs_list
            }

            if self.current_product_index is not None:
                self.products[self.current_product_index] = product_obj
            else:
                self.products.append(product_obj)
                self.current_product_index = len(self.products) - 1

            with open(DATA_FILE, 'w') as f: json.dump(self.products, f, indent=4)
            self.refresh_listbox()
            messagebox.showinfo("Saved", "Product saved!")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save: {e}")

    def delete_product(self):
        if self.current_product_index is not None:
            if messagebox.askyesno("Confirm", "Delete this product?"):
                del self.products[self.current_product_index]
                with open(DATA_FILE, 'w') as f: json.dump(self.products, f, indent=4)
                self.new_product()
                self.refresh_listbox()

if __name__ == "__main__":
    root = tk.Tk()
    app = ProductManagerApp(root)
    root.mainloop()