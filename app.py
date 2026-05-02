from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from pymongo import MongoClient
import datetime
import uuid
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from werkzeug.security import generate_password_hash, check_password_hash
from bson import ObjectId

# Triggering re-seed for doctor login refactor
app = Flask(__name__)
app.secret_key = "super_secret_medibook_key_2026"

# ─── Gmail Configuration ───
GMAIL_USER = "bharathi49843@gmail.com"
GMAIL_APP_PASS = "emnz sobf kkhk zdjv"

def send_notification_email(recipient_email, patient_name, doctor_name, status, date, time):
    try:
        msg = MIMEMultipart()
        msg['From'] = f"MediBook Hospital <{GMAIL_USER}>"
        msg['To'] = recipient_email
        
        if status == "Confirmed":
            subject = "✅ Appointment Confirmed - MediBook Hospital"
            body = f"Dear {patient_name},\n\nYour appointment with {doctor_name} has been CONFIRMED.\n\nDetails:\nDate: {date}\nTime: {time}\nLocation: Mallagunta Street, Opposite Red Cherry School, Tirupati\n\nPlease arrive 15 minutes early.\n\nRegards,\nMediBook Team"
        elif status == "Cancelled":
            subject = "❌ Appointment Update - MediBook Hospital"
            body = f"Dear {patient_name},\n\nWe regret to inform you that your appointment with {doctor_name} on {date} at {time} has been CANCELLED.\n\nPlease contact us at +91 94405 11011 to reschedule.\n\nRegards,\nMediBook Team"
        elif status == "Pending":
            subject = "📝 Appointment Received - MediBook Hospital"
            body = f"Dear {patient_name},\n\nWe have received your appointment request for {doctor_name}.\n\nDetails:\nDate: {date}\nTime: {time}\n\nOur administration team will review your request and confirm shortly. You will receive another email once it is confirmed.\n\nRegards,\nMediBook Team"
        else:
            return # No email for other statuses like 'Completed'
            
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(GMAIL_USER, GMAIL_APP_PASS)
        server.send_message(msg)
        server.quit()
        print(f"Email sent to {recipient_email}")
    except Exception as e:
        print(f"Failed to send email: {e}")

# ─── Doctor Accounts (Now Managed via DB) ───
# Legacy DOCTOR_ACCOUNTS removed in favor of doctors_collection login logic.

