### Scraping des données pour l'apprentissage du modèle

L'objectif est de réussir à récupérer les informations des notices sur les médicaments qui sont valides et commercialisés.
Pour cela nous avons deux partis, une partie qui va récupérer les noms des médicaments et les liens de leur notice.
Une seconde partie pour scraper les informations dans les notices qui nous intéress

## Installation 

pip install -r requirements.txt


## Utilisation 

1 Lancement du conteneur MongoDB

Assurez-vous d'avoir Docker installé sur votre système. On peut lancer un conteneur MongoDB en utilisant la commande suivante :

docker run --name nom -p 27017:27017 -d mongo

2 connexion à MongoDB Compass

3 Ajout des noms et liens des médicaments

Si les noms médicaments et les liens ne sont pas présents dans la base données, on run le fichier nom_med.py pour ajouter les noms des médicaments dans la collection.
Ensuite, pour ajouter les noms, on run le fichier scraping.py; Cependant, il faut faire attention à spécifier les indices des médicaments dont on veut les liens.
indices = list(range()) on doit modifier si on veut d'autres indices.

4 Scraping des notices

Pour scraper les informations des notices, nous lançons main.py cependant il est écessaire d'indiquer les bons indices à scraper.
on peut modifier les indices sur la ligne   indices = list(range(0, 13569)).
