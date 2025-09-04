import pandas as pd
import multiprocessing
import os
import mongo

import scraping_pdf
import time
import site_text
import traceback

pd.set_option('display.max_colwidth', None)

folder = 'code_ansm_2023/repository'
pdf_folder = './code_ansm_2023/repository'

import re

def clean_collection_name(name):
    cleaned_name = re.sub(r"^\.", "", name)
    cleaned_name = re.sub(r"\.$", "", cleaned_name)
    cleaned_name = re.sub(r"\.+", ".", cleaned_name)
    return cleaned_name

def traiter_indice(indice):
    #try:
        nom = mongo.get_nom_medicaments_by_indices(indice)
        nom[0] = clean_collection_name(nom[0])
        lien = mongo.get_liens_by_indices(indice)
        print(f"Lien : {lien[0]}")
        if lien[0] is None:
            return True

        if lien[0] is not None:
            if lien[0].endswith('.pdf'):
                print('ligne 51 indice ',indice)
                pdf = scraping_pdf.downloadPDFFromURL(lien[0], folder)
                pathToFiles = './code_ansm_2023/repository'
                print('pdf =====', pdf)
                if pdf is not None:
                    scraping_pdf.pdf_file(pdf, nom[0], pathToFiles)
                    time.sleep(5)
                    return True

            elif lien[0].endswith('R'):
                site_text.ExtractURL(lien[0], nom[0])
                return True
        else:
            print("Aucun lien trouvé pour l'indice", indice)
            return True

    #except Exception as e:
        #return (indice, str(e))


if __name__ == '__main__':
    num_cores = 12
    indices = list(range(0, 100))
    
    pool = multiprocessing.Pool(processes=num_cores)
    
    # Mappez la fonction et collectez les résultats
    results = pool.map(traiter_indice, indices)
    
    # Fermez la piscine de processus
    pool.close()
    pool.join()
    
    # Comptez le nombre d'indices ayant réussi et les erreurs
    successful_count = sum(1 for result in results if result is True)
    errors = [result for result in results if isinstance(result, tuple)]
    
    # Enregistrez les erreurs dans un fichier texte
    with open('erreurs.txt', 'w') as file:
        for indice, error in errors:
            file.write(f"Erreur pour l'indice {indice}: {error}\n")
    
    # Affichez le nombre d'indices ayant réussi
    print(f"Nombre d'indices ayant réussi : {successful_count}/{len(indices)}")
