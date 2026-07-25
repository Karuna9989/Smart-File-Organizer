import os
import shutil
import sqlite3
import hashlib
from tkinter import *
from tkinter import filedialog, messagebox

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS activity_log(
id INTEGER PRIMARY KEY AUTOINCREMENT,
filename TEXT,
category TEXT
)
""")
conn.commit()

categories = {
    "Images": [".jpg", ".jpeg", ".png", ".gif"],
    "Documents": [".pdf", ".docx", ".txt"],
    "Videos": [".mp4", ".avi", ".mkv"],
    "Music": [".mp3", ".wav"],
    "Programs": [".exe", ".msi"],
    "Archives": [".zip", ".rar"]
}

def file_hash(filepath):
    h = hashlib.md5()
    with open(filepath, "rb") as f:
        while chunk := f.read(4096):
            h.update(chunk)
    return h.hexdigest()

def organize():
    folder = filedialog.askdirectory()
    if not folder:
        return

    hashes = {}

    for file in os.listdir(folder):
        path = os.path.join(folder, file)

        if os.path.isfile(path):

            h = file_hash(path)

            if h in hashes:
                os.remove(path)
                continue

            hashes[h] = file

            ext = os.path.splitext(file)[1].lower()

            moved = False

            for category, extensions in categories.items():

                if ext in extensions:

                    category_folder = os.path.join(folder, category)

                    os.makedirs(category_folder, exist_ok=True)

                    shutil.move(path, os.path.join(category_folder, file))

                    cursor.execute(
                        "INSERT INTO activity_log(filename,category) VALUES(?,?)",
                        (file, category),
                    )

                    conn.commit()

                    moved = True
                    break

            if not moved:
                other = os.path.join(folder, "Others")
                os.makedirs(other, exist_ok=True)
                shutil.move(path, os.path.join(other, file))

    messagebox.showinfo("Success", "Files Organized Successfully!")

root = Tk()
root.title("Smart File Organizer")
root.geometry("400x200")

Label(root, text="Smart File Organizer", font=("Arial",16,"bold")).pack(pady=20)

Button(root,text="Select Folder",command=organize,width=20).pack()

root.mainloop()
