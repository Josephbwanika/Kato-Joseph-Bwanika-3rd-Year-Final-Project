# main_clean.py
"""
UMU SmartCaf Attendance System - Optimized with LBPH only
Removed face_recognition dependency for better performance
"""

import os
import hashlib
import pickle
from datetime import datetime, date
import pandas as pd
import cv2
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import threading
import matplotlib.pyplot as plt
import time
import sys

try:
    # LBPH requires opencv-contrib
    lbph_available = hasattr(cv2, 'face')
except Exception:
    lbph_available = False

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas as report_canvas
    REPORTLAB_AVAILABLE = True
except Exception:
    REPORTLAB_AVAILABLE = False

# cross-platform sound
WINSOUND_AVAILABLE = False
PLAYSOUND_AVAILABLE = False
try:
    import winsound
    WINSOUND_AVAILABLE = True
except Exception:
    try:
        from playsound import playsound
        PLAYSOUND_AVAILABLE = True
    except Exception:
        WINSOUND_AVAILABLE = False
        PLAYSOUND_AVAILABLE = False

# ========================
# Constants & Paths
# ========================
DATA_EXCEL_DIR = "data/excel"
DATA_IMAGES_DIR = "data/images"
STUDENTS_IMG_DIR = os.path.join(DATA_IMAGES_DIR, "students")
STAFF_IMG_DIR = os.path.join(DATA_IMAGES_DIR, "staff")
ATTENDANCE_IMG_DIR = os.path.join(DATA_IMAGES_DIR, "attendance")
TRAINER_DIR = "data/TrainingImageLabel"
TRAINER_FILE = os.path.join(TRAINER_DIR, "Trainner.yml")
REPORTS_DIR = "reports"
ATTENDANCE_CSV_DIR = "Attendance"

UMU_MAROON = "#800020"
UMU_GOLD = "#FFD700"
UMU_WHITE = "#FFFFFF"

# LBPH default parameters
LBPH_THRESHOLD = 70.0

# Lockout
LOCKOUT_SECONDS = 10
LOCKOUTS = {}

# Training Password
TRAINING_PASSWORD_FILE = "data/training_password.txt"

# Haarcascade path
HAAR_CASCADE_FILE = None
if hasattr(cv2, 'data') and hasattr(cv2.data, 'haarcascades'):
    possible = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
    if os.path.exists(possible):
        HAAR_CASCADE_FILE = possible
if HAAR_CASCADE_FILE is None and os.path.exists("haarcascade_frontalface_default.xml"):
    HAAR_CASCADE_FILE = "haarcascade_frontalface_default.xml"

# ========================
# Training Password Protection
# ========================
def initialize_training_password():
    create_folder(os.path.dirname(TRAINING_PASSWORD_FILE))
    if not os.path.exists(TRAINING_PASSWORD_FILE):
        with open(TRAINING_PASSWORD_FILE, "w") as f:
            f.write(hash_password("admin123"))

def get_training_password():
    if os.path.exists(TRAINING_PASSWORD_FILE):
        with open(TRAINING_PASSWORD_FILE, "r") as f:
            return f.read().strip()
    return None

def require_training_password():
    password = simpledialog.askstring("Training Password", "Enter training password:", show='*')
    if password is None:
        return False
    return verify_password(password, get_training_password())

def change_training_password():
    if not require_training_password():
        messagebox.showerror("Error", "Incorrect current password")
        return
    
    new_password = simpledialog.askstring("New Training Password", "Enter new training password:", show='*')
    if new_password:
        with open(TRAINING_PASSWORD_FILE, "w") as f:
            f.write(hash_password(new_password))
        messagebox.showinfo("Success", "Training password updated successfully")

# ========================
# Automatic Serial Number Tracking
# ========================
def get_next_serial(role):
    if role == "student":
        df = read_excel(os.path.join(DATA_EXCEL_DIR, "students.xlsx"))
        return f"S{len(df) + 1:03d}"
    elif role == "staff":
        df = read_excel(os.path.join(DATA_EXCEL_DIR, "staff.xlsx"))
        return f"ST{len(df) + 1:03d}"
    elif role == "admin":
        df = read_excel(os.path.join(DATA_EXCEL_DIR, "admins.xlsx"))
        return f"A{len(df) + 1:03d}"
    return None

