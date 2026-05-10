# Sistema de Gestión: Feria de Servicio Social UNAM (FI)
### Proyecto final de Criptografía

Este sistema web ha sido desarrollado para gestionar el registro de alumnos de la Facultad de Ingeniería en la Feria de Servicio Social, implementando protocolos de seguridad híbrida para garantizar la confidencialidad de los datos sensibles de los estudiantes.

## Características principales
- **Autenticación Segura:** Manejo de sesiones con roles diferenciados (Administrador/Alumno).
- **Criptografía Asimétrica:** Generación de un par de llaves **RSA-2048** único por cada usuario registrado.
- **Protección de Datos Sensibles:** Cifrado de información crítica (Promedio, Créditos y Teléfono) mediante llave pública.
- **Panel Administrativo:** Visualización y descifrado de solicitudes mediante llave privada en tiempo real.


## Tecnologías utilizadas
- **Lenguaje:** Python 3.12
- **Framework Web:** Flask
- **Base de Datos:** SQLite (vía SQLAlchemy)
- **Seguridad:** Librería `cryptography` (Primitive Asymmetric RSA) y `Werkzeug` (Hashing PBKDF2).

##  Requisitos e Instalación

1. **Clonar el repositorio o descargar los archivos:**
   ```bash
   git clone <url-del-repositorio>
   cd PF_FeriaSS

2. **Clonar el repositorio o descargar los archivos:**
# Windows
python -m venv venv
.\venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate

3. **nstalar dependencias:**
pip install -r requirements.txt

4. **Ejecución del Proyecto:**
python app.py