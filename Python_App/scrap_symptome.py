import pandas as pd
import requests
import io
import pdfplumber
import re
from py2neo import Graph, Node, Relationship

# Connexion à Neo4j
graph = Graph("bolt://localhost:7687", auth=("neo4j", "rootroot"))

# Chargement du fichier CSV
csv_path = 'liens_pdf.csv'
try:
    df = pd.read_csv(csv_path, encoding='ISO-8859-1')
except UnicodeDecodeError:
    df = pd.read_csv(csv_path, encoding='latin1')

# Téléchargement des PDFs
def download_pdf(url):
    response = requests.get(url)
    if response.status_code == 200:
        return io.BytesIO(response.content)
    else:
        return None

# Extraction de la pathologie traitée
def extract_treated_condition_from_pdf(pdf_file):
    treated_condition = None
    
    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            
            # Recherche de la section des indications thérapeutiques (souvent en 4.1 ou 1. dans les notices)
            if re.search(r"4\.1\s+Indications thérapeutiques", text, re.IGNORECASE) or re.search(r"1\.\s+Qu’est-ce que .* et dans quels cas est-il utilisé", text, re.IGNORECASE):
                match = re.search(r"Indications thérapeutiques[\s\S]+?(?=4\.2|2\.)", text, re.IGNORECASE)
                if match:
                    treated_condition = match.group(0).replace("Indications thérapeutiques", "").strip()
                    break
    
    return treated_condition

# Création des relations dans Neo4j
def create_neo4j_relationships(med_name, treated_condition):
    med_node = Node("Medicament", name=med_name)
    graph.merge(med_node, "Medicament", "name")
    
    if treated_condition:
        condition_node = Node("Indication", description=treated_condition)
        graph.merge(condition_node, "Indication", "description")
        
        relationship = Relationship(med_node, "TRAITE", condition_node)
        graph.merge(relationship)

# Traitement des médicaments
for index, row in df.iterrows():
    med_name = row['nom_medicament']
    pdf_url = row['liens']

    pdf_file = download_pdf(pdf_url)
    if pdf_file:
        treated_condition = extract_treated_condition_from_pdf(pdf_file)
        
        # ✅ Affichage de la condition traitée
        if treated_condition:
            print(f"📦 Médicament : {med_name}")
            print(f"🔍 Condition traitée : {treated_condition}")
            create_neo4j_relationships(med_name, treated_condition)
            print(f"✅ Insertion terminée pour : {med_name}\n")
        else:
            print(f"⚠️ Aucune condition détectée pour {med_name}")
    else:
        print(f"❌ Échec du téléchargement du PDF pour {med_name}")
