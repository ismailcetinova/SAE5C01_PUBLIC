### Modèles d'apprentissage 

Nous avons réalisé deux modèles, leur objectif est le même, savoir à quel catégorie appartient un texte donné.

## Installation

pip install -r requirements.txt

## Utilisation 

Si les fichiers csv 'corpus_dans_csv.csv','mots_cles_dans_csv.csv' et 'csv_multi_classes.csv' ne sont pas présents, on lance d'abord mot_cle_dans_csv.py.
Il faut avoir MongoDB de connecter sur la base de données qu'on a scrapé avec l'ancien code.
Ensuit, après avoir récupéré les fichiers csv, on applique la commande: 'python -m streamlit run appli_test.py' pour lancer l'application.


