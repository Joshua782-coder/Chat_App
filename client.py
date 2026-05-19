import asyncio
import sys
import websockets
from crypto_utils import chiffreur_aes, dechiffreur_aes, deriver_cle_depuis_mot_de_passe

# Définition d'une clé commune pour le salon de chat (Chiffrement Symétrique)
# Tous les clients doivent utiliser exactement le même mot de passe pour se comprendre
MOT_DE_PASSE_SALON = "MonSuperMotDePasseDeSalon123!"
CLE_SECRET = deriver_cle_depuis_mot_de_passe(MOT_DE_PASSE_SALON)

async def ecouter_serveur(websocket):
    """Tâche en arrière-plan pour recevoir, déchiffrer et afficher les messages proprement."""
    try:
        async for message in websocket:
            # 1. Effacer proprement la ligne du prompt actuel (> ) pour éviter les chevauchements
            # \r remet le curseur au début, \033[K efface le texte qui suit
            print("\r\033[K", end="")
            
            # 2. Traiter et afficher le message
            if message.startswith("[Système]"):
                print(message)
            else:
                message_clair = dechiffreur_aes(message, CLE_SECRET)
                print(message_clair)
            
            # 3. Réafficher proprement le prompt sur une nouvelle ligne propre
            print("> ", end="", flush=True)
    except websockets.exceptions.ConnectionClosed:
        print("\n\r\033[K[Système] Connexion au serveur perdue.")


async def envoyer_messages(websocket, pseudo):
    """Tâche principale pour lire les entrées clavier, les chiffrer et les envoyer."""
    print(f"\n[Système] Connecté en tant que '{pseudo}'. Tapez /quit pour quitter.")
    
    # Notification obligatoire de connexion (envoyée en clair pour le serveur)
    await websocket.send(f"[Système] {pseudo} a rejoint le salon")

    while True:
        try:
            # Lire l'entrée de l'utilisateur de manière non-bloquante pour asyncio
            loop = asyncio.get_event_loop()
            message = await loop.run_in_executor(None, input, "> ")
        except (KeyboardInterrupt, EOFError):
            break
        
        # Commande obligatoire /quit
        if message.strip() == "/quit":
            print("[Système] Déconnexion en cours...")
            break
            
        if message.strip():
            # Formatage professionnel du message
            message_complet = f"{pseudo}: {message}"
            
            # Modification 2 & 3 : Chiffrement AES du message complet avant envoi
            message_chiffre = chiffreur_aes(message_complet, CLE_SECRET)
            await websocket.send(message_chiffre)

async def main():
    # Saisie obligatoire du pseudo au démarrage
    pseudo = ""
    while not pseudo.strip():
        pseudo = input("Choisissez votre pseudo : ")

    # Adresse pour les tests locaux. Vous la remplacerez par l'URL Render (ex: wss://://onrender.com)
    uri = "wss://chat-app-jbgm.onrender.com"
    
    print(f"[Système] Connexion au serveur à l'adresse {uri}...")
    try:
        async with websockets.connect(uri) as websocket:
            # Lancer simultanément l'écoute des messages et la boucle d'envoi
            tache_ecoute = asyncio.create_task(ecouter_serveur(websocket))
            await envoyer_messages(websocket, pseudo)
            
            # Annuler proprement la tâche d'écoute lors de la fermeture
            tache_ecoute.cancel()
            try:
                await tache_ecoute
            except asyncio.CancelledError:
                pass
    except ConnectionRefusedError:
        print("[Erreur] Impossible de se connecter. Le serveur est-il lancé en local ?")
        sys.exit(1)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Système] Application fermée.")
        sys.exit(0)