# Connect to MongoDB
db_connected = False
try:
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=2000)
    db = client["medibook_db"]
    contacts_collection = db["contacts"]
    appointments_collection = db["appointments"]
    doctors_collection = db["doctors"]
    reviews_collection = db["reviews"]
    users_collection = db["users"]
    pharmacy_collection = db["pharmacy"]
    news_collection = db["news"]
    prescriptions_collection = db["prescriptions"]
    vitals_collection = db["vitals"]
    messages_collection = db["messages"]
    orders_collection = db["orders"]

    def seed_database():
        # Seed Pharmacy if empty
        if pharmacy_collection.count_documents({}) == 0:
            products = [
                {"name": "Digital Blood Pressure Monitor", "category": "Equipment", "price": "₹2,499", "image": "https://images.unsplash.com/photo-1628177142898-93e36e4e3a50?auto=format&fit=crop&q=80&w=400", "rating": 4.9},
                {"name": "N95 Medical Grade Masks (50pk)", "category": "Protection", "price": "₹799", "image": "https://images.unsplash.com/photo-1584622650111-993a426fbf0a?auto=format&fit=crop&q=80&w=400", "rating": 4.7},
                {"name": "Pulse Oximeter", "category": "Equipment", "price": "₹1,200", "image": "https://images.unsplash.com/photo-1584036561566-baf8f5f1b144?auto=format&fit=crop&q=80&w=400", "rating": 4.8},
                {"name": "Advanced First Aid Kit", "category": "Emergency", "price": "₹1,500", "image": "https://images.unsplash.com/photo-1603398938378-e54eab446ddd?auto=format&fit=crop&q=80&w=400", "rating": 5.0}
            ]
            pharmacy_collection.insert_many(products)
            
        # Seed News if empty
        if news_collection.count_documents({}) == 0:
            articles = [
                {"title": "Advancements in Robotic Surgery", "category": "Clinical", "summary": "How MediBook is integrating AI-driven robotics for minimally invasive procedures.", "image": "https://images.unsplash.com/photo-1581093588401-fbb62a02f120?auto=format&fit=crop&q=80&w=600", "date": "24 Oct 2023"},
                {"title": "Understanding Seasonal Allergies", "category": "Health", "summary": "Expert tips from our Pediatrics department on managing allergies in children.", "image": "https://images.unsplash.com/photo-1584308666744-24d5c474f2ae?auto=format&fit=crop&q=80&w=600", "date": "20 Oct 2023"},
                {"title": "Heart Health in the Digital Age", "category": "Lifestyle", "summary": "Dr. Sarah Smith shares insights on tracking cardiac health with wearable tech.", "image": "https://images.unsplash.com/photo-1505751172876-fa1923c5c528?auto=format&fit=crop&q=80&w=600", "date": "15 Oct 2023"}
            ]
            news_collection.insert_many(articles)

        # Seed doctors with updated team
        if doctors_collection.count_documents({}) == 0:
            default_doctors = [
                {"id": "1", "name": "Dr. Sneha",        "username": "sneha",      "password": generate_password_hash("doc123"), "specialty": "Neurology",    "department": "Brain & Spine",    "icon": "🧠", "experience": "Specialist in brain disorders, stroke care and neurological wellness.", "email": "sneha@medibook.in",      "price": "₹150",  "rating": 4.9, "reviews": 124, "availability": "Mon - Fri, 09:00 AM - 05:00 PM"},
                {"id": "2", "name": "Dr. Ravi Kiran",   "username": "ravikiran",  "password": generate_password_hash("doc123"), "specialty": "Cardiology",   "department": "Heart Center",     "icon": "🫀", "experience": "Expert in advanced cardiac care and interventional cardiology.",           "email": "ravikiran@medibook.in",  "price": "₹100",  "rating": 4.8, "reviews": 89,  "availability": "Mon - Sat, 10:00 AM - 04:00 PM"},
                {"id": "3", "name": "Dr. Karthik",      "username": "karthik",    "password": generate_password_hash("doc123"), "specialty": "Orthopedic",   "department": "Bone & Joint",     "icon": "🦴", "experience": "Specialist in joint replacements and minimally invasive bone surgery.",  "email": "karthik@medibook.in",    "price": "₹80",   "rating": 4.7, "reviews": 156, "availability": "Mon, Wed, Fri, 08:00 AM - 12:00 PM"},
                {"id": "4", "name": "Dr. Kavya Reddy",  "username": "kavya",      "password": generate_password_hash("doc123"), "specialty": "Pediatrics",   "department": "Child Care Center", "icon": "👶", "experience": "Expert in newborn care and childhood vaccination programs.",               "email": "kavya@medibook.in",      "price": "₹50",   "rating": 4.9, "reviews": 210, "availability": "Tue - Thu, 11:00 AM - 03:00 PM"}
            ]
            doctors_collection.insert_many(default_doctors)

    client.server_info()
    db_connected = True
    seed_database()
except Exception as e:
    print(f"MongoDB connection error: {e}")
    db_connected = False

# ─── Clinical Intelligence ───
@app.route("/api/clinical/triage", methods=["POST"])
def clinical_triage():
    data = request.json
    symptoms = data.get("symptoms", "").lower()
    
    result = {
        "urgency": "Normal",
        "department": "Primary Care",
        "advice": "We recommend a standard consultation for a thorough evaluation.",
        "specialist_suggested": False
    }

    if any(word in symptoms for word in ["chest", "breath", "heart", "unconscious"]):
        result = {
            "urgency": "High",
            "department": "Emergency & Cardiology",
            "advice": "Please proceed to our Emergency Department immediately. These symptoms require urgent clinical attention.",
            "specialist_suggested": True,
            "doctor": "Dr. Ravi Kiran"
        }
    elif any(word in symptoms for word in ["head", "brain", "seizure", "stroke"]):
        result = {
            "urgency": "High",
            "department": "Neurology",
            "advice": "Urgent neurological evaluation recommended. Please visit our specialists or emergency room.",
            "specialist_suggested": True,
            "doctor": "Dr. Sneha"
        }
    elif any(word in symptoms for word in ["bone", "fracture", "joint", "accident"]):
        result = {
            "urgency": "Moderate",
            "department": "Orthopedic",
            "advice": "Musculoskeletal assessment required. Avoid putting weight on the affected area.",
            "specialist_suggested": True,
            "doctor": "Dr. Karthik"
        }
    elif any(word in symptoms for word in ["fever", "cough", "throat", "pain"]):
        result = {
            "urgency": "Moderate",
            "department": "General Medicine",
            "advice": "Standard clinical consultation recommended. Stay hydrated and monitor temperature.",
            "specialist_suggested": False
        }
    
    return jsonify({"success": True, "result": result})

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/pharmacy")
def pharmacy_page():
    return render_template("pharmacy.html")

