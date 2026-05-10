import json
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

# Importamos tu lógica de criptografía y modelos
from models import db, User, SocialServiceOption, Application
from cryptography_logic.key_generator import generate_rsa_keys
from cryptography_logic.cipher_engine import encrypt_data, decrypt_data

app = Flask(__name__)
app.config['SECRET_KEY'] = 'unam_cripto_2026_token_seguro' 
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- RUTAS DE NAVEGACIÓN BÁSICA ---

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('admin_dashboard')) if user.role == 'admin' else redirect(url_for('user_home'))
        
        flash('Credenciales incorrectas.')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        full_name = request.form.get('full_name')
        career = request.form.get('career')
        role = request.form.get('role', 'user')

        if User.query.filter_by(username=username).first():
            flash('El usuario ya existe.')
            return redirect(url_for('register'))

        # Generación de llaves RSA para el nuevo usuario
        private_pem, public_pem = generate_rsa_keys()

        new_user = User(
            username=username,
            full_name=full_name,
            career=career,
            password=generate_password_hash(password, method='pbkdf2:sha256'),
            role=role,
            public_key=public_pem.decode('utf-8'),
            private_key=private_pem.decode('utf-8')
        )

        db.session.add(new_user)
        db.session.commit()
        flash('Registro exitoso. ¡Inicia sesión!')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- RUTAS DEL ALUMNO (USER) ---

@app.route('/user/home')
@login_required
def user_home():
    # Consultamos TODAS las opciones explícitamente
    options = SocialServiceOption.query.all()
    
    # Buscamos en qué opciones ya se postuló este usuario
    user_applications = Application.query.filter_by(user_id=current_user.id).all()
    applied_ids = [app.option_id for app in user_applications]
    
    return render_template('user/home.html', options=options, applied_ids=applied_ids)

@app.route('/user/solicitud/<int:option_id>')
@login_required
def solicitud(option_id):
    option = SocialServiceOption.query.get_or_404(option_id)
    return render_template('user/solicitud.html', option=option)

@app.route('/user/apply/<int:option_id>', methods=['POST'])
@login_required
def apply(option_id):
    avg = request.form.get('average')
    credits = request.form.get('credits')
    phone = request.form.get('phone')
    
    # Datos sensibles que serán cifrados
    sensitive_info = f"Promedio: {avg}, Créditos: {credits}%, Tel: {phone}"
    
    # CIFRADO RSA con llave pública del usuario
    pub_key_bytes = current_user.public_key.encode('utf-8')
    encrypted_blob = encrypt_data(sensitive_info, pub_key_bytes)

    # Antes de guardar, verificamos que no exista ya esa postulación
    existing = Application.query.filter_by(user_id=current_user.id, option_id=option_id).first()
    if existing:
        flash('Ya te has postulado a esta opción.')
        return redirect(url_for('user_home'))
    
    new_app = Application(
        user_id=current_user.id,
        option_id=option_id,
        encrypted_payload=encrypted_blob
    )
    
    db.session.add(new_app)
    db.session.commit()
    
    flash('¡Solicitud enviada y cifrada con éxito!')
    return redirect(url_for('user_home'))

# --- RUTA DEL ADMINISTRADOR ---

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return "Acceso denegado", 403
    
    all_apps = Application.query.all()
    display_data = []

    for app_req in all_apps:
        user = User.query.get(app_req.user_id)
        option = SocialServiceOption.query.get(app_req.option_id)
        
        # DESCIFRADO RSA para el administrador
        try:
            priv_key_bytes = user.private_key.encode('utf-8')
            decrypted_info = decrypt_data(app_req.encrypted_payload, priv_key_bytes)
        except:
            decrypted_info = "Error al descifrar"

        display_data.append({
            'id': app_req.id,
            'username': user.username,
            'full_name': user.full_name,
            'option_title': option.title,
            'encrypted_raw': app_req.encrypted_payload.hex()[:20] + "...",
            'decrypted_info': decrypted_info,
            'timestamp': app_req.timestamp
        })

    return render_template('admin/dashboard.html', applications=display_data)

@app.route('/admin/delete_application/<int:app_id>', methods=['POST'])
@login_required
def delete_application(app_id):
    if current_user.role != 'admin':
        return "Acceso denegado", 403
    
    # Buscamos la solicitud por su ID
    app_to_delete = Application.query.get_or_404(app_id)
    
    try:
        db.session.delete(app_to_delete)
        db.session.commit()
        flash('Solicitud eliminada correctamente.')
    except Exception as e:
        db.session.rollback()
        flash('Error al intentar eliminar la solicitud.')
        
    return redirect(url_for('admin_dashboard'))

# --- INICIALIZACIÓN ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        if not SocialServiceOption.query.first():
            opciones = [
                SocialServiceOption(title="Desarrollo Web en DGTIC", dependency="DGTIC - UNAM", vacancies=3, image_file="web.jpg"),
                SocialServiceOption(title="Ciberseguridad en el CERT", dependency="Facultad de Ingeniería", vacancies=2, image_file="security.png"),
                SocialServiceOption(title="Análisis de Datos Hídricos (SACMEX)", dependency="Instituto de Ingeniería - UNAM", vacancies=5, image_file="data.jpg"),
                SocialServiceOption(title="Administración de Redes y Servidores", dependency="Depto. de Transformación Digital FI", vacancies=4, image_file="network.jpg"),
                SocialServiceOption(title="Desarrollo de Sistemas Embebidos", dependency="Laboratorio de Microcomputadoras", vacancies=2, image_file="embedded.jpg"),
                SocialServiceOption(title="Forense Digital y Respuesta a Incidentes", dependency="CUAIEED - UNAM", vacancies=3, image_file="forensics.jpg"),
                SocialServiceOption(title="PC Puma - Transformacion digital", dependency="División de Ingeniería Eléctrica", vacancies=10, image_file="pcpuma.png")
            ]
            
            db.session.add_all(opciones)
            db.session.commit()
            print("Base de datos inicializada con 7 opciones e imágenes descriptivas.")

    app.run(debug=True)