import tkinter as tk
from tkinter import messagebox
import subprocess
import os
import json

class RecordPlayGUI:
    def __init__(self, master):
        self.master = master
        master.title("Record and Play")
        master.geometry("500x500")
        master.resizable(False, False)

        # Create main frame
        self.main_frame = tk.Frame(master, padx=20, pady=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        # Recording Name
        self.name_label = tk.Label(self.main_frame, text="Recording Name:")
        self.name_label.grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.name_entry = tk.Entry(self.main_frame, width=30)
        self.name_entry.grid(row=0, column=1, padx=10, pady=5)

        # Recording Type
        self.type_label = tk.Label(self.main_frame, text="Recording Type:")
        self.type_label.grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.record_type = tk.StringVar(value="normal")
        self.normal_radio = tk.Radiobutton(self.main_frame, text="Normal (only when clicking/dragging)",
                                          variable=self.record_type, value="normal")
        self.normal_radio.grid(row=1, column=1, sticky=tk.W, padx=10, pady=5)
        
        self.all_radio = tk.Radiobutton(self.main_frame, text="Record All (all mouse movements)",
                                       variable=self.record_type, value="all")
        self.all_radio.grid(row=2, column=1, sticky=tk.W, padx=10, pady=5)

        # Buttons Frame
        self.buttons_frame = tk.Frame(self.main_frame, pady=20)
        self.buttons_frame.grid(row=3, column=0, columnspan=2)

        self.start_btn = tk.Button(self.buttons_frame, text="Start Recording", command=self.start_recording,
                                 width=15, bg="#4CAF50", fg="white")
        self.start_btn.pack(side=tk.LEFT, padx=10)
        
        self.stop_btn = tk.Button(self.buttons_frame, text="Stop Recording", command=self.stop_recording,
                                width=15, bg="#f44336", fg="white", state=tk.DISABLED)
        self.stop_btn.pack(side=tk.LEFT, padx=10)

        # Play Section
        self.play_label = tk.Label(self.main_frame, text="Play Recording:")
        self.play_label.grid(row=4, column=0, sticky=tk.W, pady=10)
        
        # Recording List
        self.recordings_frame = tk.Frame(self.main_frame)
        self.recordings_frame.grid(row=5, column=0, columnspan=2, pady=5)
        
        self.recordings_listbox = tk.Listbox(self.recordings_frame, width=40, height=5)
        self.recordings_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.scrollbar = tk.Scrollbar(self.recordings_frame, orient=tk.VERTICAL)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.recordings_listbox.config(yscrollcommand=self.scrollbar.set)
        self.scrollbar.config(command=self.recordings_listbox.yview)
        
        # Play Button
        self.play_btn = tk.Button(self.main_frame, text="Play Selected", command=self.play_recording,
                                width=15, bg="#2196F3", fg="white")
        self.play_btn.grid(row=6, column=0, columnspan=2, pady=10)
        
        # Number of plays
        self.play_count_label = tk.Label(self.main_frame, text="Number of Plays:")
        self.play_count_label.grid(row=7, column=0, sticky=tk.W, pady=5)
        
        self.play_count_entry = tk.Entry(self.main_frame, width=10)
        self.play_count_entry.grid(row=7, column=1, sticky=tk.W, pady=5)
        self.play_count_entry.insert(0, "1")

        # Variables
        self.record_process = None
        self.update_recordings_list()

    def update_recordings_list(self):
        # Clear listbox
        self.recordings_listbox.delete(0, tk.END)
        
        # Get all recording files
        data_dir = "data"
        if os.path.exists(data_dir):
            for filename in os.listdir(data_dir):
                if filename.endswith(".txt"):
                    self.recordings_listbox.insert(tk.END, filename[:-4])  # Remove .txt extension

    def start_recording(self):
        recording_name = self.name_entry.get().strip()
        if not recording_name:
            messagebox.showerror("Error", "Please enter a recording name!")
            return

        # Check if recording already exists
        if os.path.exists(f"data/{recording_name}.txt"):
            if not messagebox.askyesno("Overwrite", "Recording already exists. Do you want to overwrite?"):
                return

        # Start recording process
        record_type = self.record_type.get()
        if record_type == "normal":
            self.record_process = subprocess.Popen(["/opt/miniconda3/bin/python3", "record.py", recording_name])
        else:
            self.record_process = subprocess.Popen(["/opt/miniconda3/bin/python3", "record.py", recording_name, "record-all"])

        # Update buttons
        self.start_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        messagebox.showinfo("Recording", "Recording started!\n\n- Press ESC to stop keyboard recording\n- Hold right click for 2 seconds to stop mouse recording")

    def stop_recording(self):
        if self.record_process:
            # Send SIGTERM to the process
            self.record_process.terminate()
            self.record_process.wait()
            
            # Update buttons
            self.start_btn.config(state=tk.NORMAL)
            self.stop_btn.config(state=tk.DISABLED)
            
            # Update recordings list
            self.update_recordings_list()
            
            messagebox.showinfo("Recording", "Recording stopped!")

    def play_recording(self):
        selected = self.recordings_listbox.curselection()
        if not selected:
            messagebox.showerror("Error", "Please select a recording to play!")
            return

        recording_name = self.recordings_listbox.get(selected[0])
        play_count = self.play_count_entry.get().strip()
        if not play_count.isdigit() or int(play_count) <= 0:
            messagebox.showerror("Error", "Please enter a valid number of plays!")
            return

        # Play the recording
        subprocess.Popen(["/opt/miniconda3/bin/python3", "play.py", recording_name, play_count])

if __name__ == "__main__":
    root = tk.Tk()
    app = RecordPlayGUI(root)
    root.mainloop()