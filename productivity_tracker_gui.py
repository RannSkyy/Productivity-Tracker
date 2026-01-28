import tkinter as tk
from tkinter import messagebox
import json
import time
import os
from datetime import datetime

DATA_FILE = "productivity_data.json"
current_task_index = None
start_time = None

# ================= DATA =================
def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ================= UI HELPERS =================
def format_time(seconds):
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds} dtk"
    return f"{seconds // 60} m {seconds % 60} dtk"

def clear_selection():
    listbox.selection_clear(0, tk.END)

def refresh_listbox():
    listbox.delete(0, tk.END)
    for task in load_data():
        status = "✔" if task["completed"] else "⏳"
        name = task["name"][:28] + "..." if len(task["name"]) > 28 else task["name"]
        time_text = format_time(task["total_time"])
        listbox.insert(tk.END, f"{status} {name} — {time_text}")

# ================= ACTIONS =================
def add_task():
    name = entry.get().strip()
    if not name:
        return
    data = load_data()
    data.append({
        "name": name,
        "total_time": 0,
        "completed": False,
        "date": datetime.now().strftime("%Y-%m-%d")
    })
    save_data(data)
    entry.delete(0, tk.END)
    refresh_listbox()

def start_task():
    global current_task_index, start_time
    try:
        current_task_index = listbox.curselection()[0]
        start_time = time.time()
        status_label.config(text="Timer berjalan")
        clear_selection()
    except:
        messagebox.showwarning("Peringatan", "Pilih tugas terlebih dahulu")

def stop_task():
    global start_time
    if start_time is None:
        return
    elapsed = time.time() - start_time
    data = load_data()
    data[current_task_index]["total_time"] += elapsed
    save_data(data)
    start_time = None
    status_label.config(text="Timer berhenti")
    refresh_listbox()
    clear_selection()

def complete_task():
    try:
        index = listbox.curselection()[0]
        data = load_data()
        data[index]["completed"] = True
        save_data(data)
        refresh_listbox()
        clear_selection()
    except:
        messagebox.showwarning("Peringatan", "Pilih tugas")

def daily_summary():
    today = datetime.now().strftime("%Y-%m-%d")
    total = sum(t["total_time"] for t in load_data() if t["date"] == today)
    messagebox.showinfo("Ringkasan Hari Ini",
                        f"Total waktu produktif: {format_time(total)}")

# ================= GUI =================
root = tk.Tk()
root.title("Productivity Tracker")
root.geometry("520x480")
root.resizable(False, False)

tk.Label(root, text="Productivity Tracker",
         font=("Segoe UI", 15, "bold")).pack(pady=10)

entry = tk.Entry(root, width=45)
entry.pack(pady=5)

tk.Button(root, text="Tambah Tugas", width=40,
          command=add_task).pack(pady=4)

listbox = tk.Listbox(root, width=55, height=10,
                     activestyle="none")
listbox.pack(pady=10)

tk.Button(root, text="Mulai Tugas", width=40,
          command=start_task).pack(pady=3)
tk.Button(root, text="Hentikan Tugas", width=40,
          command=stop_task).pack(pady=3)
tk.Button(root, text="Selesaikan Tugas", width=40,
          command=complete_task).pack(pady=3)
tk.Button(root, text="Ringkasan Harian", width=40,
          command=daily_summary).pack(pady=6)

status_label = tk.Label(root, text="Siap", fg="green")
status_label.pack(pady=5)

refresh_listbox()
root.mainloop()