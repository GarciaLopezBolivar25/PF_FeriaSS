from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization

def encrypt_data(data, public_key_pem):
    """Cifra una cadena de texto usando la llave pública."""
    public_key = serialization.load_pem_public_key(public_key_pem)
    
    encrypted = public_key.encrypt(
        data.encode(),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return encrypted

def decrypt_data(encrypted_data, private_key_pem):
    """Descifra datos usando la llave privada."""
    private_key = serialization.load_pem_private_key(private_key_pem, password=None)
    
    original_data = private_key.decrypt(
        encrypted_data,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return original_data.decode()