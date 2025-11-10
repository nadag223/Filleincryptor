import os
import shutil
import subprocess
import sys
from pathlib import Path
import customtkinter as ctk
from tkinter import ttk, filedialog, messagebox
import re
from tkinter import simpledialog

try:
    from incryption import Inc
    HAS_ENCRYPT = True
except Exception:
    Inc = None
    HAS_ENCRYPT = False

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

BASE = Path(__file__).parent.resolve()
UPLOAD = BASE / "Upload"
DECRYPTED = BASE / "Decrypted"
ENCRYPTED = BASE / "Encrypted"

for d in (UPLOAD, DECRYPTED, ENCRYPTED):
    d.mkdir(exist_ok=True)

FOLDERS = {
    "Upload": UPLOAD,
    "Decrypted": DECRYPTED,
    "Encrypted": ENCRYPTED
}

class FileExplorer(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("File Explorer - Upload / Decrypted / Encrypted")
        self.geometry("900x600")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        left_frame = ctk.CTkFrame(self)
        left_frame.grid(row=0, column=0, sticky="nsw", padx=(12,6), pady=12)
        left_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(left_frame, text="Folders").grid(row=0, column=0, padx=8, pady=6)
        self.tree = ttk.Treeview(left_frame, show="tree", selectmode="browse", height=20)
        self.tree.grid(row=1, column=0, sticky="ns")

        for key in FOLDERS.keys():
            self.tree.insert("", "end", key, text=key)
        self.tree.bind("<<TreeviewSelect>>", self.on_folder_select)

        ctk.CTkButton(left_frame, text="Refresh", command=self.refresh_all).grid(row=2, column=0, pady=6, padx=8, sticky="ew")
        ctk.CTkButton(left_frame, text="Upload File", command=self.upload_file).grid(row=3, column=0, pady=6, padx=8, sticky="ew")

        # Main area
        right_frame = ctk.CTkFrame(self)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(6,12), pady=12)
        right_frame.grid_rowconfigure(0, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        cols = ("name", "size")
        self.file_tree = ttk.Treeview(right_frame, columns=cols, show="headings")
        self.file_tree.heading("name", text="File Name")
        self.file_tree.heading("size", text="Size (bytes)")
        self.file_tree.column("name", anchor="w")
        self.file_tree.column("size", width=120, anchor="center")
        self.file_tree.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)

        vsb = ttk.Scrollbar(right_frame, orient="vertical", command=self.file_tree.yview)
        vsb.grid(row=0, column=1, sticky="ns")
        self.file_tree.configure(yscrollcommand=vsb.set)

        self.file_tree.bind("<Double-1>", self.on_file_open)
        self.file_tree.bind("<Button-3>", self.on_right_click)

        btn_frame = ctk.CTkFrame(right_frame)
        btn_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=8, pady=6)
        btn_frame.grid_columnconfigure((0,1,2,3), weight=1)

        ctk.CTkButton(btn_frame, text="Encrypt →", command=self.encrypt_selected).grid(row=0, column=0, padx=6)
        ctk.CTkButton(btn_frame, text="← Decrypt", command=self.decrypt_selected).grid(row=0, column=1, padx=6)
        ctk.CTkButton(btn_frame, text="Delete", fg_color="transparent", text_color="red", command=self.delete_selected).grid(row=0, column=2, padx=6)
        ctk.CTkButton(btn_frame, text="Refresh", command=self.refresh_files).grid(row=0, column=3, padx=6)

        self.current_folder_key = "Upload"
        self.refresh_files()
        self.tree.selection_set("Upload")

    # --- פונקציות ---
    def on_folder_select(self, _ev=None):
        sel = self.tree.selection()
        if sel:
            key = sel[0]
            if key in FOLDERS:
                self.current_folder_key = key
                self.refresh_files()

    def refresh_all(self):
        for d in (UPLOAD, DECRYPTED, ENCRYPTED):
            d.mkdir(exist_ok=True)
        self.refresh_files()

    def refresh_files(self):
        folder = FOLDERS[self.current_folder_key]
        for r in self.file_tree.get_children():
            self.file_tree.delete(r)
        for p in sorted(folder.iterdir()):
            if p.is_file():
                self.file_tree.insert("", "end", values=(p.name, p.stat().st_size))

    def upload_file(self):
        fp = filedialog.askopenfilename()
        if not fp:
            return
        dest = UPLOAD / Path(fp).name
        shutil.copy(fp, dest)
        self.refresh_files()
        self.show_toast(f"✅ File copied to Upload")

    def get_selected_file(self):
        sel = self.file_tree.selection()
        if not sel:
            self.show_toast("No file selected")
            return None, None
        item = self.file_tree.item(sel[0])
        name = item["values"][0]
        folder = FOLDERS[self.current_folder_key]
        return folder, folder / name

    @staticmethod
    def sanitize_filename(name: str) -> str:
        safe = re.sub(r'[<>:"/\\|?*\x00-\x1F]', "_", name)
        reserved = {"CON", "PRN", "AUX", "NUL"} | {f"COM{i}" for i in range(1, 10)} | {f"LPT{i}" for i in range(1, 10)}
        name_only = Path(safe).stem
        if name_only.upper() in reserved:
            safe = f"_{safe}"
        return safe

    def encrypt_selected(self):
        folder, path = self.get_selected_file()
        if path is None:
            return
        if folder == ENCRYPTED:
            self.show_toast("File already in Encrypted folder")
            return
        safe_name = self.sanitize_filename(path.name) + ".enc"
        target = ENCRYPTED / safe_name
        if HAS_ENCRYPT and Inc is not None:
            try:
                success = Inc.encrypt_file(str(path), self.ask_password("Enter password to encrypt"))
                if success:
                    self.refresh_files()
                    path.unlink()
                    self.refresh_files()
            except ValueError:
                messagebox.showerror("Error", "❌ you need to enter password")
            except Exception as e:
                messagebox.showerror("Error", f"Encryption failed: {e}")

        else:
            shutil.copy(path, target)
        self.refresh_files()
        self.show_toast(f"File encrypted/copied to {target.name}")

    def decrypt_selected(self):
        folder, path = self.get_selected_file()
        if path is None:
            return
        if folder != ENCRYPTED:
            self.show_toast("Select a file inside Encrypted folder to decrypt")
            return
        if HAS_ENCRYPT and Inc is not None:
            try:
                success = Inc.decrypt_file(str(path), self.ask_password("Enter password to decrypt"))
                if success:
                    path.unlink()
                    self.refresh_files()
                else:
                    messagebox.showerror("Error", "❌ Wrong password or decryption failed.")
                    return

                decrypted_file = DECRYPTED / path.stem
                if decrypted_file.exists():
                    path.unlink()
                    self.refresh_files()
            except Exception as e:
                messagebox.showerror("Error", f"Decryption failed: {e}")
                return
        else:
            out_name = path.name
            if out_name.endswith(".enc"):
                out_name = out_name[:-4]
            else:
                out_name = out_name + ".dec"
            shutil.copy(path, DECRYPTED / out_name)
        self.refresh_files()
        self.show_toast("Decryption/Copy finished")

    def delete_selected(self):
        folder, path = self.get_selected_file()
        if path is None:
            return
        confirm = messagebox.askyesno("Delete", f"Delete {path.name}?")
        if confirm:
            path.unlink()
            self.refresh_files()

    def on_file_open(self, _ev):
        folder, path = self.get_selected_file()
        if path is None:
            return
        try:
            if sys.platform.startswith("darwin"):
                subprocess.run(["open", str(path)])
            elif os.name == "nt":
                os.startfile(str(path))
            else:
                subprocess.run(["xdg-open", str(path)])
        except Exception as e:
            messagebox.showerror("Open", f"Cannot open file: {e}")

    def ask_password(self, prompt: str) -> str:
        pwd = simpledialog.askstring("Password", prompt, show="*")
        return pwd if pwd else ""

    def on_right_click(self, event):
        iid = self.file_tree.identify_row(event.y)
        if not iid:
            return
        self.file_tree.selection_set(iid)
        import tkinter as tk
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="Open", command=lambda: self.on_file_open(None))
        menu.add_command(label="Encrypt", command=self.encrypt_selected)
        menu.add_command(label="Decrypt", command=self.decrypt_selected)
        menu.add_command(label="Delete", command=self.delete_selected)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def show_toast(master, text: str, duration=2000):
        toast = ctk.CTkToplevel(master)
        toast.overrideredirect(True)
        toast.attributes("-topmost", True)
        toast.configure(fg_color="#2b2b2b")

        label = ctk.CTkLabel(toast, text=text, text_color="white", font=("Arial", 13))
        label.pack(padx=20, pady=10)

        # למקם בפינה הימנית-תחתונה
        master.update_idletasks()
        x = master.winfo_x() + master.winfo_width() - 240
        y = master.winfo_y() + master.winfo_height() - 100
        toast.geometry(f"220x50+{x}+{y}")

        # לסגור אחרי זמן
        toast.after(duration, toast.destroy)


if __name__ == "__main__":
    app = FileExplorer()
    app.mainloop()
