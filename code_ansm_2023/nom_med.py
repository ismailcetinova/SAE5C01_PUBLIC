import mongo
import scraping
import pandas as pd


df = scraping.scrap_noms()
mongo.create_column('nom_medicament')
df['contient_virgule'] = df['Première colonne'].str.contains(',')

# Supprimer les lignes qui ne contiennent pas de virgules dans la colonne spécifique
df = df[df['contient_virgule']]
df = df.drop('contient_virgule', axis=1)
df1 = pd.DataFrame({'nom_medicament': df['Première colonne']},index=df.index)


mongo.stocker_noms(df1)