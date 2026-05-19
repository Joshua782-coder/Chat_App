import asyncio
import os
import websockets

# Ensemble (Set) pour stocker toutes les connexions clients actives
CLIENTS = set()

async def distribuer_message(message, expediteur):
    """Envoie le message à tous les clients connectés, sauf à l'expéditeur."""
    if CLIENTS:
        # Créer une liste de tâches d'envoi pour chaque client de manière asynchrone
        taches = [client.send(message) for client in CLIENTS if client != expediteur]
        if taches:
            await asyncio.gather(*taches)

async def gerer_client(websocket):
    """Gère le cycle de vie de la connexion d'un client."""
    # Enregistrer le nouveau client
    CLIENTS.add(websocket)
    pseudo_notification = "Un utilisateur"
    
    try:
        async for message in websocket:
            # Capturer la première notification pour identifier le pseudo en cas de déco
            if "[Système]" in message and "a rejoint le salon" in message:
                pseudo_notification = message.split("[Système] ")[1].split(" a rejoint")[0]
            
            # Diffuser le message reçu à tout le monde
            await distribuer_message(message, websocket)
            
    except websockets.exceptions.ConnectionClosed:
        pass # La déconnexion est gérée proprement dans le bloc 'finally'
    finally:
        # Supprimer le client de la liste à sa déconnexion
        CLIENTS.remove(websocket)
        # Notification obligatoire : "X a quitté le salon"
        notification_depart = f"[Système] {pseudo_notification} a quitté le salon"
        print(notification_depart)
        await distribuer_message(notification_depart, None)

async def main():
    # Récupérer le PORT défini par l'hébergeur cloud (Render), ou 8765 par défaut en local
    port = int(os.environ.get("PORT", 8765))
    
    # Écouter sur 0.0.0.0 pour être accessible depuis internet une fois déployé
    async with websockets.serve(gerer_client, "0.0.0.0", port):
        print(f"[Serveur] Lancé avec succès sur le port {port}...")
        await asyncio.Future()  #  Correction : Instancie un objet Future pour bloquer le script proprement

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Serveur] Arrêté proprement.")