# ─── Multi-Role Login ───
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role     = request.form.get("role", "admin")
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")

        if role == "admin":
            if username == "admin" and password == "password123":
                session["logged_in"] = True
                session["role"] = "admin"
                session["name"] = "Administrator"
                return redirect(url_for("admin"))
            return render_template("login.html", error="Invalid admin credentials", role=role)

        elif role == "doctor":
            if db_connected:
                doc = doctors_collection.find_one({"username": username})
            else:
                doc = None
            if doc and check_password_hash(doc["password"], password):
                session["logged_in"] = True
                session["role"] = "doctor"
                session["name"] = doc["name"]
                session["doctor_id"] = doc["id"]
                session["specialty"] = doc["specialty"]
                return redirect(url_for("doctor_dashboard"))
            return render_template("login.html", error="Invalid doctor credentials", role=role)

        elif role == "patient":
            email = username
            if db_connected:
                user = users_collection.find_one({"email": email})
            else:
                user = None
            if user and check_password_hash(user.get("password", ""), password):
                session["logged_in"] = True
                session["role"] = "patient"
                session["name"] = user.get("name", email)
                session["patient_email"] = email
                return redirect(url_for("index"))
            # Auto-register new patients
            if db_connected:
                hashed_pw = generate_password_hash(password)
                new_user = {"id": str(uuid.uuid4())[:8].upper(), "email": email, "password": hashed_pw, "name": email.split("@")[0].title(), "created_at": datetime.datetime.utcnow()}
                users_collection.insert_one(new_user)
                session["logged_in"] = True
                session["role"] = "patient"
                session["name"] = new_user["name"]
                session["patient_email"] = email
                return redirect(url_for("index"))
            return render_template("login.html", error="Database disconnected", role=role)
            
    role = request.args.get("role", "patient")
    return render_template("login.html", role=role)

@app.route("/doctor/register", methods=["POST"])
def doctor_register():
    name = request.form.get("name")
    specialty = request.form.get("specialty")
    experience = request.form.get("experience")
    username = request.form.get("username", "").strip().lower()
    password = request.form.get("password")
    
    if not all([name, specialty, experience, username, password]):
        return render_template("login.html", error="All fields are required", role="doctor")
        
    if db_connected:
        try:
            if doctors_collection.find_one({"username": username}):
                return render_template("login.html", error="Username already taken", role="doctor")
                
            doc_id = str(uuid.uuid4())[:8].upper()
            doctor_doc = {
                "id": doc_id,
                "name": name,
                "username": username,
                "password": generate_password_hash(password),
                "specialty": specialty,
                "experience": experience,
                "icon": "👨‍⚕️",
                "price": "₹500",
                "rating": 5.0,
                "reviews": 0,
                "created_at": datetime.datetime.utcnow()
            }
            doctors_collection.insert_one(doctor_doc)
            
            session["logged_in"] = True
            session["role"] = "doctor"
            session["name"] = name
            session["doctor_id"] = doc_id
            session["specialty"] = specialty
            
            return redirect(url_for("doctor_dashboard"))
        except Exception as e:
            return render_template("login.html", error=f"Registration failed: {e}", role="doctor")
    return render_template("login.html", error="Database not connected", role="doctor")

@app.route("/logout")
def logout():
    role = session.get("role", "patient")
    session.clear()
    return redirect(url_for("login", role=role))

# ─── Admin Routes ───
@app.route("/admin")
def admin():
    if not session.get("logged_in") or session.get("role") != "admin":
        return redirect(url_for("login", role="admin"))
    return render_template("admin.html")

# ─── Doctor Dashboard ───
@app.route("/doctor")
def doctor_dashboard():
    if not session.get("logged_in") or session.get("role") != "doctor":
        return redirect(url_for("login", role="doctor"))
    return render_template("doctor.html",
        doctor_name=session.get("name"),
        specialty=session.get("specialty"),
        doctor_id=session.get("doctor_id"))

