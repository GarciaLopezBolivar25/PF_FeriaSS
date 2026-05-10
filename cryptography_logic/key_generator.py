from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

def generate_rsa_keys():
    """
    Genera un par de llaves RSA (Pública y Privada).
    La llave privada se usa para descifrar y la pública para cifrar.
    """
    # Generar la llave privada
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )

    # Serializar llave privada
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    # Generar y serializar llave pública
    public_key = private_key.public_key()
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    return private_pem, public_pem

if __name__ == "__main__":
    # Prueba rápida para verificar que funciona
    priv, pub = generate_rsa_keys()
    print("--- Llave Privada (Primeros 50 caracteres) ---")
    print(priv[:50])
    print("\n--- Llave Pública (Primeros 50 caracteres) ---")
    print(pub[:50])