# ========================
# Enhanced Image Capture with Counter
# ========================
def capture_faces_with_counter(user_id, name, num_images=50, folder=STUDENTS_IMG_DIR):
    user_folder = os.path.join(folder, f"{user_id}_{name}")
    create_folder(user_folder)
    cap = cv2.VideoCapture(0)
    count = 0
    print(f"Starting capture for {user_id} ({num_images} images). Press 'c' to capture, 'q' to quit.")
    
    while count < num_images:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Add counter display overlay
        count_display = f"Captured: {count}/{num_images}"
        cv2.putText(frame, count_display, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Press 'c' to capture, 'q' to quit", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        cv2.imshow("Capture Faces - Press C to capture", frame)
        key = cv2.waitKey(1)
        if key == ord("c"):
            img_path = os.path.join(user_folder, f"{count}.jpg")
            cv2.imwrite(img_path, frame)
            print(f"Saved {img_path}")
            count += 1
        elif key == ord("q"):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    return count

# ========================
# Utilities
# ========================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    return hash_password(password) == hashed

def create_folder(path):
    os.makedirs(path, exist_ok=True)

def create_excel(path, columns):
    if not os.path.exists(path):
        df = pd.DataFrame(columns=columns)
        df.to_excel(path, index=False)

def read_excel(file):
    if not os.path.exists(file):
        return pd.DataFrame()
    try:
        return pd.read_excel(file)
    except Exception:
        return pd.DataFrame()

def save_excel(df, file):
    create_folder(os.path.dirname(file))
    df.to_excel(file, index=False)

def append_row(file, data_dict):
    df = read_excel(file)
    df = pd.concat([df, pd.DataFrame([data_dict])], ignore_index=True)
    save_excel(df, file)

def play_sound_granted():
    try:
        if WINSOUND_AVAILABLE:
            winsound.Beep(1200, 200)
        elif PLAYSOUND_AVAILABLE:
            playsound('sounds/granted.mp3', block=False)
        else:
            sys.stdout.write('\a')
    except Exception:
        pass

def play_sound_denied():
    try:
        if WINSOUND_AVAILABLE:
            winsound.Beep(600, 400)
        elif PLAYSOUND_AVAILABLE:
            playsound('sounds/denied.mp3', block=False)
        else:
            sys.stdout.write('\a')
    except Exception:
        pass

# ========================
# Contact Information
# ========================
def contact_us():
    contact_message = """
UMU SmartCaf Support

Email: smartcaf@umu.ac.ug
Phone: +256-708-419-371

Designed By: Kato Joseph Bwanika
Registration: 2023-B291-11709
Uganda Martyrs University
"""
    messagebox.showinfo("Contact Us", contact_message)
# ========================
# Initialization
# ========================
def initialize_data():
    create_folder(DATA_EXCEL_DIR)
    create_folder(STUDENTS_IMG_DIR)
    create_folder(STAFF_IMG_DIR)
    create_folder(ATTENDANCE_IMG_DIR)
    create_folder(REPORTS_DIR)
    create_folder(TRAINER_DIR)
    create_folder(ATTENDANCE_CSV_DIR)
    initialize_training_password()

    create_excel(os.path.join(DATA_EXCEL_DIR,"students.xlsx"), [
        "student_id","full_name","course","email","phone","profile_photo_path",
        "payment_status","role","password_hash","created_at"
    ])
    create_excel(os.path.join(DATA_EXCEL_DIR,"staff.xlsx"), [
        "staff_id","full_name","department","email","profile_photo_path",
        "role","password_hash","created_at"
    ])
    create_excel(os.path.join(DATA_EXCEL_DIR,"admins.xlsx"), [
        "admin_id","full_name","email","password_hash","created_at","role"
    ])
    create_excel(os.path.join(DATA_EXCEL_DIR,"payments.xlsx"), [
        "student_id","amount_paid","payment_date","source","notes"
    ])
    create_excel(os.path.join(DATA_EXCEL_DIR,"attendance.xlsx"), [
        "attendance_id","user_id","user_role","full_name","meal_type","timestamp",
        "payment_status","confidence","photo_path","override_by","override_reason"
    ])
    create_excel(os.path.join(DATA_EXCEL_DIR,"meal_sessions.xlsx"), [
        "date","meal_type","start_time","end_time","notes"
    ])

    # default admin
    admins_file = os.path.join(DATA_EXCEL_DIR, "admins.xlsx")
    admins_df = read_excel(admins_file)
    if admins_df.empty:
        append_row(admins_file, {
            "admin_id": "A001",
            "full_name": "Default Admin",
            "email": "admin@umu.local",
            "password_hash": hash_password("admin123"),
            "created_at": datetime.now().strftime("%Y-%m-%d"),
            "role": "admin"
        })

# ========================
# LBPH Train & Recognize (ONLY RECOGNITION ENGINE)
# ========================
def train_LBPH(folder=STUDENTS_IMG_DIR, output_file=TRAINER_FILE):
    if not lbph_available:
        print("LBPH (cv2.face) not available. Install opencv-contrib-python to enable LBPH.")
        return False
    face_cascade_path = HAAR_CASCADE_FILE
    if not face_cascade_path:
        print("Haar cascade not found. Place 'haarcascade_frontalface_default.xml' in working directory.")
        return False
    cascade = cv2.CascadeClassifier(face_cascade_path)
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    labels = {}
    faces = []
    ids = []
    label_id = 0
    
    # Count total images for progress
    total_images = 0
    for user_folder in os.listdir(folder):
        path = os.path.join(folder, user_folder)
        if os.path.isdir(path):
            total_images += len([f for f in os.listdir(path) if f.endswith(('.jpg', '.png', '.jpeg'))])
    
    processed = 0
    for user_folder in os.listdir(folder):
        path = os.path.join(folder, user_folder)
        if not os.path.isdir(path):
            continue
        uid = user_folder.split('_')[0]
        if uid not in labels:
            labels[uid] = label_id
            label_id += 1
        for img_file in os.listdir(path):
            if not img_file.endswith(('.jpg', '.png', '.jpeg')):
                continue
            img_path = os.path.join(path, img_file)
            try:
                img = cv2.imread(img_path)
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                faces_rects = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
                for (x,y,w,h) in faces_rects:
                    faces.append(gray[y:y+h, x:x+w])
                    ids.append(labels[uid])
                
                processed += 1
                progress = (processed / total_images) * 100 if total_images > 0 else 0
                print(f"LBPH Training progress: {processed}/{total_images} ({progress:.1f}%)")
                
            except Exception as e:
                print(f"Error reading {img_path}: {e}")
                processed += 1
                
    if len(faces) == 0:
        print("No faces found for LBPH training.")
        return False
    recognizer.train(faces, pd.Series(ids).astype('int').values)
    recognizer.write(output_file)
    with open(os.path.join(TRAINER_DIR, 'lbph_labels.pkl'), 'wb') as f:
        pickle.dump(labels, f)
    print(f"LBPH trainer saved to {output_file}")
    return True

def recognize_LBPH_from_frame(frame, threshold=LBPH_THRESHOLD):
    results = []
    if not lbph_available or not os.path.exists(TRAINER_FILE) or not HAAR_CASCADE_FILE:
        return results
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(TRAINER_FILE)
    except Exception as e:
        print("Failed to load LBPH recognizer:", e)
        return results
    with open(os.path.join(TRAINER_DIR, 'lbph_labels.pkl'), 'rb') as f:
        labels = pickle.load(f)
    rev_labels = {v:k for k,v in labels.items()}
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    cascade = cv2.CascadeClassifier(HAAR_CASCADE_FILE)
    faces_rects = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
    for (x,y,w,h) in faces_rects:
        roi = gray[y:y+h, x:x+w]
        try:
            label, conf = recognizer.predict(roi)
            uid = rev_labels.get(label, None)
            if conf <= threshold:
                confidence = round(max(0.0, 1.0 - (conf/threshold)), 2)
                full_name = uid
                role = 'student'
                if str(uid).startswith('ST'):
                    role = 'staff'
                elif str(uid).startswith('A'):
                    role = 'admin'
                results.append({
                    "id": uid,
                    "full_name": full_name,
                    "role": role,
                    "confidence": confidence,
                    "photo_region": (x,y,w,h)
                })
        except Exception:
            continue
    return results

# ========================
# Optimized Recognition Session (LBPH ONLY)
# ========================
def run_recognition_session(meal, current_user, max_faces=5, threshold=0.85, duration_seconds=30, continuous=False):
    recognitions = {}
    cap = cv2.VideoCapture(0)
    
    # Optimize camera settings for real-time performance
    cap.set(cv2.CAP_PROP_FPS, 30)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    start_time = time.time()
    if not cap.isOpened():
        messagebox.showerror("Camera error", "Unable to open camera.")
        return []

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # LBPH pipeline only - much faster processing
        try:
            lbph_results = recognize_LBPH_from_frame(frame)
            for r in lbph_results:
                uid = r['id']
                conf = r['confidence']
                role = r.get('role', 'student')
                if uid not in recognitions or recognitions[uid]['confidence'] < conf:
                    recognitions[uid] = {
                        "id": uid, 
                        "full_name": r.get('full_name', uid), 
                        "role": role, 
                        "confidence": conf, 
                        "frame": frame.copy(), 
                        "box": r.get('photo_region', None)
                    }
        except Exception as e:
            print(f"LBPH recognition error: {e}")

        # Real-time display with performance info
        mode_text = "Continuous Mode - " if continuous else ""
        fps_text = "LBPH - Real-time Recognition"
        cv2.putText(frame, f"{mode_text}{fps_text}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(frame, "Press 'q' to stop", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        cv2.imshow("Recognition - Press Q to accept and quit", frame)
        
        # Break conditions
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        if not continuous and time.time() - start_time > duration_seconds:
            break

    cap.release()
    cv2.destroyAllWindows()
    return list(recognitions.values())

# ========================
# Attendance helpers
# ========================
def has_already_marked(user_id, meal_type, check_date=None):
    if check_date is None:
        check_date = date.today().strftime("%Y-%m-%d")
    att = read_excel(os.path.join(DATA_EXCEL_DIR, 'attendance.xlsx'))
    if att.empty:
        return False
    att['date_only'] = pd.to_datetime(att['timestamp']).dt.strftime('%Y-%m-%d')
    found = att[(att['user_id'] == user_id) & (att['meal_type'] == meal_type) & (att['date_only'] == check_date)]
    return not found.empty

def check_payment_status(user_id):
    students = read_excel(os.path.join(DATA_EXCEL_DIR, "students.xlsx"))
    if students.empty:
        return "Unknown"
    row = students[students['student_id'] == user_id]
    if row.empty:
        return "Unknown"
    return str(row.iloc[0].get('payment_status', 'Pending'))

def save_attendance_image(frame, uid):
    create_folder(ATTENDANCE_IMG_DIR)
    now = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{uid}_{now}.jpg"
    path = os.path.join(ATTENDANCE_IMG_DIR, filename)
    try:
        cv2.imwrite(path, frame)
        return path
    except Exception:
        return ""

def append_daily_csv(row_dict):
    create_folder(ATTENDANCE_CSV_DIR)
    today = date.today().strftime("%Y-%m-%d")
    csv_path = os.path.join(ATTENDANCE_CSV_DIR, f"Attendance_{today}.csv")
    if not os.path.exists(csv_path):
        pd.DataFrame([row_dict]).to_csv(csv_path, index=False)
    else:
        df = pd.read_csv(csv_path)
        df = pd.concat([df, pd.DataFrame([row_dict])], ignore_index=True)
        df.to_csv(csv_path, index=False)

# ========================
# GUI Classes
# ========================
class SplashScreen:
    def __init__(self, root, on_close):
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.configure(bg=UMU_MAROON)
        w = 600; h = 300
        sw = root.winfo_screenwidth(); sh = root.winfo_screenheight()
        x = (sw - w)//2; y = (sh - h)//2
        self.win.geometry(f"{w}x{h}+{x}+{y}")
        tk.Label(self.win, text="UMU SmartCaf", font=("Arial", 28, "bold"), bg=UMU_MAROON, fg=UMU_GOLD).pack(expand=True)
        tk.Label(self.win, text="Attendance & Access Control System", bg=UMU_MAROON, fg=UMU_WHITE).pack()
        tk.Label(self.win, text="Designed by: Kato Joseph Bwanika Reg:2023-B291-11709", bg=UMU_MAROON, fg=UMU_WHITE).pack(side="bottom", pady=10)
        self.win.after(2000, lambda: self.close(on_close))

    def close(self, on_close):
        self.win.destroy()
        on_close()

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.configure(bg=UMU_MAROON)
        self.create_widgets()

    def create_widgets(self):
        frame = tk.Frame(self.root, bg=UMU_WHITE, padx=30, pady=30)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(frame, text="UMU SmartCaf Login", font=("Arial", 20), bg=UMU_WHITE, fg=UMU_MAROON).pack(pady=10)
        tk.Label(frame, text="Email:", bg=UMU_WHITE).pack(pady=5)
        self.email_entry = tk.Entry(frame, width=30)
        self.email_entry.pack(pady=5)
        tk.Label(frame, text="Password:", bg=UMU_WHITE).pack(pady=5)
        self.pass_entry = tk.Entry(frame, show="*", width=30)
        self.pass_entry.pack(pady=5)
        tk.Button(frame, text="Login", bg=UMU_GOLD, fg=UMU_MAROON, width=20, command=self.login).pack(pady=15)

    def login(self):
        email = self.email_entry.get()
        password = self.pass_entry.get()
        admins = read_excel(os.path.join(DATA_EXCEL_DIR, "admins.xlsx"))
        staff = read_excel(os.path.join(DATA_EXCEL_DIR, "staff.xlsx"))
        students = read_excel(os.path.join(DATA_EXCEL_DIR, "students.xlsx"))
        user = None
        role = None
        for df, r in [(admins, "admin"), (staff, "staff"), (students, "student")]:
            if 'email' not in df.columns:
                continue
            record = df[df['email'] == email]
            if not record.empty:
                user = record.iloc[0]
                role = r
                break
        if user is None:
            messagebox.showerror("Error", "User not found")
            return
        if verify_password(password, user['password_hash']):
            messagebox.showinfo("Success", f"Welcome {user['full_name']}")
            self.root.withdraw()
            if role == "admin":
                dashboard = tk.Toplevel()
                AdminDashboard(dashboard, user)
            elif role == "staff":
                dashboard = tk.Toplevel()
                StaffDashboard(dashboard, user)
            else:
                dashboard = tk.Toplevel()
                AdminDashboard(dashboard, user)
        else:
            messagebox.showerror("Error", "Incorrect password")

class AdminDashboard:
    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.root.title(f"Admin Dashboard - {user['full_name']}")
        self.root.geometry("1100x750")
        
        self.create_menu_bar()
        self.create_ui()

    def create_menu_bar(self):
        menubar = tk.Menu(self.root)
        helpmenu = tk.Menu(menubar, tearoff=0)
        helpmenu.add_command(label="Change Training Password", command=change_training_password)
        helpmenu.add_command(label="Contact Support", command=contact_us)
        helpmenu.add_separator()
        helpmenu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="Help", menu=helpmenu)
        self.root.config(menu=menubar)

    def create_ui(self):
        self.sidebar = tk.Frame(self.root, bg=UMU_MAROON, width=220)
        self.sidebar.pack(side="left", fill="y")
        
        # Live Clock Display
        clock_frame = tk.Frame(self.sidebar, bg=UMU_MAROON)
        clock_frame.pack(pady=10)
        self.clock_label = tk.Label(clock_frame, text="", bg=UMU_MAROON, fg=UMU_GOLD, font=("Arial", 12, "bold"))
        self.clock_label.pack()
        self.tick()
        
        tk.Label(self.sidebar, text="UMU SmartCaf", bg=UMU_MAROON, fg=UMU_GOLD, font=("Arial", 16, "bold")).pack(pady=20)
        tk.Button(self.sidebar, text="User Management", width=20, command=self.open_user_mgmt).pack(pady=6)
        tk.Button(self.sidebar, text="Attendance Panel", width=20, command=self.open_attendance).pack(pady=6)
        tk.Button(self.sidebar, text="Payment Panel", width=20, command=self.open_payment).pack(pady=6)
        tk.Button(self.sidebar, text="Reports", width=20, command=self.open_reports).pack(pady=6)
        tk.Button(self.sidebar, text="Train LBPH Model", width=20, command=self.train_lbph_ui).pack(pady=6)
        tk.Button(self.sidebar, text="Contact Support", width=20, command=contact_us).pack(pady=6)
        tk.Button(self.sidebar, text="Logout", width=20, command=self.logout).pack(side="bottom", pady=20)
        
        self.content = tk.Frame(self.root, bg=UMU_WHITE)
        self.content.pack(side="right", fill="both", expand=True)
        
        # Status Frame
        self.status_frame = tk.Frame(self.content, bg=UMU_WHITE, height=30)
        self.status_frame.pack(side='bottom', fill='x')
        self.status_label = tk.Label(self.status_frame, text="System Ready - LBPH Optimized", bg=UMU_WHITE, font=("Arial", 10))
        self.status_label.pack(side='left', padx=10)

    def tick(self):
        time_string = time.strftime('%H:%M:%S')
        self.clock_label.config(text=time_string)
        self.clock_label.after(200, self.tick)

    def open_user_mgmt(self):
        UserManagement(self.content)

    def open_attendance(self):
        AttendancePanel(self.content, self.user)

    def open_payment(self):
        PaymentPanel(self.content)

    def open_reports(self):
        ReportsPanel(self.content)

    def train_lbph_ui(self):
        if not lbph_available:
            messagebox.showwarning("LBPH Unavailable", "LBPH (cv2.face) is not available. Install opencv-contrib-python to enable.")
            return
        if not HAAR_CASCADE_FILE:
            messagebox.showwarning("Haar Cascade Missing", "Haar cascade file not found. Place 'haarcascade_frontalface_default.xml' in working directory.")
            return
        
        if require_training_password():
            threading.Thread(target=lambda: (train_LBPH(), messagebox.showinfo("LBPH", "LBPH training finished.")), daemon=True).start()
            messagebox.showinfo("Training", "LBPH training started in background. Trainner.yml will be saved to data/TrainingImageLabel/Trainner.yml")
        else:
            messagebox.showerror("Access Denied", "Training password required")

    def logout(self):
        self.root.destroy()

class StaffDashboard(AdminDashboard):
    def __init__(self, root, user):
        super().__init__(root, user)
        self.root.title(f"Staff Dashboard - {user['full_name']}")

class UserManagement:
    def __init__(self, parent):
        for widget in parent.winfo_children():
            widget.destroy()
        self.parent = parent
        self.frame = tk.Frame(parent, bg=UMU_WHITE)
        self.frame.pack(fill="both", expand=True)
        self.create_ui()

    def create_ui(self):
        tk.Label(self.frame, text="User Management", font=("Arial", 18), bg=UMU_WHITE).pack(pady=10)
        self.tree = ttk.Treeview(self.frame, columns=("ID", "Name", "Email", "Role"), show="headings")
        for col in ("ID", "Name", "Email", "Role"):
            self.tree.heading(col, text=col)
        self.tree.pack(fill="both", expand=True)
        btn_frame = tk.Frame(self.frame, bg=UMU_WHITE)
        btn_frame.pack(pady=8)
        tk.Button(btn_frame, text="Add Student", command=self.add_student).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Add Staff", command=self.add_staff).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Edit User", command=self.edit_user).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Delete User", command=self.delete_user).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Capture Faces", command=self.capture_faces_ui).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Refresh", command=self.load_users).pack(side="left", padx=5)
        self.load_users()

    def load_users(self):
        self.tree.delete(*self.tree.get_children())
        students = read_excel(os.path.join(DATA_EXCEL_DIR, "students.xlsx"))
        staff = read_excel(os.path.join(DATA_EXCEL_DIR, "staff.xlsx"))
        admins = read_excel(os.path.join(DATA_EXCEL_DIR, "admins.xlsx"))
        for _, row in students.iterrows():
            self.tree.insert("", "end", values=(row['student_id'], row['full_name'], row.get('email', ''), "Student"))
        for _, row in staff.iterrows():
            self.tree.insert("", "end", values=(row['staff_id'], row['full_name'], row.get('email', ''), "Staff"))
        for _, row in admins.iterrows():
            self.tree.insert("", "end", values=(row['admin_id'], row['full_name'], row.get('email', ''), "Admin"))

    def add_student(self):
        self.add_user_window("student")

    def add_staff(self):
        self.add_user_window("staff")

    def add_user_window(self, role):
        win = tk.Toplevel(self.frame)
        win.title(f"Add {role.capitalize()}")
        
        auto_id = get_next_serial(role)
        
        tk.Label(win, text="Full Name").pack(pady=5)
        name_entry = tk.Entry(win)
        name_entry.pack(pady=5)
        
        tk.Label(win, text="Email").pack(pady=5)
        email_entry = tk.Entry(win)
        email_entry.pack(pady=5)
        
        tk.Label(win, text="Password").pack(pady=5)
        pass_entry = tk.Entry(win, show='*')
        pass_entry.pack(pady=5)
        
        id_label = tk.Label(win, text=f"Auto-generated ID: {auto_id}", fg="blue")
        id_label.pack(pady=5)

        def save_user():
            name = name_entry.get().strip()
            email = email_entry.get().strip()
            password = pass_entry.get().strip() or "password123"
            
            if role == "student":
                append_row(os.path.join(DATA_EXCEL_DIR, "students.xlsx"), {
                    "student_id": auto_id, "full_name": name, "course": "", "email": email, "phone": "",
                    "profile_photo_path": "", "payment_status": "Pending", "role": "student",
                    "password_hash": hash_password(password), "created_at": datetime.now().strftime('%Y-%m-%d')
                })
            elif role == "staff":
                append_row(os.path.join(DATA_EXCEL_DIR, "staff.xlsx"), {
                    "staff_id": auto_id, "full_name": name, "department": "", "email": email,
                    "profile_photo_path": "", "role": "staff", "password_hash": hash_password(password), "created_at": datetime.now().strftime('%Y-%m-%d')
                })
            messagebox.showinfo("Success", f"{role.capitalize()} added successfully with ID: {auto_id}!")
            win.destroy()
            self.load_users()

        tk.Button(win, text="Save", command=save_user).pack(pady=10)

    def get_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No selection", "Please select a user from the list")
            return None
        vals = self.tree.item(sel[0])['values']
        return vals

    def edit_user(self):
        vals = self.get_selected()
        if not vals:
            return
        uid, name, email, role = vals
        if role == 'Student':
            df_file = os.path.join(DATA_EXCEL_DIR, 'students.xlsx')
            df = read_excel(df_file)
            rec = df[df['student_id'] == uid].iloc[0]
        elif role == 'Staff':
            df_file = os.path.join(DATA_EXCEL_DIR, 'staff.xlsx')
            df = read_excel(df_file)
            rec = df[df['staff_id'] == uid].iloc[0]
        else:
            df_file = os.path.join(DATA_EXCEL_DIR, 'admins.xlsx')
            df = read_excel(df_file)
            rec = df[df['admin_id'] == uid].iloc[0]

        win = tk.Toplevel(self.frame)
        win.title('Edit User')
        tk.Label(win, text='Full Name').pack(pady=5)
        name_entry = tk.Entry(win)
        name_entry.insert(0, rec['full_name'])
        name_entry.pack(pady=5)
        tk.Label(win, text='Email').pack(pady=5)
        email_entry = tk.Entry(win)
        email_entry.insert(0, rec.get('email', ''))
        email_entry.pack(pady=5)

        def save_changes():
            new_name = name_entry.get().strip()
            new_email = email_entry.get().strip()
            df.loc[df.index[df[df.columns[0]] == uid][0], 'full_name'] = new_name
            if 'email' in df.columns:
                df.loc[df.index[df[df.columns[0]] == uid][0], 'email'] = new_email
            save_excel(df, df_file)
            messagebox.showinfo('Saved', 'User updated')
            win.destroy()
            self.load_users()

        tk.Button(win, text='Save', command=save_changes).pack(pady=10)

    def delete_user(self):
        vals = self.get_selected()
        if not vals:
            return
        uid, name, email, role = vals
        if not messagebox.askyesno('Confirm', f'Delete {name} ({uid})?'):
            return
        if role == 'Student':
            df_file = os.path.join(DATA_EXCEL_DIR, 'students.xlsx')
            df = read_excel(df_file)
            df = df[df['student_id'] != uid]
            save_excel(df, df_file)
        elif role == 'Staff':
            df_file = os.path.join(DATA_EXCEL_DIR, 'staff.xlsx')
            df = read_excel(df_file)
            df = df[df['staff_id'] != uid]
            save_excel(df, df_file)
        else:
            df_file = os.path.join(DATA_EXCEL_DIR, 'admins.xlsx')
            df = read_excel(df_file)
            df = df[df['admin_id'] != uid]
            save_excel(df, df_file)
        messagebox.showinfo('Deleted', 'User deleted')
        self.load_users()

    def capture_faces_ui(self):
        vals = self.get_selected()
        if not vals:
            return
        uid, name, email, role = vals
        num = simpledialog.askinteger('Number of images', 'How many images to capture?', initialvalue=50, minvalue=5, maxvalue=300)
        if not num:
            return
        threading.Thread(target=lambda: capture_faces_with_counter(uid, name.replace(' ', '_'), num), daemon=True).start()
        messagebox.showinfo('Capturing', f'Face capture started for {name}. Press c to capture in the camera window.')