@app.route("/api/doctor/appointments")
def doctor_appointments():
    if not session.get("logged_in") or session.get("role") != "doctor":
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    doctor_id = session.get("doctor_id")
    if db_connected:
        try:
            # Find doctor name from DB
            doc = doctors_collection.find_one({"id": doctor_id}, {"_id": 0})
            if doc:
                apts = list(appointments_collection.find({"doctor_name": doc["name"]}, {"_id": 0}).sort("date", 1))
            else:
                apts = []
            return jsonify({"success": True, "appointments": apts, "doctor": doc})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    # Fallback
    return jsonify({"success": True, "appointments": [], "doctor": {"name": session.get("name"), "specialty": session.get("specialty")}})

@app.route("/api/session")
def get_session():
    return jsonify({
        "logged_in": session.get("logged_in", False),
        "role": session.get("role", ""),
        "name": session.get("name", ""),
        "patient_email": session.get("patient_email", "")
    })

@app.route("/api/contact", methods=["POST"])
def submit_contact():
    data = request.json
    name = data.get("name")
    email = data.get("email")
    message = data.get("message")
    
    if not all([name, email, message]):
        return jsonify({"success": False, "error": "All fields are required"}), 400
        
    msg_id = str(uuid.uuid4())[:8].upper()
    contact_doc = {
        "id": msg_id,
        "name": name,
        "email": email,
        "message": message,
        "submitted_at": datetime.datetime.utcnow()
    }
    
    if db_connected:
        try:
            contacts_collection.insert_one(contact_doc)
            return jsonify({"success": True, "message": "Message received successfully"})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    else:
        # Fallback if DB is not running
        return jsonify({"success": True, "message": "Message received (DB disconnected mode)"})

# Additional API routes for booking (from previous MediBook context)
@app.route("/api/book_appointment", methods=["POST"])
def book_appointment():
    data = request.json
    required_fields = ["patient_name", "patient_email", "patient_phone", "doctor_id", "doctor_name", "date", "time_slot"]
    
    if not all(field in data for field in required_fields):
        return jsonify({"success": False, "error": "Missing required fields"}), 400
        
    appointment_id = str(uuid.uuid4())[:8].upper()
    appointment_doc = {
        "id": appointment_id,
        "patient_name": data["patient_name"],
        "patient_email": data["patient_email"],
        "patient_phone": data["patient_phone"],
        "doctor_id": data["doctor_id"],
        "doctor_name": data["doctor_name"],
        "date": data["date"],
        "time_slot": data["time_slot"],
        "status": "Pending",
        "created_at": datetime.datetime.utcnow()
    }
    
    if db_connected:
        try:
            appointments_collection.insert_one(appointment_doc)
            
            # Upsert into users collection for Admin tracking
            users_collection.update_one(
                {"email": data["patient_email"]},
                {"$set": {
                    "name": data["patient_name"],
                    "phone": data["patient_phone"],
                    "last_visit": datetime.datetime.utcnow(),
                    "total_appointments": appointments_collection.count_documents({"patient_email": data["patient_email"]})
                }},
                upsert=True
            )
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
            
    # Send automated 'Received' email
    send_notification_email(
        recipient_email=data["patient_email"],
        patient_name=data["patient_name"],
        doctor_name=data["doctor_name"],
        status="Pending",
        date=data["date"],
        time=data["time_slot"]
    )
            
    return jsonify({
        "success": True, 
        "appointment": {
            "id": appointment_id,
            "doctor_name": data["doctor_name"],
            "date": data["date"],
            "time_slot": data["time_slot"]
        }
    })

