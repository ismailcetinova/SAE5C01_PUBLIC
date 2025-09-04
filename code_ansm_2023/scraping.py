from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
import mongo

from bs4 import BeautifulSoup
import pandas as pd
import time
import itertools


from selenium import webdriver

class WebDriverPool:
    def __init__(self, driver_path):
        self.driver_path = driver_path
        self.pool = []

    def get_driver(self):
        if self.pool:
            return self.pool.pop()
        else:
            return self.create_driver()

    def release_driver(self, driver):
        self.pool.append(driver)

    def create_driver(self):
        service = webdriver.chrome.service.Service(self.driver_path)
        return webdriver.Chrome(service=service)


driver_pool = WebDriverPool('./chromedriver.exe')




def scrap_noms():
    service = Service()
    options = webdriver.ChromeOptions()
    driver = webdriver.Chrome(service=service, options=options)
    driver.get('http://agence-prd.ansm.sante.fr/php/ecodex/index.php')


    #sélectionner "valide" dans Etat de l'autorisation
    type_etat = driver.find_element(By.NAME,'lstEtat')
    option_etat = type_etat.find_element(By.XPATH, "//option[text()='Valide']")
    option_etat.click()

    #sélectionner 'commercialisée' dans Commercialisation 
    type_com = driver.find_element(By.NAME,'lstComm')
    option_com = type_com.find_element(By.XPATH, "//option[text()='Commercialisée']")
    option_com.click()



    # Cliquer sur le bouton "OK"
    ok_button = driver.find_element(By.XPATH, "//input[@value='OK']")
    ok_button.click()
    driver.implicitly_wait(5)
    data = []
    page_counter = 1

    while True:
        
        html = driver.page_source
        soup = BeautifulSoup(html, 'html.parser')
        first_columns = soup.select("table tr td:nth-of-type(1) a")

        
        for column in first_columns:
            value = column.get_text(strip=True)
            data.append(value)

        try:
            # Vérifier si on doit cliquer sur '>>' pour passer à la page suivante
            if page_counter % 10 == 0:
                # Chercher >>
                next_link = driver.find_element(By.XPATH, "//a[text()='>>']")
                if 'disabled' in next_link.get_attribute('class'):
                    break  # Sortir de la boucle si c'est le dernier lien
                next_link.click()
            else:
                next_page_link = driver.find_element(By.XPATH, "//a[text()='" + str(page_counter + 1) + "']")
                next_page_link.click()

            page_counter += 1
        except:
            break  # Sortir de la boucle si le lien de la page +1 n'existe pas


    df = pd.DataFrame(data, columns=['Première colonne'])
    with pd.option_context('display.max_rows', None):
        print(df)
    driver.quit()
    return df
    
    
    

def scrap_page(liste, driver_pool):
    liens_pages = []
    fenetre_principale = None

    for medicament in liste:
        driver = driver_pool.get_driver()

        if not fenetre_principale:
            fenetre_principale = driver.current_window_handle

        driver.get('https://data.ansm.sante.fr/')

        driver.implicitly_wait(5)

        search_bar = driver.find_element(By.CLASS_NAME, 'AutocompleteInput')

        search_bar.click()  
        search_bar.clear()
        search_bar.send_keys(medicament)
        time.sleep(5) 
        search_bar.send_keys(Keys.RETURN)
        driver.implicitly_wait(5)
        time.sleep(5)

        lien_bdpm = driver.find_element(By.XPATH, "//a[contains(@href, 'base-donnees-publique.medicaments.gouv.fr')]")

        url_bdpm = lien_bdpm.get_attribute('href')
        liens_pages.append(url_bdpm)
        print(liens_pages)

        # Ouvrir le lien dans une nouvelle fenêtre
        driver.execute_script("window.open(arguments[0], '_blank');", url_bdpm)
        driver.switch_to.window(driver.window_handles[1])
        time.sleep(5)
        driver.close()

        driver.switch_to.window(fenetre_principale)
        driver.implicitly_wait(5)

        driver_pool.release_driver(driver)

    df_liens = pd.DataFrame({'Noms de médicaments': liste, 'Liens': liens_pages})
    return df_liens





def scrap_lien(dataframe, driver_pool):
    list_liens_res = []

    for i in dataframe['Liens']:
        driver = driver_pool.get_driver()

        driver.get(i)
        time.sleep(5)

        onglet_special = None
        onglet_trouve = False
        try:
            onglet_special = driver.find_element(By.XPATH, '//img[@alt="Onglet Résumé des caractéristiques du produit et Notice"]')
            onglet_trouve = True
        except:
            pass

        if onglet_special:
            fenetre_principale_handle = driver.current_window_handle
            driver.execute_script("arguments[0].click();", onglet_special)
            time.sleep(5)

            # Gérer la fenêtre de confirmation
            alert = driver.switch_to.alert
            alert.accept()
            time.sleep(5)

            # Récupérer les handles des fenêtres ouvertes
            handles = driver.window_handles

            # Basculer vers la nouvelle fenêtre (différente de la fenêtre principale)
            for handle in handles:
                if handle != fenetre_principale_handle:
                    driver.switch_to.window(handle)
                    break

            url_special = driver.current_url
            list_liens_res.append(url_special)
            driver.close()
            driver.switch_to.window(fenetre_principale_handle)

        else:
            onglet_res = None
            try:
                onglet_res = driver.find_element(By.XPATH, '//img[@alt="Onglet résumé des caractéristiques du produit"]')
                onglet_trouve = True
            except NoSuchElementException:
                pass

            if onglet_res:
                driver.execute_script("arguments[0].click();", onglet_res)
                time.sleep(5)
                url_res = driver.current_url
                list_liens_res.append(url_res)

        if not onglet_trouve:
            list_liens_res.append(i)

        driver_pool.release_driver(driver)

    df_liens = pd.DataFrame({'Liens': list_liens_res})
    dataframe['Liens'] = df_liens['Liens']
    return dataframe





def insert_lien(indice):
    
    
    
    
    c=0
    j = 0
    for i in [indice]:
        j = j+1
        
        
        a = mongo.get_nom_medicaments_by_indices(i)
        z = scrap_page(a,driver_pool)
        h= scrap_lien(z,driver_pool)
        mongo.ajouter_liens_mongodb(h)  
        print(j)
    
import multiprocessing


if __name__ == '__main__':
    # Nombre de cœurs disponibles sur ton système
    num_cores = 12

    # Liste des indices à traiter
    indices = list(range(0, 100))

    # Création de la piscine de processus
    pool = multiprocessing.Pool(processes=num_cores)

    # Exécution de la fonction insert_lien en parallèle sur les indices
    pool.map(insert_lien, indices)

    # Fermeture de la piscine de processus
    pool.close()
    pool.join()