# ========================
# Attendance Panel (Optimized)
# ========================
class AttendancePanel:
    def __init__(self, parent, current_user):
        for widget in parent.winfo_children():
            widget.destroy()
        self.parent = parent
        self.user = current_user
        self.frame = tk.Frame(parent, bg=UMU_WHITE)
        self.frame.pack(fill="both", expand=True)
        self.lockouts = LOCKOUTS
        self.session_count = 0
        self.create_ui()

    def create_ui(self):
        tk.Label(self.frame, text="Attendance Panel", font=("Arial", 18), bg=UMU_WHITE).pack(pady=10)
        controls = tk.Frame(self.frame, bg=UMU_WHITE)
        controls.pack(pady=5)
        
        tk.Label(controls, text='Meal Type:').pack(side='left', padx=5)
        self.meal_var = tk.StringVar(value='Lunch')
        meal_menu = ttk.Combobox(controls, textvariable=self.meal_var, values=['Breakfast', 'Lunch', 'Supper'], state='readonly')
        meal_menu.pack(side='left')
        
        self.continuous_var = tk.BooleanVar()
        ttk.Checkbutton(controls, text="Continuous Mode", variable=self.continuous_var).pack(side='left', padx=8)
        
        tk.Button(controls, text='Start Recognition & Mark', command=self.start_recognition).pack(side='left', padx=8)
        tk.Button(controls, text='Manual Mark (Admin)', command=self.manual_mark).pack(side='left', padx=8)
        
        self.session_label = tk.Label(controls, text="Session Attendance: 0", bg=UMU_WHITE, fg=UMU_MAROON, font=("Arial", 10, "bold"))
        self.session_label.pack(side='left', padx=20)
        
        tree_frame = tk.Frame(self.frame, bg=UMU_WHITE)
        tree_frame.pack(fill='x', padx=10, pady=5)
        
        self.attendance_tree = ttk.Treeview(tree_frame, columns=("ID", "Name", "Time", "Status", "Confidence"), show="headings", height=8)
        for col in ("ID", "Name", "Time", "Status", "Confidence"):
            self.attendance_tree.heading(col, text=col)
            self.attendance_tree.column(col, width=120)
        self.attendance_tree.pack(fill='x')
        
        self.attendance_tree.tag_configure('high', background='#d4edda')
        self.attendance_tree.tag_configure('medium', background='#fff3cd')
        
        self.log_text = tk.Text(self.frame, height=12)
        self.log_text.pack(fill='both', expand=True, padx=10, pady=10)

    def start_recognition(self):
        self.log('Starting LBPH recognition... (camera will open)') 
        threading.Thread(target=self.recognition_thread, daemon=True).start()

    def recognition_thread(self):
        meal = self.meal_var.get()
        continuous = self.continuous_var.get()
        recognized = run_recognition_session(meal, self.user, threshold=0.85, duration_seconds=30, continuous=continuous)
        
        if not recognized:
            self.log('No faces recognized with required confidence.')
            return
            
        for r in recognized:
            uid = r['id']
            last_denied = self.lockouts.get(uid)
            if last_denied and (time.time() - last_denied) < LOCKOUT_SECONDS:
                self.log(f"{r['full_name']} ({uid}) is in lockout for denied access. Skipping.")
                continue

            payment_status = check_payment_status(uid)
            if r['role'] == 'staff':
                payment_status = 'Bypassed'

            if payment_status.lower() not in ['paid', 'yes', 'true', '1', 'bypassed']:
                self.lockouts[uid] = time.time()
                play_sound_denied()
                messagebox.showerror('Access Denied', f"{r['full_name']} ({uid}) - Payment status: {payment_status}")
                img_path = ""
                if 'frame' in r:
                    img_path = save_attendance_image(r['frame'], uid)
                now = datetime.now()
                row = {
                    'attendance_id': f"A{int(datetime.timestamp(now))}",
                    'user_id': uid,
                    'user_role': r['role'],
                    'full_name': r['full_name'],
                    'meal_type': meal,
                    'timestamp': now.strftime('%Y-%m-%d %H:%M:%S'),
                    'payment_status': payment_status,
                    'confidence': r.get('confidence', 0),
                    'photo_path': img_path,
                    'override_by': '',
                    'override_reason': 'Denied - unpaid'
                }
                append_row(os.path.join(DATA_EXCEL_DIR, 'attendance.xlsx'), row)
                append_daily_csv(row)
                
                confidence = r.get('confidence', 0)
                confidence_tag = 'high' if confidence > 0.8 else 'medium'
                self.attendance_tree.insert("", "end", values=(
                    r['id'], 
                    r['full_name'], 
                    datetime.now().strftime('%H:%M:%S'), 
                    "DENIED", 
                    f"{confidence*100:.1f}%"
                ), tags=(confidence_tag,))
                
                self.log(f"Denied {r['full_name']} ({uid}) for {meal} - payment {payment_status}")
                continue

            if has_already_marked(uid, meal):
                self.log(f"{r['full_name']} already marked for {meal} today. Skipping.")
                continue

            play_sound_granted()
            messagebox.showinfo('Access Granted', f"{r['full_name']} ({uid}) - Enjoy your meal ({meal})")
            img_path = ""
            if 'frame' in r:
                img_path = save_attendance_image(r['frame'], uid)
            now = datetime.now()
            row = {
                'attendance_id': f"A{int(datetime.timestamp(now))}",
                'user_id': uid,
                'user_role': r['role'],
                'full_name': r['full_name'],
                'meal_type': meal,
                'timestamp': now.strftime('%Y-%m-%d %H:%M:%S'),
                'payment_status': payment_status,
                'confidence': r.get('confidence', 0),
                'photo_path': img_path,
                'override_by': '',
                'override_reason': ''
            }
            append_row(os.path.join(DATA_EXCEL_DIR, 'attendance.xlsx'), row)
            append_daily_csv(row)
            
            confidence = r.get('confidence', 0)
            confidence_tag = 'high' if confidence > 0.8 else 'medium'
            self.attendance_tree.insert("", "end", values=(
                r['id'], 
                r['full_name'], 
                datetime.now().strftime('%H:%M:%S'), 
                "GRANTED", 
                f"{confidence*100:.1f}%"
            ), tags=(confidence_tag,))
            
            self.session_count += 1
            self.update_session_display()
            
            self.log(f"Marked {r['full_name']} ({r['id']}) for {meal} (conf={r.get('confidence',0)})")

    def update_session_display(self):
        self.session_label.config(text=f"Session Attendance: {self.session_count}")

    def manual_mark(self):
        if self.user['role'] != 'admin':
            messagebox.showerror('Not allowed', 'Only admins can manually mark and override.')
            return
        uid = simpledialog.askstring('User ID', 'Enter user ID to mark:')
        if not uid:
            return
        meal = self.meal_var.get()
        if has_already_marked(uid, meal):
            if not messagebox.askyesno('Already marked', 'Already marked. Do you want to override?'):
                return
            reason = simpledialog.askstring('Override reason', 'Provide override reason:')
            now = datetime.now()
            append_row(os.path.join(DATA_EXCEL_DIR, 'attendance.xlsx'), {
                'attendance_id': f"A{int(datetime.timestamp(now))}",
                'user_id': uid,
                'user_role': 'student',
                'full_name': uid,
                'meal_type': meal,
                'timestamp': now.strftime('%Y-%m-%d %H:%M:%S'),
                'payment_status': 'Pending',
                'confidence': 0,
                'photo_path': '',
                'override_by': self.user['full_name'],
                'override_reason': reason or ''
            })
            
            self.attendance_tree.insert("", "end", values=(
                uid, uid, datetime.now().strftime('%H:%M:%S'), "MANUAL OVERRIDE", "0.0%"
            ))
            
            self.log(f"Manual override marked for {uid} by {self.user['full_name']}")
        else:
            now = datetime.now()
            append_row(os.path.join(DATA_EXCEL_DIR, 'attendance.xlsx'), {
                'attendance_id': f"A{int(datetime.timestamp(now))}",
                'user_id': uid,
                'user_role': 'student',
                'full_name': uid,
                'meal_type': meal,
                'timestamp': now.strftime('%Y-%m-%d %H:%M:%S'),
                'payment_status': 'Pending',
                'confidence': 0,
                'photo_path': '',
                'override_by': self.user['full_name'],
                'override_reason': 'Manual mark'
            })
            
            self.attendance_tree.insert("", "end", values=(
                uid, uid, datetime.now().strftime('%H:%M:%S'), "MANUAL", "0.0%"
            ))
            
            self.log(f"Manually marked {uid} for {meal}")

    def log(self, text):
        self.log_text.insert(tk.END, f"{datetime.now().strftime('%H:%M:%S')} - {text}\n")
        self.log_text.see(tk.END)

