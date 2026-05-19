import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

def generer_cle_brute() -> bytes:
    """Génère une clé Fernet AES standard aléatoire."""
    return Fernet.generate_key()

def deriver_cle_depuis_mot_de_passe(mot_de_passe: str) -> bytes:
    """
    Génère une clé AES robuste à partir d'un simple texte/mot de passe.
    Pratique pour que tous les clients utilisent le même mot de passe de salon.
    """
    password_bytes = mot_de_passe.encode()
    # Le sel (salt) doit idéalement être unique, mais fixe ici pour que les clients partagent la clé
    salt = b'salon_secret_salt_fixe' 
    
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000
    )
    return base64.urlsafe_b64encode(kdf.derive(password_bytes))

def chiffreur_aes(message: str, cle: bytes) -> str:
    """Chiffre une chaîne de caractères et retourne un texte lisible (String Base64)."""
    if not message:
        return ""
    f = Fernet(cle)
    # 1. Convertir le message String en Bytes
    message_bytes = message.encode('utf-8')
    # 2. Chiffrer les bytes
    token_bytes = f.encrypt(message_bytes)
    # 3. Retourner en String pour le transport WebSockets
    return token_bytes.decode('utf-8')

def dechiffreur_aes(message_chiffre: str, cle: bytes) -> str:
    """Déchiffre un token Base64 et retourne le message en clair (String)."""
    if not message_chiffre:
        return ""
    try:
        f = Fernet(cle)
        # 1. Convertir le token String en Bytes
        token_bytes = message_chiffre.encode('utf-8')
        # 2. Déchiffrer
        message_bytes = f.decrypt(token_bytes)
        # 3. Retourner le texte décodé
        return message_bytes.decode('utf-8')
    except Exception:
        # En cas de mauvaise clé ou message corrompu
        return "[Erreur de Déchiffrement : Clé incorrecte ou message altéré]"
