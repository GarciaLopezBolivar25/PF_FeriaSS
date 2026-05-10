from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    # Usaremos el número de cuenta como username
    username = db.Column(db.String(9), unique=True, nullable=False) 
    full_name = db.Column(db.String(100), nullable=False)
    career = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default='user')
    
    public_key = db.Column(db.Text, nullable=True)
    private_key = db.Column(db.Text, nullable=True)

class SocialServiceOption(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    dependency = db.Column(db.String(100), nullable=False)
    vacancies = db.Column(db.Integer, default=5) 
    image_file = db.Column(db.String(50), nullable=False, default='default.png')

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    option_id = db.Column(db.Integer, db.ForeignKey('social_service_option.id'), nullable=False)
    
    # Aquí guardamos Promedio, Créditos y Teléfono cifrados
    encrypted_payload = db.Column(db.LargeBinary, nullable=False) 
    timestamp = db.Column(db.DateTime, default=datetime.now) 