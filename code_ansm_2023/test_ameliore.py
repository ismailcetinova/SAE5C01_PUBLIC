from pymongo import MongoClient
import pymongo

# Connexion à la base MongoDB
client = MongoClient('mongodb://localhost:27017/')
db = client['medicament']
collection = db['nom_medication']

# Liste des indices à récupérer (par exemple, les valeurs de _id)
indices = [1]

# Récupérer les documents correspondant aux indices spécifiés
documents = collection.find({"_id": {"$in": indices}}).sort('_id', pymongo.ASCENDING)

# Extraire les noms de médicaments des documents
noms_medicaments = [document['nom_medicament'] for document in documents]

# Afficher les noms des médicaments
print(noms_medicaments)