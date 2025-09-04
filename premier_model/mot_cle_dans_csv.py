from gensim.models.doc2vec import TaggedDocument
from gensim.utils import simple_preprocess
from gensim.parsing.preprocessing import strip_tags
import pymongo
from sklearn.feature_extraction.text import TfidfVectorizer
from joblib import Parallel, delayed

# Connectez-vous à votre base de données MongoDB (assurez-vous d'ajuster les paramètres de connexion selon votre configuration)
client = pymongo.MongoClient('mongodb://localhost:27017/')
db = client['medicament']

# Liste pour stocker les textes bruts et les noms de classe associés
corpus = []
class_names = []
drug_names = []

collections = db.list_collection_names()

# Parcourez toutes les collections de la base de données
for collection_name in collections:
    collection = db[collection_name]
    documents = collection.find({})
    for document in documents:
        if 'corpus' in document and 'keyword' in document and 'Drug Name' in document:
            texte_medicament = document['corpus']
            class_test = document['keyword']
            drug_name = document['Drug Name']
            if drug_name:  # Vérifier si le nom du médicament n'est pas vide
                drug_name = drug_name.split()[0]  # Récupérer le premier mot du nom du médicament
                corpus.append(texte_medicament)
                class_names.append(class_test)
                drug_names.append(drug_name)
            
            
            
# Fonction de tokenisation
def tokenize(doc):
    return simple_preprocess(strip_tags(doc), deacc=True, min_len=2, max_len=15)

# Création des objets TaggedDocument pour vos textes bruts
tagged_docs = [TaggedDocument(tokenize(doc), [str(idx)]) for idx, doc in enumerate(corpus)]

# Préparez les textes bruts pour l'extraction des mots-clés par classe
class_text_groups = {}
for class_name, text in zip(class_names, corpus):
    print('ligne 39')
    if class_name not in class_text_groups:
        print('ligne 41')
        class_text_groups[class_name] = []
    class_text_groups[class_name].append(text)

# Fonction pour extraire les mots-clés pour chaque classe
def extract_keywords(class_name, class_texts):
    tfidf_vectorizer = TfidfVectorizer(max_features=50)
    tfidf_matrix = tfidf_vectorizer.fit_transform(class_texts)
    keywords = tfidf_vectorizer.get_feature_names_out()
    print('ligne 48')
    return list(keywords)

# Utilisez joblib pour extraire les mots-clés en parallèle pour chaque classe
keywords_list = Parallel(n_jobs=-1)(delayed(extract_keywords)(class_name, class_texts) for class_name, class_texts in class_text_groups.items())

# Affichez les mots-clés pour chaque classe
for class_name, keywords in zip(class_text_groups.keys(), keywords_list):
    print(f"Classe : {class_name}")
    print(f"Mots-clés : {keywords}")
    print()
    
    
    
import pandas as pd

# Créez un DataFrame avec les classes et les mots-clés
keywords_df = pd.DataFrame({'class_name': list(class_text_groups.keys()), 'keywords': keywords_list})

# Utilisez la méthode melt() pour créer deux colonnes : "class_name" et "keyword"
keywords_df = keywords_df.melt(id_vars=['class_name'], value_vars=['keywords'], value_name='keyword')

# Affichez les mots-clés pour chaque classe
for index, row in keywords_df.iterrows():
    print(f"Classe : {row['class_name']}")
    print(f"Mots-clés : {row['keyword']}")
    print()

# Enregistrez le DataFrame dans un fichier CSV
keywords_df.to_csv('mots_cles_dans_csv.csv', sep=';', index=False)



# Créez un DataFrame à partir des listes 'corpus' et 'keywords'
df = pd.DataFrame({'corpus': corpus, 'classe': class_names, 'nom' : drug_names})

#nom du fichier CSV
csv_filename = 'corpus_dans_csv.csv'

# Enregistrez le DataFrame dans un fichier CSV
df.to_csv(csv_filename, index=False)

print(f"Données enregistrées dans {csv_filename}")



import pandas as pd

import ast
from unidecode import unidecode





# Charger le fichier CSV
csv_filename = 'corpus_dans_csv.csv'
df = pd.read_csv(csv_filename, sep=',')

# Charger le fichier CSV
csv_filename1 = 'mots_cles_dans_csv.csv'
labels = pd.read_csv(csv_filename1, sep=';')

labels['keyword'] = labels['keyword'].apply(lambda x: ast.literal_eval(x))
labels['keyword'] = labels['keyword'].apply(lambda x: [unidecode(keyword) for keyword in x])


# get number of keywords for each class
labels['number_of_keyword'] = labels['keyword'].apply(lambda row: len(row))

labels['class_index'] = labels.index

h = pd.merge(df, labels, left_on='classe', right_on='class_name', how='left')

h.to_csv('csv_multi_classes.csv', index=False)