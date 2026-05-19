# Application de Chat Chiffré AES

## Description
Application de chat en temps réel basée sur l'architecture Client/Server utilisant des WebSockets. Les messages sont chiffrés de bout en bout avec l'algorithme AES (via la bibliothèque Cryptography), garantissant qu'aucun intermédiaire ne peut lire les conversations.

## Installation
```bash
pip install -r requirements.txt
```

## Utilisation
**Lancer le serveur (Déployé en ligne) :**
Le serveur est déjà hébergé et accessible à l'adresse : `wss://://onrender.com`

**Lancer un client :**
```bash
python client.py
```
*(Suivez les instructions à l'écran pour choisir votre pseudo).*

## Explication du Chiffrement
Ce projet utilise **AES-128 en mode CBC / Fernet**. 
1. Le client saisit son message.
2. Le message est converti en octets puis chiffré par une clé symétrique partagée.
3. Le texte chiffré est encodé en Base64 pour le transport.
4. Le serveur reçoit le bloc illisible et le distribue.
5. Les clients connectés décodent le Base64 et déchiffrent le message grâce à la clé.
