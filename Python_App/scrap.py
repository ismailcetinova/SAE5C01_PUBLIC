import pandas as pd
import pdfplumber
import requests
from bs4 import BeautifulSoup
from io import BytesIO
import re
from pymongo import MongoClient
import sys
import time

sys.stdout.reconfigure(encoding='utf-8')

# Connexion à MongoDB
#Mettre localhost à la place de mongo si vous n'avez pas docker
client = MongoClient("mongodb://localhost:27017/")
db = client["medicament"]
collection = db["extracted_texts"]

# Suppression des données précédentes
collection.delete_many({})

def scraping_pdf(url, section):
    """Scraper les sections spécifiques depuis un fichier PDF"""
    texte_complet = ""
    capture = False
    pattern_section = re.compile(r"^\d+\.\d+")  # Repérer les sections numérotées
    
    response = requests.get(url)
    if response.status_code == 200:
        with pdfplumber.open(BytesIO(response.content)) as pdf:
            for page in pdf.pages:
                texte = page.extract_text()
                tables = page.extract_tables()
                if texte:
                    for ligne in texte.split('\n'):
                        if section in ligne:
                            capture = True
                        elif capture and pattern_section.match(ligne) and section not in ligne:
                            capture = False
                        if capture:
                            texte_complet += ligne + "\n"
                            if tables:
                                for table in tables:
                                    df = pd.DataFrame(table[1:], columns=table[0])
                                    texte_complet += "Tables\n"
                                    texte_complet += df.to_string(index=False) + "\n"
                                tables = None
        return texte_complet
    else:
        print(f"Erreur lors du téléchargement : {response.status_code}")
        return None

def scraping_url(url, section):
    """Scraper les sections spécifiques d'une page HTML"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    for attempt in range(3):  # Retry jusqu'à 3 fois
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            break
        except requests.exceptions.RequestException as e:
            print(f"⚠ Erreur sur {url}, tentative {attempt+1}: {e}")
            time.sleep(2)
    else:
        print(f"❌ Échec après 3 tentatives pour {url}")
        return None
    
    soup = BeautifulSoup(response.content, "html.parser", from_encoding='utf-8')
    
    texte_complet = ""
    capture = False
    pattern_section = re.compile(r"^\d+\.\d+")
    
    for element in soup.find_all(['p', 'h1', 'h2', 'h3', 'h4']):
        ligne = element.get_text(strip=True)
        if section in ligne:
            capture = True
        elif capture and pattern_section.match(ligne) and section not in ligne:
            capture = False
        if capture:
            texte_complet += ligne + "\n"
    
    return texte_complet if texte_complet else None


# Lecture des fichiers CSV
pdf_csv = pd.read_csv('liens_pdf.csv', encoding='latin-1')
R_csv = pd.read_csv('liens_R.csv', encoding='latin-1')

# Traitement des fichiers PDF
for index, rows in pdf_csv.iterrows():
    name_medicament = rows['nom_medicament']
    
    grossesse = scraping_pdf(rows['liens'], "4.6 Fertilité, grossesse et allaitement")
    effet_indesirable = scraping_pdf(rows['liens'], "4.8 Effets indésirables")
    contre_indication = scraping_pdf(rows['liens'], "4.3 Contre-indications")
    
    if grossesse and effet_indesirable:
        document = {
            "index": index + 1,
            "name_medicament": name_medicament,
            "url": rows['liens'],
            "type": "pdf",
            "grossesse": grossesse,
            "effet_indesirable": effet_indesirable,
            "contre_indication": contre_indication,
        }
        collection.insert_one(document)
        print(f"Document {index + 1} inséré dans MongoDB")
    
    with open("Output.txt", "a", encoding="utf-8") as text_file:
        text_file.write(f"--- Document {index + 1} ---\n")
        text_file.write(grossesse + "\n\n")

# Passage au scraping des pages HTML après le traitement des PDF
print("Passage au scraping des pages HTML...")
index = len(pdf_csv) + 1

for _, rows in R_csv.iterrows():
    print(f"Traitement de l'URL : {rows['liens']}")
    name_medicament = rows['name_medicament']
    
    grossesse = scraping_url(rows['liens'], "4.6. Grossesse et allaitement")
    effet_indesirable = scraping_url(rows['liens'], "4.8. Effets indésirables")
    contre_indication = scraping_url(rows['liens'], "4.3. Contre-indications")
    
    if grossesse or effet_indesirable or contre_indication:
        data = {
            "index": index,
            "url": rows['liens'],
            "type": "HTML",
            "name_medicament": name_medicament,
            "grossesse": grossesse,
            "effet_indesirable": effet_indesirable,
            "contre_indication": contre_indication,
        }
        collection.insert_one(data)
        print(f"Document {index} inséré dans MongoDB")
    
    index += 1
    time.sleep(1)  # Pause pour éviter d'être bloqué par le serveur

print(f"Les données ont été enregistrées dans la base MongoDB : {db.name}, collection : {collection.name}")