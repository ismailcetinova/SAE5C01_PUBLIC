import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Chemin absolu complet vers le fichier chromedriver.exe
driver_path = './chromedriver.exe'
service = Service(driver_path)
driver = webdriver.Chrome(service=service)
# URL de la page à scraper
url = "https://base-donnees-publique.medicaments.gouv.fr/affichageDoc.php?specid=66207341&typedoc=R"

driver.get(url)

# Attendre un certain temps pour que la page se charge complètement
driver.implicitly_wait(10)  # Attendre jusqu'à 10 secondes

# Trouver l'élément de la section "4.6. Fertilité, grossesse et allaitement"
start_point = "RcpFertGrossAllait"
start_element = driver.find_element(By.CSS_SELECTOR, 'a[name="{}"]'.format(start_point))

# Trouver l'élément de la section "4.7. Effets sur l'aptitude à conduire des véhicules et à utiliser des machines"
end_point = "RcpConduite"
end_element = driver.find_element(By.CSS_SELECTOR, 'a[name="{}"]'.format(end_point))

# Trouver tous les éléments <p> avec la classe CSS 'AmmCorpsTexte' entre les deux sections
section_elements = driver.find_elements(By.XPATH, '//a[@name="{}"]/following-sibling::p[following-sibling::a[@name="{}"]]'.format(start_point, end_point))

# Récupérer le texte de chaque élément <p>
section_texts = [element.text for element in section_elements]

# Afficher les textes des sections
for section_text in section_texts:
    print(section_text)
    print('---')

# Fermer le navigateur WebDriver
driver.quit()