# [PaymentPanel and ReportsPanel remain exactly the same as in your original code]
# ... (Include your existing PaymentPanel and ReportsPanel classes here)

class PaymentPanel:
    def __init__(self, parent):
        for widget in parent.winfo_children():
            widget.destroy()
        self.parent = parent
        self.frame = tk.Frame(parent, bg=UMU_WHITE)
        self.frame.pack(fill='both', expand=True)
        self.create_ui()
        self.load_payments()

    def create_ui(self):
        tk.Label(self.frame, text='Payment Management', font=("Arial", 18), bg=UMU_WHITE).pack(pady=10)
        tk.Button(self.frame, text='Upload Payment Excel', command=self.upload_excel).pack(pady=5)
        btns = tk.Frame(self.frame, bg=UMU_WHITE)
        btns.pack(pady=5)
        tk.Button(btns, text='Mark Paid', command=lambda: self.update_payment_status('Paid')).pack(side='left', padx=5)
        tk.Button(btns, text='Mark Unpaid', command=lambda: self.update_payment_status('Unpaid')).pack(side='left', padx=5)
        tk.Button(btns, text='Export Payments', command=self.export_payments).pack(side='left', padx=5)
        self.tree = ttk.Treeview(self.frame, columns=("StudentID", "Amount", "Date", "Source", "Notes"), show='headings')
        for col in ("StudentID", "Amount", "Date", "Source", "Notes"):
            self.tree.heading(col, text=col)
        self.tree.pack(fill='both', expand=True)

    def load_payments(self):
        self.tree.delete(*self.tree.get_children())
        try:
            payments = read_excel(os.path.join(DATA_EXCEL_DIR, 'payments.xlsx'))
            for _, row in payments.iterrows():
                self.tree.insert('', 'end', values=(row.get('student_id', ''), row.get('amount_paid', ''), row.get('payment_date', ''), row.get('source', ''), row.get('notes', '')))
        except Exception:
            pass

    def upload_excel(self):
        path = filedialog.askopenfilename(title='Select Payment Excel', filetypes=[('Excel files', '*.xlsx')])
        if not path:
            return
        try:
            new_data = pd.read_excel(path)
            old_data = read_excel(os.path.join(DATA_EXCEL_DIR, 'payments.xlsx'))
            combined = pd.concat([old_data, new_data], ignore_index=True)
            save_excel(combined, os.path.join(DATA_EXCEL_DIR, 'payments.xlsx'))
            messagebox.showinfo('Success', 'Payments updated successfully')
            self.load_payments()
        except Exception as e:
            messagebox.showerror('Error', str(e))

    def update_payment_status(self, status):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning('Select', 'Select a payment row first')
            return
        vals = self.tree.item(sel[0])['values']
        sid = vals[0]
        df = read_excel(os.path.join(DATA_EXCEL_DIR, 'students.xlsx'))
        if df.empty:
            messagebox.showerror('No students', 'Student list empty')
            return
        idx = df.index[df['student_id'] == sid]
        if len(idx) == 0:
            messagebox.showerror('Not found', 'Student not found')
            return
        df.at[idx[0], 'payment_status'] = status
        save_excel(df, os.path.join(DATA_EXCEL_DIR, 'students.xlsx'))
        messagebox.showinfo('Updated', f'{sid} payment status set to {status}')

    def export_payments(self):
        df = read_excel(os.path.join(DATA_EXCEL_DIR, 'payments.xlsx'))
        if df.empty:
            messagebox.showwarning('Empty', 'No payments to export')
            return
        path = filedialog.asksaveasfilename(defaultextension='.xlsx', filetypes=[('Excel files', '*.xlsx')])
        if path:
            df.to_excel(path, index=False)
            messagebox.showinfo('Exported', f'Payments exported to {os.path.basename(path)}')
            if REPORTLAB_AVAILABLE:
                pdf_path = os.path.splitext(path)[0] + '.pdf'
                c = report_canvas.Canvas(pdf_path, pagesize=letter)
                text = c.beginText(40, 750)
                text.textLine('Payments Report')
                text.textLine('')
                for _, row in df.iterrows():
                    text.textLine(str(row.to_dict()))
                c.drawText(text)
                c.save()
                messagebox.showinfo('Exported', f'Also saved PDF to {os.path.basename(pdf_path)}')

