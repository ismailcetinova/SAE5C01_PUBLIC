import pandas as pd
import requests
import io
import pdfplumber
from py2neo import Graph, Node, Relationship
import re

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

# Nettoyage des effets indésirables
def clean_effect(effect):
    effect = re.sub(r'\(\d+\)', '', effect)  # Supprime les notes de bas de page (ex: (1))
    effect = re.sub(r'\s+', ' ', effect)  # Supprime les espaces multiples
    effect = effect.strip()
    return effect

# Fusion des effets fragmentés sur plusieurs lignes
def merge_multiline_effects(effects):
    merged_effects = []
    temp_line = ""
    for effect in effects:
        # Détecte des fragments de phrase à compléter
        if re.match(r'^[dD]’|^[de] |^[àâäéèêëîïôöùûüç]', effect.lower()) or effect.islower():
            temp_line += " " + effect
        else:
            if temp_line:
                merged_effects.append(temp_line.strip())
                temp_line = ""
            temp_line = effect
    if temp_line:
        merged_effects.append(temp_line.strip())
    return merged_effects

# Extraction des effets indésirables à partir des tableaux
def extract_effects_from_pdf(pdf_file):
    effects = []
    in_section_4_8 = False
    frequency_keywords = [
        'très fréquent', 'fréquent', 'peu fréquent', 'rare',
        'très rare', 'fréquence indéterminée', 'fréquence',
        'indéterminée', 'classe de systèmes', 'classes de systèmes',
        'meddra', 'organes', 'troubles', 'affections', 'x'
    ]

    with pdfplumber.open(pdf_file) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""

            # Détection de la section 4.8
            if re.search(r"4\.8\s+Effets indésirables", text, re.IGNORECASE):
                in_section_4_8 = True

            if in_section_4_8 and re.search(r"4\.9", text):
                break

            if in_section_4_8:
                tables = page.extract_tables()
                for table in tables:
                    for row in table:
                        # Cas 1 : Présence de "X"
                        if any(cell and ('X' in cell or 'x' in cell) for cell in row[1:]):
                            if row[0] and row[0].strip().lower() not in frequency_keywords:
                                effects.append(clean_effect(row[0]))

                        # Cas 2 : Effets listés après ":"
                        for cell in row:
                            if cell and ':' in cell:
                                items = cell.split(':', 1)[-1]
                                items = re.split(r',|\n', items)
                                for item in items:
                                    effect = clean_effect(item)
                                    if effect.lower() not in frequency_keywords:
                                        effects.append(effect)

                        # Cas 3 : Effets directement listés
                        for cell in row:
                            if cell and not any(freq in cell.lower() for freq in frequency_keywords):
                                items = re.split(r'\n', cell)
                                for item in items:
                                    effect = clean_effect(item)
                                    if effect:
                                        effects.append(effect)

    # Fusion des effets fragmentés
    merged_effects = merge_multiline_effects(effects)

    # Suppression des doublons et des entrées vides
    return list(set(filter(None, merged_effects)))

# Création des relations Neo4j
def create_neo4j_relationships(med_name, effects):
    med_node = Node("Medicament", name=med_name)
    graph.merge(med_node, "Medicament", "name")

    for effect in effects:
        effect_node = Node("EffetIndesirable", name=effect)
        graph.merge(effect_node, "EffetIndesirable", "name")

        relationship = Relationship(med_node, "PROVOQUE", effect_node)
        graph.merge(relationship)

# Traitement des médicaments
for index, row in df.iterrows():
    med_name = row['nom_medicament']
    pdf_url = row['liens']

    pdf_file = download_pdf(pdf_url)
    if pdf_file:
        effects = extract_effects_from_pdf(pdf_file)

        # ✅ Affichage des effets indésirables extraits
        # print(f"\n📦 Médicament : {med_name}")
        # print(f"🔍 Effets indésirables détectés ({len(effects)}):")
        # for effect in effects:
            # print(f" - {effect}")

        create_neo4j_relationships(med_name, effects)
        print(f"✅ Traitement terminé pour : {med_name}\n")
    else:
        print(f"❌ Échec du téléchargement du PDF pour {med_name}")
