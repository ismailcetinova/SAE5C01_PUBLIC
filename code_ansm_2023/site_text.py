
import requests
from bs4 import BeautifulSoup
import pandas as pd
import mongo




databaseName = "medicament"


def scrape_sections_content(url, start_section, end_section):
    response = requests.get(url)
    html_content = response.text

    soup = BeautifulSoup(html_content, 'html.parser')

    start_anchor = soup.find('a', text=start_section)
    end_anchor = soup.find('a', text=end_section)
    
        
        
    if start_anchor and end_anchor:
        section_content = ""
        current_element = start_anchor.find_next()

        while current_element and current_element != end_anchor:
            if current_element.name == 'table':
                table = pd.read_html(str(current_element))
                if table:
                    section_content += str(table[0]) + '\n'
            elif current_element.name == 'p' and current_element.find_next() != end_anchor:
                section_content += current_element.get_text(strip=True) + '\n'

            current_element = current_element.find_next()

        return section_content.strip()

    return None




# Utilisation de la fonction scrape_sections_content pour chaque section
def p1(url):
    return scrape_sections_content(url, "4.8. Effets indésirables", '4.9. Surdosage')

def p2(url):
    return scrape_sections_content(url, "4.6. Grossesse et allaitement", "4.7. Effets sur l'aptitude à conduire des véhicules et à utiliser des machines")

def p3(url):
    return scrape_sections_content(url, "4.3. Contre-indications", "4.4. Mises en garde spéciales et précautions d'emploi")

def p4(url):
    return scrape_sections_content(url, "4.6. Fertilité, grossesse et allaitement", "4.7. Effets sur l'aptitude à conduire des véhicules et à utiliser des machines")

def ExtractURL(url,nom):
    # Extract sections
    p1_content = p1(url)
    p2_content = p2(url)
    p3_content = p3(url)
    p4_content = p4(url)

    if p1_content:
        lst_dict_p1 = {'Drug Name' :nom,'keyword': 'Effets indésirables', 'corpus': p1_content}
        mongo.MongoInsert(databaseName,nom,lst_dict_p1)
        print(lst_dict_p1)
    
    else:
        print("p1")

    if p2_content:
        lst_dict_p2 = {'Drug Name' :nom, 'keyword': 'Grossesse et allaitement', 'corpus': p2_content}
        mongo.MongoInsert(databaseName,nom ,lst_dict_p2)
        print(lst_dict_p2)
    else:
        print("p2")

    if p3_content:
        lst_dict_p3 = {'Drug Name' :nom,'keyword': 'Contre-indications', 'corpus': p3_content}
        mongo.MongoInsert(databaseName,nom ,lst_dict_p3)
        print(lst_dict_p3)

    else: 
        print("p3")
    
    if p4_content:
        lst_dict_p4 = {'Drug Name' :nom,'keyword': 'Grossesse et allaitement', 'corpus': p4_content}
        mongo.MongoInsert(databaseName,nom ,lst_dict_p4)
        print(lst_dict_p4)

    else: 
        print("p4")


#ExtractURL('https://base-donnees-publique.medicaments.gouv.fr/affichageDoc.php?specid=61266250&typedoc=R','test')