class ReportsPanel:
    def __init__(self, parent):
        for widget in parent.winfo_children():
            widget.destroy()
        self.parent = parent
        self.frame = tk.Frame(parent, bg=UMU_WHITE)
        self.frame.pack(fill='both', expand=True)
        self.create_ui()

    def create_ui(self):
        tk.Label(self.frame, text='Reports & Analytics', font=("Arial", 18), bg=UMU_WHITE).pack(pady=10)
        controls = tk.Frame(self.frame, bg=UMU_WHITE)
        controls.pack()
        tk.Button(controls, text='Export Attendance (Excel)', command=self.export_attendance).pack(side='left', padx=5)
        tk.Button(controls, text='Attendance Trend Chart', command=self.attendance_trend_chart).pack(side='left', padx=5)
        tk.Button(controls, text='Filter & Show', command=self.filter_and_show).pack(side='left', padx=5)

    def export_attendance(self):
        df = read_excel(os.path.join(DATA_EXCEL_DIR, 'attendance.xlsx'))
        if df.empty:
            messagebox.showwarning('Empty', 'No attendance to export')
            return
        path = filedialog.asksaveasfilename(defaultextension='.xlsx', filetypes=[('Excel files', '*.xlsx')])
        if path:
            df.to_excel(path, index=False)
            messagebox.showinfo('Exported', f'Attendance exported to {os.path.basename(path)}')

    def attendance_trend_chart(self):
        df = read_excel(os.path.join(DATA_EXCEL_DIR, 'attendance.xlsx'))
        if df.empty:
            messagebox.showwarning('Empty', 'No attendance data')
            return
        df['date_only'] = pd.to_datetime(df['timestamp']).dt.date
        trend = df.groupby('date_only').size()
        plt.figure()
        trend.plot()
        plt.title('Attendance Trend')
        plt.xlabel('Date')
        plt.ylabel('Count')
        img_path = os.path.join(REPORTS_DIR, f'attendance_trend_{int(datetime.now().timestamp())}.png')
        plt.savefig(img_path)
        plt.close()
        messagebox.showinfo('Chart saved', f'Chart saved to {img_path}')

    def filter_and_show(self):
        start = simpledialog.askstring('Start date (YYYY-MM-DD)', '')
        end = simpledialog.askstring('End date (YYYY-MM-DD)', '')
        meal = simpledialog.askstring('Meal type (optional)', '')
        df = read_excel(os.path.join(DATA_EXCEL_DIR, 'attendance.xlsx'))
        if df.empty:
            messagebox.showwarning('Empty', 'No data')
            return
        if start:
            df = df[pd.to_datetime(df['timestamp']) >= pd.to_datetime(start)]
        if end:
            df = df[pd.to_datetime(df['timestamp']) <= pd.to_datetime(end) + pd.Timedelta(days=1)]
        if meal:
            df = df[df['meal_type'].str.contains(meal, na=False)]
        win = tk.Toplevel(self.frame)
        win.title('Filtered Attendance')
        tree = ttk.Treeview(win, columns=df.columns.tolist(), show='headings')
        for col in df.columns.tolist():
            tree.heading(col, text=col)
        tree.pack(fill='both', expand=True)
        for _, row in df.head(200).iterrows():
            tree.insert('', 'end', values=list(row.values))

# ========================
# Main
# ========================
def main():
    initialize_data()
    root = tk.Tk()
    root.title('UMU SmartCaf Attendance System - LBPH Optimized')
    root.geometry('1100x750')
    root.resizable(True, True)

    def start_login():
        LoginWindow(root)

    SplashScreen(root, on_close=start_login)
    root.mainloop()

if __name__ == '__main__':
    main()