@app.route("/api/doctors")
def get_doctors():
    if db_connected:
        try:
            # Aggregate ratings
            pipeline = [
                {"$group": {
                    "_id": "$doctor_id",
                    "avgRating": {"$avg": "$rating"},
                    "reviewCount": {"$sum": 1}
                }}
            ]
            rating_stats = {s["_id"]: s for s in list(reviews_collection.aggregate(pipeline))}
            
            doctors = list(doctors_collection.find({}, {"_id": 0}))
            for doc in doctors:
                stat = rating_stats.get(doc["id"], {"avgRating": 0, "reviewCount": 0})
                doc["avgRating"] = round(stat["avgRating"], 1)
                doc["reviewCount"] = stat["reviewCount"]
                
            return jsonify({"success": True, "doctors": doctors})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    else:
        # Fallback static list
        default_doctors = [
            {"id": "1", "name": "Dr. Sarah Smith", "specialty": "Cardiology", "icon": "👨‍⚕️", "experience": "15+ years experience in advanced cardiac care and surgeries.", "avgRating": 4.8, "reviewCount": 12},
            {"id": "2", "name": "Dr. Michael Johnson", "specialty": "Pediatrics", "icon": "👩‍⚕️", "experience": "Specializing in newborn care and childhood diseases.", "avgRating": 4.9, "reviewCount": 8},
            {"id": "3", "name": "Dr. Emily Lee", "specialty": "General Surgery", "icon": "👨‍⚕️", "experience": "Expert in minimally invasive and robotic-assisted surgeries.", "avgRating": 4.7, "reviewCount": 15}
        ]
        return jsonify({"success": True, "doctors": default_doctors})

@app.route("/api/reviews", methods=["POST"])
def submit_review():
    data = request.json
    required = ["appointment_id", "doctor_id", "patient_name", "rating", "comment"]
    if not all(field in data for field in required):
        return jsonify({"success": False, "error": "Missing fields"}), 400
        
    if db_connected:
        try:
            # Verify appointment exists and is completed (optional but recommended)
            apt = appointments_collection.find_one({"id": data["appointment_id"]})
            if not apt:
                return jsonify({"success": False, "error": "Invalid appointment ID"}), 404
            
            # Prevent duplicate reviews for same appointment
            if reviews_collection.find_one({"appointment_id": data["appointment_id"]}):
                return jsonify({"success": False, "error": "Review already submitted for this appointment"}), 400

            review_doc = {
                "id": str(uuid.uuid4())[:8].upper(),
                "appointment_id": data["appointment_id"],
                "doctor_id": data["doctor_id"],
                "patient_name": data["patient_name"],
                "rating": int(data["rating"]),
                "comment": data["comment"],
                "created_at": datetime.datetime.utcnow()
            }
            reviews_collection.insert_one(review_doc)
            return jsonify({"success": True, "message": "Review submitted successfully"})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

@app.route("/api/reviews/<doctor_id>")
def get_reviews(doctor_id):
    if db_connected:
        try:
            reviews = list(reviews_collection.find({"doctor_id": doctor_id}, {"_id": 0}).sort("created_at", -1))
            return jsonify({"success": True, "reviews": reviews})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": True, "reviews": []})

@app.route("/api/available_slots")
def available_slots():
    date = request.args.get('date')
    doctor_id = request.args.get('doctor_id')
    
    if not date or not doctor_id:
        return jsonify({"success": False, "error": "Date and doctor_id required"}), 400

    all_slots = ["09:00 AM", "10:00 AM", "11:00 AM", "01:00 PM", "02:00 PM", "03:00 PM", "04:00 PM"]
    
    if db_connected:
        try:
            # Find all booked slots for this doctor on this date
            # We only count Confirmed appointments as blocking slots
            query = {
                "doctor_id": doctor_id,
                "date": date,
                "status": {"$in": ["Confirmed", "Completed"]}
            }
            booked_appointments = list(appointments_collection.find(query))
            booked_slots = [apt["time_slot"] for apt in booked_appointments]
            
            # Filter available slots
            available = [slot for slot in all_slots if slot not in booked_slots]
            return jsonify({"success": True, "available_slots": available})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    
    # Fallback if DB is disconnected
    return jsonify({"success": True, "available_slots": all_slots})

@app.route("/api/my_appointments/<appointment_id>/cancel", methods=["PATCH"])
def cancel_my_appointment(appointment_id):
    data = request.json
    email = data.get("email")
    phone = data.get("phone")
    
    if not email and not phone:
        return jsonify({"success": False, "error": "Email or phone required for verification"}), 400
        
    if db_connected:
        try:
            # Verify appointment matches email/phone and is Confirmed
            query = {"id": appointment_id, "status": "Confirmed"}
            if email:
                query["patient_email"] = email
            else:
                query["patient_phone"] = phone
                
            result = appointments_collection.update_one(
                query,
                {"$set": {"status": "Cancelled"}}
            )
            
            if result.matched_count > 0:
                return jsonify({"success": True, "message": "Appointment cancelled successfully"})
            else:
                return jsonify({"success": False, "error": "Appointment not found or already processed"}), 404
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

