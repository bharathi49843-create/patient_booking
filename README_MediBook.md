# MediBook: Premium Hospital Management Portal

MediBook is a state-of-the-art, administrative-grade hospital management portal designed for both patients and healthcare providers. It features a stunning glassmorphism design, real-time data processing, and a robust administrative suite.

## 🚀 Features

### For Patients
- **Interactive Booking Wizard:** Step-by-step appointment booking with dynamic doctor selection.
- **Real-time Availability:** Live conflict resolution ensures no double-bookings.
- **My Appointments:** Securely view and manage active bookings with verified email/phone.
- **Self-Service Cancellations:** Patients can cancel their own appointments securely.
- **Ratings & Reviews:** Community trust system with 1-5 star ratings and professional feedback.
- **Doctor Profiles:** Interactive glassmorphism modals with professional experience and review history.

### For Administrators
- **Executive Analytics:** Live KPI dashboard with animated count-up metrics.
- **Visual Trends:** Dynamic Chart.js integration for appointment distribution tracking.
- **Data Portability:** One-click CSV export for offline reporting and Excel integration.
- **Advanced Management:** Real-time search, interactive table sorting, and status lifecycle management.
- **Dark Mode:** Premium, theme-aware dashboard with localStorage persistence.
- **Secure Authentication:** Session-based admin login and protected portal access.
- **Message Center:** Integrated contact form management system.

## 🛠️ Technology Stack
- **Backend:** Flask (Python)
- **Database:** MongoDB (Dynamic Collections for Appointments, Doctors, Messages, Reviews)
- **Frontend:** HTML5, Vanilla CSS3 (Custom Variables), JavaScript (ES6+)
- **Visualization:** Chart.js
- **Styling:** Premium Glassmorphism, Responsive Grid Layouts

## ⚙️ Setup Instructions

1. **Install Dependencies:**
   ```bash
   pip install flask pymongo
   ```

2. **MongoDB Setup:**
   Ensure MongoDB is running locally on `localhost:27017`. The app will automatically initialize the `medibook_db` and all required collections.

3. **Run the Application:**
   ```bash
   python app.py
   ```

4. **Access the Portal:**
   - **Patient Portal:** `http://127.0.0.1:5000`
   - **Admin Dashboard:** `http://127.0.0.1:5000/admin` (Default credentials: `admin` / `admin123`)

---
*Built with ❤️ for professional healthcare management.*
