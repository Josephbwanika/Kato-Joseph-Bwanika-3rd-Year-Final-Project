# 🎓 UMU SmartCaf Attendance System

A comprehensive face recognition-based attendance and access control system designed for Uganda Martyrs University Cafeteria with payment enforcement and real-time monitoring.

![UMU SmartCaf](https://img.shields.io/badge/UMU-SmartCaf-maroon) ![Python](https://img.shields.io/badge/Python-3.12-blue) ![OpenCV](https://img.shields.io/badge/OpenCV-4.8-green)

## 📋 Table of Contents
- [Features](#-features)
- [How to Use Each Panel](#-how-to-use-each-panel)
- [User Accounts & Passwords](#-user-accounts--passwords)
- [Installation Guide](#-installation-guide)
- [Quick Start](#-quick-start-guide)
- [System Workflow](#-system-workflow)
- [Configuration](#-configuration)
- [Administration](#-administration)
- [Interface Features](#-interface-features)
- [Troubleshooting](#-troubleshooting)
- [Performance Metrics](#-performance-metrics)
- [Security Notes](#-security-notes)
- [Support](#-support--contact)

## 🚀 Features

### **Facial Recognition**
- **LBPH Face Recognition** - Fast and efficient real-time face detection
- **Live Camera Feed** with optimized performance
- **Face Capture Counter** with progress display
- **Confidence-based Recognition** with color-coded results

### **Attendance Management**
- **Real-time Attendance Marking** with photo capture
- **Meal Session Tracking** (Breakfast, Lunch, Supper)
- **Payment Status Enforcement** - denies access if unpaid
- **Duplicate Entry Prevention** - prevents multiple entries per meal
- **Manual Override** for administrators

### **User Management**
- **Role-based Access** (Admin, Staff, Student)
- **Automatic ID Generation** with sequential numbering
- **Bulk Face Image Capture** with live counter
- **User Profile Management** with photos

### **Payment System**
- **Payment Status Tracking** (Paid/Unpaid)
- **Excel Import/Export** for bulk payments
- **Payment Enforcement** at attendance points
- **Financial Reporting** with PDF export

### **Reporting & Analytics**
- **Real-time Attendance Dashboard** with live treeview
- **Session-based Counter** for current operation
- **Attendance Trend Charts** with matplotlib
- **Filterable Reports** by date and meal type
- **Daily CSV Export** for backup

### **Security Features**
- **Training Password Protection** for model training
- **Lockout Mechanism** for denied attempts
- **Password Hashing** with SHA256
- **Role-based Permissions**
- **Audit Trail** with photo evidence

## 🖥 How to Use Each Panel

### **👥 User Management Panel**

**Purpose:** Add and manage all system users (students, staff, administrators)

**Step-by-Step Usage:**
1. **Access Panel:** Click "User Management" in the main navigation
2. **Add New User:**
   - Click "Add Student" or "Add Staff" button
   - Fill in required details: Name, Email, Department
   - System automatically generates User ID (S001, ST001, etc.)
   - Click "Save" to create the user profile
3. **Capture Face Images:**
   - Select user from the list
   - Click "Capture Faces" button
   - Enter number of images to capture (recommended: 50)
   - Position user in front of camera
   - Press **'c'** key to capture each image
   - Watch live counter: "Captured: X/50 images"
   - Press **'q'** to finish capture session
4. **Edit User:** Select user → Click "Edit" → Update information → Save
5. **Delete User:** Select user → Click "Delete" → Confirm removal

### **📊 Attendance Panel**

**Purpose:** Mark and monitor real-time attendance using facial recognition

**Step-by-Step Usage:**
1. **Access Panel:** Click "Attendance Panel" in main navigation
2. **Configure Session:**
   - Select Meal Type: Breakfast, Lunch, or Supper
   - Choose operation mode: Single or Continuous recognition
3. **Start Recognition:**
   - Click "Start Recognition & Mark" button
   - Camera feed opens - ensure good lighting
   - Users stand in front of camera for recognition
4. **Real-time Results:**
   - **Green Box + "Access Granted":** Successful recognition + paid status
   - **Red Box + "Access Denied":** Unpaid or unrecognized user
   - **Yellow Box:** Low confidence recognition (manual verification needed)
5. **Live Monitoring:**
   - View real-time attendance list in the table
   - See confidence percentages for each recognition
   - Monitor session statistics (total attended, denied)
6. **Stop Session:** Click "Stop" button or press **'q'** in camera window

### **💳 Payment Panel**

**Purpose:** Manage payment status and financial transactions

**Step-by-Step Usage:**
1. **Access Panel:** Click "Payment Panel" in main navigation
2. **View Payment Status:**
   - See list of all users with current payment status
   - Filter by user type (Student/Staff) or payment status
3. **Update Payment Status:**
   - Select user from the list
   - Click "Mark as Paid" or "Mark as Unpaid" button
   - Add payment notes if needed (optional)
4. **Bulk Operations:**
   - Click "Import from Excel" to update multiple users
   - Use template: User ID, Status (Paid/Unpaid), Date
   - Click "Export to Excel" to download current payment data
5. **Generate Receipts:**
   - Select paid users
   - Click "Generate Receipt" to create PDF invoices
   - Receipts include user details, payment date, and transaction ID

### **📈 Reports Panel**

**Purpose:** Generate and analyze attendance reports and statistics

**Step-by-Step Usage:**
1. **Access Panel:** Click "Reports" in main navigation
2. **Select Report Type:**
   - **Attendance Report:** Daily/weekly/monthly attendance summary
   - **Payment Report:** Financial status and payment history
   - **User Activity:** Individual user attendance patterns
3. **Set Filters:**
   - Choose date range (From/To dates)
   - Select specific users or departments
   - Filter by meal types or payment status
4. **Generate Report:**
   - Click "Generate Report" button
   - View results in the table format
   - See visual charts for trend analysis
5. **Export Options:**
   - **PDF Export:** Click "Export to PDF" for printable reports
   - **Excel Export:** Click "Export to Excel" for data analysis
   - **Chart Export:** Save visual charts as PNG images

### **🤖 Train LBPH Model Panel**

**Purpose:** Train the facial recognition system after adding new users

**Step-by-Step Usage:**
1. **Access Panel:** Click "Train LBPH Model" in main navigation
2. **Password Verification:**
   - Enter training password: `admin123`
   - Click "Verify Password" to proceed
3. **Start Training:**
   - Click "Train Model" button
   - Watch progress indicator and status messages
   - System processes all captured face images
4. **Completion:**
   - Wait for "Training completed successfully!" message
   - Training time depends on number of users (typically 1-5 minutes)
   - Model is now ready for recognition

### **📞 Contact Support Panel**

**Purpose:** Get technical assistance and system support

**Step-by-Step Usage:**
1. **Access Panel:** Click "Contact Support" in main navigation
2. **Direct Contact:**
   - Use provided email: smartcaf@umu.ac.ug
   - Call support phone: +256-708-419-371
3. **Submit Support Ticket:**
   - Fill in the support form with your details
   - Describe the issue in detail
   - Select issue category (Technical, Usage, Bug, etc.)
   - Click "Submit Ticket" to send to support team
4. **System Information:**
   - View system version and status
   - Check last backup and database health
   - Access user manuals and documentation

## 👥 User Accounts & Passwords

### **🔐 Default Login Credentials**

#### **Administrator Account**
- **Email:** `admin@umu.local`
- **Password:** `admin123`
- **Role:** Full system access
- **Permissions:** All panels and functions

#### **Staff Account** (Example)
- **Email:** `staff@umu.local` 
- **Password:** `staff123`
- **Role:** Limited access
- **Permissions:** Attendance marking, basic reports

#### **Student Account** (Example)
- **Email:** `student@umu.local`
- **Password:** `student123`
- **Role:** Basic access
- **Permissions:** View own attendance only

### **🔧 System Passwords**

#### **Training Password**
- **Password:** `admin123`
- **Purpose:** Required before training face recognition models
- **Storage:** Hashed in `data/training_password.txt`
- **Hash:** `240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9`

#### **Password Security**
- All passwords are **hashed using SHA256**
- Default passwords should be **changed after first login**
- Training password can be changed via Help menu

## 🛠 Installation Guide

### **Prerequisites**
- Python 3.12.0
- Windows 10/11 (64-bit)
- Webcam
- 4GB RAM minimum (8GB recommended)

### **Step 1: Install Python Packages**
```bash
pip install opencv-python opencv-contrib-python pandas matplotlib pillow reportlab playsound cmake
```

### **Step 2: Required Files**
- `haarcascade_frontalface_default.xml` - Place in project root
- `sounds/` folder (optional) for audio alerts

### **Step 3: Folder Structure**
```
UMU_SmartCaf/
├── main_clean.py
├── haarcascade_frontalface_default.xml
├── sounds/
│   ├── granted.mp3
│   └── denied.mp3
└── data/
    ├── excel/
    │   ├── admins.xlsx
    │   ├── students.xlsx
    │   ├── staff.xlsx
    │   ├── payments.xlsx
    │   ├── attendance.xlsx
    │   └── meal_sessions.xlsx
    ├── images/
    │   ├── students/
    │   ├── staff/
    │   └── attendance/
    ├── TrainingImageLabel/
    └── reports/
```

## 🎯 Quick Start Guide

### **1. First Time Setup**
```bash
python main_clean.py
```
- System auto-creates required folders and files
- Use default admin credentials to login

### **2. Add Users**
1. Go to **User Management**
2. Click **Add Student** or **Add Staff**
3. Fill in details (auto-ID generated)
4. Save user

### **3. Capture Face Images**
1. Select user in User Management
2. Click **Capture Faces**
3. Enter number of images (50 recommended)
4. Press **'c'** to capture, **'q'** to quit
5. Watch live counter: "Captured: X/50"

### **4. Train Recognition Model**
1. Click **Train LBPH Model**
2. Enter training password: `admin123`
3. Wait for completion message

### **5. Mark Attendance**
1. Go to **Attendance Panel**
2. Select meal type
3. Choose **Continuous Mode** for multiple users
4. Click **Start Recognition & Mark**
5. Faces are recognized in real-time
6. Press **'q'** to stop

## 📊 System Workflow

### **Student Registration**
```
Add Student → Capture Faces (50+ images) → Train Model → Ready for Attendance
```

### **Daily Attendance Process**
```
Student Approaches → Face Recognition → Payment Check → 
✓ Access Granted + Photo Saved
✗ Access Denied + Reason Logged
```

### **Payment Enforcement**
- **Paid:** Green access granted
- **Unpaid:** Red access denied + lockout timer
- **Staff:** Bypass payment check

## ⚙️ Configuration

### **LBPH Recognition Settings**
- **Confidence Threshold:** 70.0 (lower = more strict)
- **Training Images:** 50+ per user recommended
- **Recognition Speed:** Real-time (30 FPS optimized)

### **Camera Settings**
- **Resolution:** 640x480 (optimized for speed)
- **Frame Rate:** 30 FPS
- **Auto-optimized** for performance

### **Lockout Settings**
- **Lockout Duration:** 10 seconds
- **Prevents spam** recognition attempts
- **Auto-resets** after timeout

## 🔧 Administration

### **User Management**
- Add/edit/delete students and staff
- Automatic ID generation (S001, ST001, A001)
- Bulk operations supported

### **Payment Management**
- Mark students as Paid/Unpaid
- Import payment data from Excel
- Export payment reports to PDF

### **System Training**
- Password-protected model training
- Progress indicators during training
- Incremental training supported

### **Reports & Analytics**
- Real-time attendance monitoring
- Date-range filtering
- Trend analysis with charts
- Export to Excel and PDF

## 🎨 Interface Features

### **Live Dashboard**
- **Real-time clock** in sidebar
- **Session attendance counter**
- **Color-coded confidence** display
- **Live recognition status**

### **Attendance Panel**
- **Real-time treeview** updates
- **Confidence percentage** display
- **Green/Yellow** color coding
- **Session statistics**

### **Enhanced UX**
- **Live capture counter** during face registration
- **Training progress** indicators
- **Sound alerts** for access decisions
- **Status bar** with system messages

## 🚨 Troubleshooting

### **Common Issues**

#### **Camera Not Working**
```python
# In run_recognition_session(), change camera index:
cap = cv2.VideoCapture(0)  # Try 1, 2 for external cameras
```

#### **Poor Recognition Accuracy**
- Ensure good lighting during capture
- Capture 50+ varied angle images
- Retrain model after adding users
- Check camera focus and resolution

#### **Training Fails**
- Verify `haarcascade_frontalface_default.xml` exists
- Ensure sufficient face images are captured
- Check folder permissions in `data/images/`

#### **System Performance**
- Close other applications during recognition
- Use lower resolution for better FPS
- Ensure adequate lighting for faster detection

### **Error Messages**
- **"LBPH not available"**: Install `opencv-contrib-python`
- **"Haar cascade missing"**: Download `haarcascade_frontalface_default.xml`
- **"Training password required"**: Use `admin123` or change via Help menu

## 📈 Performance Metrics

### **Recognition Speed**
- **Initialization:** 2-3 seconds
- **Face Detection:** 0.1-0.3 seconds per face
- **Continuous Mode:** 5-10 faces per second
- **Camera Latency:** <100ms

### **Accuracy**
- **LBPH Recognition:** 85-95% with proper training
- **False Positives:** <5% with confidence threshold
- **Multiple Faces:** Handles 3-5 faces simultaneously

### **Resource Usage**
- **CPU:** 15-25% during recognition
- **Memory:** 150-250MB typical usage
- **Storage:** 2-5MB per user (50 images)

## 🔒 Security Notes

### **Password Security**
- All passwords are hashed using SHA256
- Training password stored in `data/training_password.txt`
- User passwords stored in Excel files (hashed)

### **Data Protection**
- Attendance photos stored with timestamps
- Audit trail maintained for all actions
- No raw password storage

### **Access Control**
- Role-based permissions enforced
- Training operations password-protected
- Administrative functions require admin role

## 📞 Support & Contact

### **Technical Support**
- **Email:** support@umu.ac.ug
- **Phone:** +256-708-419-371
- **System:** Use "Contact Support" in Help menu

### **Default Credentials Summary**
```
Administrator: admin@umu.ac.ug / admin123
eg: kato@umu.ac.ug
Training Password: admin123
Staff Example: staff@staff.ac.ug / staff123
eg: barbirye@staff.ac.ug
Student Example: student@stud.ac.ug / stud123
eg: john@stud.ac.ug
```

### **Emergency Access**
If admin account is locked:
1. Delete `data/excel/admins.xlsx`
2. Restart system - default admin recreates
3. Change passwords immediately

## 🆘 Quick Reference

### **Keyboard Shortcuts**
- **'c'**: Capture image during face registration
- **'q'**: Quit camera windows
- **F5**: Run in debug mode (VS Code)

### **File Locations**
- **User Data:** `data/excel/`
- **Face Images:** `data/images/students/` or `data/images/staff/`
- **Training Data:** `data/TrainingImageLabel/`
- **Attendance Photos:** `data/images/attendance/`
- **Reports:** `reports/`

### **Best Practices**
1. **Train after adding new users**
2. **Use good lighting** for both capture and recognition
3. **Capture 50+ images** per user for best accuracy
4. **Regularly backup** the `data/` folder
5. **Change default passwords** after setup

---

**Developed by:** Kato Joseph Bwanika  
**Registration:** 2023-B291-11709  
**Institution:** Uganda Martyrs University  
**System:** UMU SmartCaf Attendance & Access Control System

*For technical support or feature requests, contact the development team.*