@app.route("/api/doctor/appointments")
def doctor_appointments_api():
    if not session.get("logged_in") or session.get("role") != "doctor":
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    
    doctor_id = session.get("doctor_id")
    if db_connected:
        try:
            # Filter by the logged-in doctor's ID
            results = appointments_collection.find({"doctor_id": doctor_id}, {"_id": 0}).sort("created_at", -1)
            appointments = list(results)
            return jsonify({"success": True, "appointments": appointments})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": True, "appointments": []})

@app.route("/api/my_appointments")
def my_appointments():
    email = request.args.get('email')
    phone = request.args.get('phone')
    
    query = {}
    if email:
        query["patient_email"] = email
    elif phone:
        query["patient_phone"] = phone
    else:
         return jsonify({"success": False, "error": "Email or phone required"}), 400
         
    if db_connected:
        try:
            results = appointments_collection.find(query, {"_id": 0})
            appointments = list(results)
            return jsonify({"appointments": appointments})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    else:
        return jsonify({"appointments": []})


@app.route("/api/pharmacy")
def get_pharmacy():
    if db_connected:
        try:
            products = list(pharmacy_collection.find({}, {"_id": 0}))
            return jsonify({"success": True, "products": products})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": True, "products": []})

@app.route("/api/news")
def get_news():
    if db_connected:
        try:
            articles = list(news_collection.find({}, {"_id": 0}))
            return jsonify({"success": True, "news": articles})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": True, "news": []})
@app.route("/api/prescriptions", methods=["POST"])
def issue_prescription():
    if not session.get("logged_in") or session.get("role") != "doctor":
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    
    data = request.json
    pres_id = str(uuid.uuid4())[:8].upper()
    pres_doc = {
        "id": pres_id,
        "appointment_id": data["appointment_id"],
        "doctor_id": session.get("doctor_id"),
        "doctor_name": session.get("name"),
        "patient_name": data["patient_name"],
        "patient_email": data["patient_email"],
        "medications": data["medications"], # List of {name, dosage, frequency}
        "notes": data["notes"],
        "issued_at": datetime.datetime.utcnow()
    }
    
    if db_connected:
        try:
            prescriptions_collection.insert_one(pres_doc)
            return jsonify({"success": True, "prescription": pres_doc})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": True, "prescription": pres_doc})

@app.route("/api/prescriptions/<appointment_id>")
def get_prescription(appointment_id):
    if db_connected:
        try:
            pres = prescriptions_collection.find_one({"appointment_id": appointment_id}, {"_id": 0})
            if pres:
                return jsonify({"success": True, "prescription": pres})
            return jsonify({"success": False, "error": "Prescription not found"}), 404
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database disconnected"}), 500
def admin_appointments():
    if not session.get("logged_in"):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    if db_connected:
        try:
            results = appointments_collection.find({}, {"_id": 0}).sort("created_at", -1)
            appointments = list(results)
            return jsonify({"success": True, "appointments": appointments})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    else:
        return jsonify({"success": True, "appointments": []})

@app.route("/api/admin/appointments/<appointment_id>/status", methods=["PATCH"])
def update_appointment_status(appointment_id):
    if not session.get("logged_in"):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    
    data = request.json
    new_status = data.get("status")
    
    if db_connected:
        try:
            # Get appointment details before updating to send email
            apt = appointments_collection.find_one({"id": appointment_id})
            if not apt:
                return jsonify({"success": False, "error": "Appointment not found"}), 404
                
            appointments_collection.update_one({"id": appointment_id}, {"$set": {"status": new_status}})
            
            # Send Email Notification
            if new_status in ["Confirmed", "Cancelled"]:
                send_notification_email(
                    recipient_email=apt.get("patient_email"),
                    patient_name=apt.get("patient_name"),
                    doctor_name=apt.get("doctor_name"),
                    status=new_status,
                    date=apt.get("date"),
                    time=apt.get("time_slot")
                )
                
            return jsonify({"success": True, "message": f"Appointment marked as {new_status}"})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

