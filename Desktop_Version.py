import pandas as pd
from ics import Calendar, Event
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import os
import tkinter as tk
from tkinter import filedialog, messagebox
from tkcalendar import DateEntry
from PIL import Image, ImageTk  # For background and logo images
import subprocess

# Function to extract the time slots automatically from the CSV
def extract_time_slots(df):
    return {col: col for col in df.columns[1:]}  # Ignoring the first column (day)

# Function to convert CSV to ICS
def convert_csv_to_ics(file_path, start_date, end_date):
    try:
        timetable_df = pd.read_csv(file_path)
        time_slots = extract_time_slots(timetable_df)

        timezone = ZoneInfo("Asia/Kolkata")
        calendar = Calendar()
        day_map = {"Mon": 0, "Tue": 1, "Wed": 2, "Thu": 3, "Fri": 4, "Sat": 5, "Sun": 6}

        for _, row in timetable_df.iterrows():
            day = row["DaylTime"]
            if day in day_map:
                weekday = day_map[day]
                current_date = start_date
                while current_date <= end_date:
                    if current_date.weekday() == weekday:
                        for time_range, column_name in time_slots.items():
                            class_name = row.get(column_name)
                            if pd.notna(class_name):
                                try:
                                    start_time_str, end_time_str = time_range.split('-')
                                except ValueError:
                                    continue
                                start_time = datetime.strptime(start_time_str, "%H:%M").time()
                                end_time = datetime.strptime(end_time_str, "%H:%M").time()
                                event = Event()
                                event.name = class_name
                                event.begin = datetime.combine(current_date, start_time).replace(tzinfo=timezone)
                                event.end = datetime.combine(current_date, end_time).replace(tzinfo=timezone)
                                calendar.events.add(event)
                    current_date += timedelta(days=1)

        ics_file_path = os.path.join(os.path.dirname(file_path), 'university_timetable.ics')
        with open(ics_file_path, 'w') as f:
            f.writelines(calendar)

        messagebox.showinfo("Success", f"ICS file created successfully at {ics_file_path}")
        open_folder(os.path.dirname(ics_file_path))
        open_file(ics_file_path)

    except Exception as e:
        messagebox.showerror("Error", str(e))

# Function to open the .ics file
def open_file(file_path):
    if os.name == 'nt':  # For Windows
        os.startfile(file_path)
    elif os.name == 'posix':  # For Mac/Linux
        subprocess.Popen(['open', file_path])

# Function to open the folder where the ICS file was created
def open_folder(folder_path):
    if os.name == 'nt':  # For Windows
        os.startfile(folder_path)
    elif os.name == 'posix':  # For Mac/Linux
        subprocess.Popen(['open', folder_path])

# Function to browse the CSV file
def browse_file():
    file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
    if file_path:
        file_label.config(text=f"Selected file: {file_path}")
        convert_button.config(state=tk.NORMAL)
        global selected_file
        selected_file = file_path

# Function to run the conversion
def run_conversion():
    if selected_file:
        start_date = datetime.strptime(start_date_picker.get(), "%Y-%m-%d")
        end_date = datetime.strptime(end_date_picker.get(), "%Y-%m-%d")
        convert_csv_to_ics(selected_file, start_date, end_date)

# Function to load background and logo images
def load_image(path, size):
    img = Image.open(path)
    img = img.resize(size, Image.ANTIALIAS)
    return ImageTk.PhotoImage(img)

# Initialize the GUI
root = tk.Tk()
root.title("Timetable to ICS Converter")
root.geometry("600x450")
root.config(bg="#333333")

# Optional: Add background image(my future plan)
background_image_path = "" 
if background_image_path:
    background_image = load_image(background_image_path, (600, 450))
    background_label = tk.Label(root, image=background_image)
    background_label.place(relwidth=1, relheight=1)

# Optional: Add logo to the top right corner(my future plan)
logo_image_path = "" 
if logo_image_path:
    logo_image = load_image(logo_image_path, (100, 100))
    logo_label = tk.Label(root, image=logo_image, bg="#333333")
    logo_label.place(relx=0.8, rely=0.02)

btn_style = {"font": ("Arial", 12), "bg": "#4CAF50", "fg": "white", "activebackground": "#388E3C"}
label_style = {"font": ("Arial", 10), "bg": "#333333", "fg": "white"}

welcome_label = tk.Label(root, text="Welcome to the Timetable to ICS Converter", font=("Arial", 16, "bold"), bg="#333333", fg="white")
welcome_label.pack(pady=10)

browse_button = tk.Button(root, text="Browse CSV File", command=browse_file, **btn_style)
browse_button.pack(pady=10)

file_label = tk.Label(root, text="No file selected", **label_style)
file_label.pack(pady=10)

start_date_label = tk.Label(root, text="Select Start Date:", **label_style)
start_date_label.pack(pady=5)
start_date_picker = DateEntry(root, width=12, background='darkblue', foreground='white', borderwidth=2, date_pattern="y-mm-dd")
start_date_picker.pack(pady=5)

end_date_label = tk.Label(root, text="Select End Date:", **label_style)
end_date_label.pack(pady=5)
end_date_picker = DateEntry(root, width=12, background='darkblue', foreground='white', borderwidth=2, date_pattern="y-mm-dd")
end_date_picker.pack(pady=5)

convert_button = tk.Button(root, text="Run", command=run_conversion, **btn_style, state=tk.DISABLED)
convert_button.pack(pady=10)

exit_button = tk.Button(root, text="Exit", command=root.quit, **btn_style)
exit_button.pack(pady=10)

root.mainloop()
