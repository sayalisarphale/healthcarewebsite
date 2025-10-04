from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'healthcare-secret-key-2024'

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///appointments.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Database Model
class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    doctor = db.Column(db.String(100), nullable=False)
    date = db.Column(db.String(50), nullable=False)
    message = db.Column(db.Text)
    status = db.Column(db.String(20), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Appointment {self.name}>'

# Create tables
with app.app_context():
    db.create_all()

# Routes
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/doctors')
def doctors():
    return render_template('doctors.html')

@app.route('/appointments')
def appointments():
    return render_template('appointments.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

# REAL Appointment Booking
@app.route('/book-appointment', methods=['POST'])
def book_appointment():
    try:
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        doctor = request.form['doctor']
        date = request.form['date']
        message = request.form.get('message', '')
        
        # Save to database
        new_appointment = Appointment(
            name=name,
            email=email,
            phone=phone,
            doctor=doctor,
            date=date,
            message=message
        )
        
        db.session.add(new_appointment)
        db.session.commit()
        
        flash('✅ Appointment booked successfully! We will contact you within 24 hours.', 'success')
        
    except Exception as e:
        flash('❌ Failed to book appointment. Please try again.', 'error')
        print(f"Error: {e}")
    
    return redirect(url_for('appointments'))

@app.route('/admin')
def admin():
    # DEBUG: Check what's in database
    appointments = Appointment.query.order_by(Appointment.created_at.desc()).all()
    
    print("🔍 DEBUG ADMIN PANEL:")
    print(f"Number of appointments found: {len(appointments)}")
    
    for i, appt in enumerate(appointments):
        print(f"Appointment {i+1}:")
        print(f"  - Name: {appt.name}")
        print(f"  - Email: {appt.email}") 
        print(f"  - Doctor: {appt.doctor}")
        print(f"  - Date: {appt.date}")
        print(f"  - ID: {appt.id}")
        print("  ---")
    
    return render_template('admin.html', appointments=appointments)

# Delete Appointment
@app.route('/delete-appointment/<int:id>')
def delete_appointment(id):
    appointment = Appointment.query.get_or_404(id)
    db.session.delete(appointment)
    db.session.commit()
    flash('Appointment deleted successfully!', 'success')
    return redirect(url_for('admin'))

# AI Symptom Checker - MOVED OUTSIDE THE IF BLOCK
@app.route('/symptom-checker')
def symptom_checker():
    return render_template('symptom_checker.html')

@app.route('/analyze-symptoms', methods=['POST'])
def analyze_symptoms():
    symptoms = request.form['symptoms']
    age = request.form['age']
    gender = request.form['gender']
    
    # Enhanced AI logic
    analysis = analyze_symptoms_logic(symptoms, age, gender)
    
    return render_template('symptom_result.html', analysis=analysis)

def analyze_symptoms_logic(symptoms, age, gender):
    symptoms_lower = symptoms.lower()
    
    # Enhanced pattern matching with synonyms
    doctor_patterns = [
        {
            'doctor': 'Dr. Sayali Sarphale - Cardiologist',
            'patterns': [
                'chest', 'heart', 'breath', 'palpitat', 'blood pressure', 'bp',
                'arm pain', 'jaw pain', 'dizziness', 'pressure', 'tightness'
            ]
        },
        {
            'doctor': 'Dr. Aira Pirmohamed - Neurologist',
            'patterns': [
                'headache', 'migraine', 'dizziness', 'vision', 'seizure', 
                'memory', 'numbness', 'tremor', 'brain', 'consciousness', 'faint'
            ]
        },
        {
            'doctor': 'Dr. Parth Doshi - Orthopedic',
            'patterns': [
                'joint', 'bone', 'back pain', 'fracture', 'sprain', 
                'arthritis', 'knee', 'shoulder', 'hip', 'wrist', 'ankle'
            ]
        },
        {
            'doctor': 'Dr. Neha Patel - Pediatrician',
            'patterns': [
                'child', 'baby', 'kids', 'pediatric', 'growth', 
                'vaccination', 'infant', 'toddler', 'teenager', 'adolescent'
            ]
        },
        {
            'doctor': 'Dr. Rajesh Kumar - Dermatologist',
            'patterns': [
                'skin', 'rash', 'acne', 'eczema', 'psoriasis', 
                'allergy', 'itching', 'hair loss', 'baldness', 'mole', 'wart'
            ]
        },
        {
            'doctor': 'Dr. Sneha Joshi - Gynecologist',
            'patterns': [
                'pregnancy', 'menstrual', 'pcos', 'women', 'vaginal', 
                'breast', 'menopause', 'fertility', 'ovulation', 'uterus'
            ]
        },
        {
            'doctor': 'Dr. Amit Desai - Gastroenterologist',
            'patterns': [
                'stomach', 'diarrhea', 'constipation', 'acid', 'ibs', 
                'digestion', 'abdomen', 'bowel', 'reflux', 'nausea', 'vomit'
            ]
        },
        {
            'doctor': 'Dr. Kavita Singh - Psychiatrist',
            'patterns': [
                'depression', 'anxiety', 'stress', 'mental', 'therapy', 
                'counseling', 'mood', 'panic', 'phobia', 'ocd', 'bipolar'
            ]
        },
        {
            'doctor': 'Dr. Varun Malhotra - ENT Specialist',
            'patterns': [
                'ear', 'nose', 'throat', 'sinus', 'tonsils', 
                'hearing', 'smell', 'taste', 'voice', 'swallow'
            ]
        },
        {
            'doctor': 'Dr. Anjali Mehta - Ophthalmologist',
            'patterns': [
                'eye', 'vision', 'blurry', 'cataract', 'glaucoma', 
                'contact lens', 'retina', 'cornea', 'blind', 'red eye'
            ]
        },
        {
            'doctor': 'Dr. Rohit Sharma - Nephrologist',
            'patterns': [
                'kidney', 'urine', 'dialysis', 'renal', 'bladder', 
                'proteinuria', 'hematuria', 'kidney stone', 'ureter'
            ]
        },
        {
            'doctor': 'Dr. Priya Reddy - Oncologist',
            'patterns': [
                'cancer', 'tumor', 'chemotherapy', 'radiation', 'oncology', 
                'malignancy', 'biopsy', 'carcinoma', 'leukemia', 'lymphoma'
            ]
        },
        {
            'doctor': 'Dr. Sameer Khan - Pulmonologist',
            'patterns': [
                'lung', 'asthma', 'cough', 'breathing', 'respiratory', 
                'bronchitis', 'pneumonia', 'copd', 'wheeze', 'shortness'
            ]
        }
    ]
    
    # Find matching doctor using pattern matching
    recommended_doctor = 'Dr. Ravi Verma - General Physician'
    emergency = False
    confidence_score = 0
    matched_patterns = []
    
    for specialty in doctor_patterns:
        for pattern in specialty['patterns']:
            if pattern in symptoms_lower:
                recommended_doctor = specialty['doctor']
                matched_patterns.append(pattern)
                confidence_score += 1
                break  # Found a match, move to next specialty
    
    # Enhanced emergency detection
    emergency_patterns = [
        'severe chest pain', 'unconscious', 'heavy bleeding', "can't breathe", 
        'heart attack', 'stroke', 'suicidal', 'seizure', 'paralysis',
        'difficulty breathing', 'severe headache', 'sudden weakness'
    ]
    
    for pattern in emergency_patterns:
        if pattern in symptoms_lower:
            emergency = True
            break
    
    # Fallback: If no specific match, use general symptoms
    if confidence_score == 0:
        general_symptoms = {
            'fever': 'Dr. Ravi Verma - General Physician',
            'cough': 'Dr. Ravi Verma - General Physician',
            'cold': 'Dr. Ravi Verma - General Physician',
            'viral': 'Dr. Ravi Verma - General Physician',
            'flu': 'Dr. Ravi Verma - General Physician',
            'headache': 'Dr. Ravi Verma - General Physician'
        }
        
        for symptom, doctor in general_symptoms.items():
            if symptom in symptoms_lower:
                recommended_doctor = doctor
                matched_patterns.append(symptom)
                break
    
    return {
        'conditions': matched_patterns,
        'recommended_doctor': recommended_doctor,
        'emergency': emergency,
        'symptoms': symptoms,
        'confidence': f"{confidence_score}/10"
    }

if __name__ == '__main__':
    app.run(debug=True)