@app.route("/api/admin/appointments/<appointment_id>", methods=["DELETE"])
def delete_appointment(appointment_id):
    if not session.get("logged_in"):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    if db_connected:
        try:
            result = appointments_collection.delete_one({"id": appointment_id})
            if result.deleted_count > 0:
                return jsonify({"success": True, "message": "Appointment record deleted"})
            else:
                return jsonify({"success": False, "error": "Appointment not found"}), 404
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

@app.route("/api/admin/doctors", methods=["POST"])
def admin_add_doctor():
    if not session.get("logged_in"):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    
    data = request.json
    required = ["name", "specialty", "experience", "icon", "username", "password"]
    if not all(field in data for field in required):
        return jsonify({"success": False, "error": "Missing required fields"}), 400
        
    doc_id = str(uuid.uuid4())[:8].upper()
    doctor_doc = {
        "id": doc_id,
        "name": data["name"],
        "username": data["username"].strip().lower(),
        "password": generate_password_hash(data["password"]),
        "specialty": data["specialty"],
        "experience": data["experience"],
        "icon": data["icon"],
        "price": "₹500",
        "rating": 5.0,
        "reviews": 0,
        "created_at": datetime.datetime.utcnow()
    }
    
    if db_connected:
        try:
            # Check if username exists
            if doctors_collection.find_one({"username": data["username"].strip().lower()}):
                return jsonify({"success": False, "error": "Username already taken"}), 400
                
            doctors_collection.insert_one(doctor_doc)
            return jsonify({"success": True, "doctor": doctor_doc})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

@app.route("/api/admin/doctors/<doc_id>", methods=["DELETE"])
def admin_delete_doctor(doc_id):
    if not session.get("logged_in"):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
        
    if db_connected:
        try:
            result = doctors_collection.delete_one({"id": doc_id})
            if result.deleted_count > 0:
                return jsonify({"success": True, "message": "Doctor deleted"})
            else:
                return jsonify({"success": False, "error": "Doctor not found"}), 404
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

@app.route("/api/admin/messages")
def admin_messages():
    if not session.get("logged_in"):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    if db_connected:
        try:
            results = contacts_collection.find({}, {"_id": 0}).sort("submitted_at", -1)
            messages = list(results)
            return jsonify({"success": True, "messages": messages})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    else:
        return jsonify({"success": True, "messages": []})

@app.route("/api/admin/messages/<msg_id>", methods=["DELETE"])
def admin_delete_message(msg_id):
    if not session.get("logged_in"):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    if db_connected:
        try:
            result = contacts_collection.delete_one({"id": msg_id})
            if result.deleted_count > 0:
                return jsonify({"success": True, "message": "Message resolved"})
            else:
                return jsonify({"success": False, "error": "Message not found"}), 404
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

# ─── Vitals Logic ───
@app.route("/api/vitals", methods=["GET"])
def get_vitals():
    email = request.args.get("email")
    if not email:
        return jsonify({"success": False, "error": "Email required"}), 400
    if db_connected:
        try:
            vitals = list(vitals_collection.find({"email": email}).sort("timestamp", -1).limit(10))
            for v in vitals:
                v["_id"] = str(v["_id"])
            return jsonify({"success": True, "vitals": vitals})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

@app.route("/api/vitals", methods=["POST"])
def add_vitals():
    # Only doctors can add vitals in a real clinical setting, but we'll allow it for demo/patient tracking
    data = request.json
    if not data.get("email"):
        return jsonify({"success": False, "error": "Email required"}), 400
    
    data["timestamp"] = datetime.datetime.now().isoformat()
    if db_connected:
        try:
            vitals_collection.insert_one(data)
            return jsonify({"success": True, "message": "Vitals recorded"})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

@app.route("/api/admin/analytics")

# ─── Pharmacy Orders ───
@app.route("/api/pharmacy/order", methods=["POST"])
def place_order():
    data = request.json
    if not data.get("items") or not data.get("total"):
        return jsonify({"success": False, "error": "Order details missing"}), 400
    
    order_id = str(uuid.uuid4())[:8].upper()
    order_doc = {
        "id": order_id,
        "items": data["items"],
        "total": data["total"],
        "patient_name": data.get("patient_name", "Guest"),
        "patient_email": data.get("patient_email", ""),
        "status": "Pending",
        "timestamp": datetime.datetime.now().isoformat()
    }
    
    if db_connected:
        try:
            orders_collection.insert_one(order_doc)
            return jsonify({"success": True, "order_id": order_id})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

