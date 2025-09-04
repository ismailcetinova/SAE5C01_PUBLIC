from pymongo import MongoClient


def remove_collections_except(db_name, collection_to_keep):
    # Se connecter à la base de données MongoDB
    client = MongoClient('mongodb://localhost:27017')
    db = client[db_name]

    # Obtenir la liste de toutes les collections
    collections = db.list_collection_names()

    # Parcourir les collections et supprimer celles qui ne doivent pas être conservées
    for collection_name in collections:
        if collection_name != collection_to_keep:
            db[collection_name].drop()
            print(f"Collection '{collection_name}' supprimée.")

    # Fermer la connexion à la base de données
    client.close()


