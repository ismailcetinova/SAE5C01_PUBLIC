import pandas as pd
from pymongo import MongoClient

def export_to_csv(db_name, collection_name, csv_file):
    # Se connecter à la base de données MongoDB
    client = MongoClient('mongodb://localhost:27017')
    db = client[db_name]

    # Récupérer les données de la collection
    collection = db[collection_name]
    cursor = collection.find({}, {'_id': 1, 'nom_medicament': 1, 'liens': 1})
    data = list(cursor)

    # Créer un DataFrame pandas à partir des données
    df = pd.DataFrame(data)

    # Exporter les données vers un fichier CSV
    df.to_csv(csv_file, index=False)

    # Fermer la connexion à la base de données
    client.close()

# Appeler la fonction pour exporter les données vers un fichier CSV
#export_to_csv('medicament', 'nom_medicament', 'donnees_medicament.csv')



import csv


def export_to_csv1(db_name, collection_name):
    # Se connecter à la base de données MongoDB
    client = MongoClient('mongodb://localhost:27017')
    db = client[db_name]

    # Récupérer les données de la collection
    collection = db[collection_name]
    cursor = collection.find({}, {'_id': 1, 'nom_medicament': 1, 'liens': 1})
    data = list(cursor)

    # Créer une liste de dictionnaires contenant les données nécessaires
    rows = [{'_id': item['_id'], 'nom_medicament': item['nom_medicament'], 'liens': item['liens']} for item in data]

    # Séparer les liens en fonction de leur terminaison
    links_r = [row for row in rows if row['liens'] and row['liens'].endswith('R')]
    links_pdf = [row for row in rows if row['liens'] and row['liens'].endswith('pdf')]
    links_other = [row for row in rows if row['liens'] and not row['liens'].endswith(('R', 'pdf'))]


    # Exporter les données vers les fichiers CSV correspondants
    with open('liens_R.csv', 'w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=['_id', 'nom_medicament', 'liens'])
        writer.writeheader()
        writer.writerows(links_r)

    with open('liens_pdf.csv', 'w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=['_id', 'nom_medicament', 'liens'])
        writer.writeheader()
        writer.writerows(links_pdf)

    with open('liens_autres.csv', 'w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=['_id', 'nom_medicament', 'liens'])
        writer.writeheader()
        writer.writerows(links_other)

    # Fermer la connexion à la base de données
    client.close()

# Appeler la fonction pour exporter les données vers les fichiers CSV correspondants
export_to_csv1('medicament', 'nom_medicament')