@app.route("/api/admin/orders", methods=["GET"])
def get_admin_orders():
    if not session.get("logged_in") or session.get("role") != "admin":
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    if db_connected:
        try:
            orders = list(orders_collection.find({}, {"_id": 0}).sort("timestamp", -1))
            return jsonify({"success": True, "orders": orders})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

@app.route("/api/admin/orders/<order_id>/status", methods=["PATCH"])
def update_order_status(order_id):
    if not session.get("logged_in") or session.get("role") != "admin":
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    status = request.json.get("status")
    if db_connected:
        try:
            orders_collection.update_one({"id": order_id}, {"$set": {"status": status}})
            return jsonify({"success": True})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

@app.route("/api/pharmacy/prescription", methods=["POST"])
def upload_prescription():
    data = request.json
    request_id = str(uuid.uuid4())[:8].upper()
    req_doc = {
        "id": request_id,
        "patient_name": data.get("name", "Anonymous"),
        "items": [{"name": "PRESCRIPTION REVIEW", "price": "Pending Review"}],
        "total": "Reviewing...",
        "status": "Pending",
        "timestamp": datetime.datetime.now().isoformat()
    }
    if db_connected:
        try:
            orders_collection.insert_one(req_doc) # Shared with orders for admin view
            return jsonify({"success": True, "request_id": request_id})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500
def admin_analytics():
    if not session.get("logged_in"):
        return jsonify({"success": False, "error": "Unauthorized"}), 401
        
    if db_connected:
        try:
            total_appointments = appointments_collection.count_documents({})
            total_doctors = doctors_collection.count_documents({})
            total_messages = contacts_collection.count_documents({})
            
            # Aggregate appointments per doctor
            pipeline = [
                {"$group": {"_id": "$doctor_name", "count": {"$sum": 1}}}
            ]
            doctor_stats = list(appointments_collection.aggregate(pipeline))
            labels = [stat["_id"] if stat["_id"] else "Unknown" for stat in doctor_stats]
            data = [stat["count"] for stat in doctor_stats]
            
            # Aggregate Rating Distribution
            review_pipeline = [
                {"$group": {"_id": "$rating", "count": {"$sum": 1}}},
                {"$sort": {"_id": 1}}
            ]
            rating_counts = list(reviews_collection.aggregate(review_pipeline))
            
            # Initialize 1-5
            dist = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
            for item in rating_counts:
                dist[item["_id"]] = item["count"]
                
            # Clinic average
            all_reviews = list(reviews_collection.find({}))
            avg_rating = sum(r["rating"] for r in all_reviews) / len(all_reviews) if all_reviews else 0

            return jsonify({
                "success": True,
                "db_status": "Connected" if db_connected else "Disconnected",
                "kpis": {
                    "total_appointments": total_appointments,
                    "total_doctors": total_doctors,
                    "total_messages": total_messages,
                    "avg_rating": round(avg_rating, 1)
                },
                "chart_data": { "labels": labels, "data": data },
                "rating_distribution": {
                    "labels": ["1 Star", "2 Stars", "3 Stars", "4 Stars", "5 Stars"],
                    "data": [dist[1], dist[2], dist[3], dist[4], dist[5]]
                }
            })
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
            
    return jsonify({"success": False, "error": "Database not connected", "db_status": "Disconnected"}), 500

@app.route("/api/admin/users")
def admin_users():
    if not session.get("logged_in") or session.get("role") != "admin":
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    if db_connected:
        try:
            results = users_collection.find({}, {"_id": 0, "password": 0}).sort("created_at", -1)
            users = list(results)
            return jsonify({"success": True, "users": users})
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": True, "users": []})

@app.route("/api/admin/users/<user_id>", methods=["DELETE"])
def admin_delete_user(user_id):
    if not session.get("logged_in") or session.get("role") != "admin":
        return jsonify({"success": False, "error": "Unauthorized"}), 401
    if db_connected:
        try:
            result = users_collection.delete_one({"id": user_id})
            if result.deleted_count > 0:
                return jsonify({"success": True, "message": "User record deleted"})
            return jsonify({"success": False, "error": "User not found"}), 404
        except Exception as e:
            return jsonify({"success": False, "error": str(e)}), 500
    return jsonify({"success": False, "error": "Database not connected"}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
