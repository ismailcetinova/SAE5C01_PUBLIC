from pymongo import MongoClient
import pymongo

#on dépose les noms dans mongodb
def stocker_noms(df):
    # Se connecter à MongoDB
    client = MongoClient('mongodb://localhost:27017')
    db = client['medicament']
    collection = db['nom_medicament']

    # Récupérer la colonne avec les noms
    noms_medicaments = df['nom_medicament']

    # Insérer les noms
    for nom in noms_medicaments:
        collection.insert_one({'nom_medicament': nom})

    client.close()
    
    
    
#On récupère les médicaments dans la db avec leurs indices
def get_nom_medicaments_by_indices(indices):
    client = MongoClient('mongodb://localhost:27017')
    db = client['medicament']
    collection = db['nom_medicament']

    # Convertir les indices en liste 
    if isinstance(indices, int):
        indices = [indices]

    # Récupérer les documents correspondant aux indices spécifiés
    documents = collection.find().sort('_id', pymongo.ASCENDING).limit(max(indices) + 1)

    # Extraire les noms de médicaments des documents
    noms_medicaments = [document['nom_medicament'] for document in documents]

    # Renvoyer les noms de médicaments dans l'ordre des indices spécifiés
    return [noms_medicaments[i] for i in indices]

    client.close()
 

#On récupère les médicaments dans la db avec leurs indices
def get_liens_by_indices(indices):
    client = MongoClient('mongodb://localhost:27017')
    db = client['medicament']
    collection = db['nom_medicament']

    # Convertir les indices en liste 
    if isinstance(indices, int):
        indices = [indices]


    # Récupérer les documents correspondant aux indices spécifiés
    documents = collection.find().sort('_id', pymongo.ASCENDING).limit(max(indices) + 1)

    documents_list = list(documents)
    #if documents_list:
        # Extraire les noms de médicaments des documents
    liens = [document['liens'] for document in documents_list]

        # Renvoyer les noms de médicaments dans l'ordre des indices spécifiés
    return [liens[i] for i in indices]
    #else:
        #return 0
    client.close()



#on crée une nouvelle colonne dans la db
def create_column(nom):
    client = pymongo.MongoClient('mongodb://localhost:27017')
    db = client['medicament']
    collection = db['nom_medicament']
    
    # Créer la colonne "liens" avec une valeur initiale
    collection.update_many({}, {'$set': {nom: None}}, upsert=True)
    
    client.close()


#on ajoute les liens dans la db
def ajouter_liens_mongodb(df_liens):
    client = MongoClient('mongodb://localhost:27017')
    db = client['medicament']
    collection = db['nom_medicament']

    for _, row in df_liens.iterrows():
        nom_medicament = row['Noms de médicaments']
        lien = row['Liens']

        # Mettre à jour le lien pour le nom de médicament donné
        collection.update_one({'nom_medicament': nom_medicament}, {'$set': {'liens': lien}}, upsert=True)
        print(f"Lien ajouté pour le médicament '{nom_medicament}'")

    client.close()
    
    
# Function to to find elements in MongoDB database
def MongoFind(database, collection):
    MyClient=MongoClient()
    MyDB= MyClient[database]
    MyCollection = MyDB[collection]

    x = MyCollection.find().sort('_id', pymongo.DESCENDING).limit(1)
    for xx in x:
        #print(xx)
        return xx
    
# Function to to find all elements in MongoDB database
def MongoFindOne(database, collection, section, DrugName):
    MyClient=MongoClient()
    MyDB= MyClient[database]
    MyCollection = MyDB[collection]

    x = MyCollection.find({"keyword":section, "Drug Name":DrugName})
    for xx in x:
        return xx['corpus']
    
# Function to insert in MongoDB database
def MongoInsert(database, collection, data):
    MyClient = MongoClient()
    MyDB= MyClient[database]
    MyCollection = MyDB[collection]
    MyCollection.insert_one(data)
    
    
