#!/usr/bin/env python
# coding: utf-8

import os
import re
import pandas as pd
from tika import parser
#from mongo import MongoInsert
#from mongo import SQLMigration
import camelot
import time
import requests
import mongo
from PyPDF2 import PdfReader


databaseName = "medicament"
DBsql = "CodexANSMSQL"
IPAdrress = '//localhost:27017'
lst_dict = []

rx = re.compile(r'''
        ^
        (?:\d+\.\d+\s )?
        [\s\S]*?
        (?=^\d+\.\d+\s)

        ''', re.VERBOSE | re.MULTILINE)

# Function to convert .doc and .docx to .pdf
def convertToPDF(path, file):
    instruction = "lowriter --convert-to pdf " + path + "/" + file + " --outdir " + path
    os.system(instruction)

# Function to remove file
def removeFile(path,file):
    instruction = "rm " + path + "/" + file 
    os.system(instruction)

# Function for Page Number Extraction
def extractPageNumber(textSection):
    print('textSection =',textSection)
    mylist = []
    
    npage = re.findall(r'\n\n\n\n\n\n\d{1,9}', textSection)
    if len(npage) == 0:
        npage = re.findall(r'\n\n\n\n\n\d{1,9}', textSection)
        if len(npage) == 0:
            print('ligne 44')
            npage = re.findall(r'\n\n\n\n\d{1,9}', textSection)
            if len(npage) == 0:
                print('ligne 47')
                npage = re.findall(r'\n\n\n\d{1,9}', textSection) 
                if len(npage) == 0:
                    print('ligne 50')
                    npage = re.findall(r'\n\n\d{1,9}', textSection) 
                    print('npage =',npage)
                    if len(npage) == 0:
                        print('ligne 54')
                        npage = re.findall(r'\n\d{1,9}', textSection)
                        print('ligne 74')
                        print((npage))
                        if len(npage)==0:
                            return ('pas de pages')
                        for p in range(0, len(npage)):
                            print('npage=' ,len(npage))
                            print('ligne 177')
                            n =' '.join(npage[p]).split() 
                            print(n)
                            mylist.append(''.join(n))
                        mylist.insert(0, str(int(mylist[0]) - 1))   
                        mystring = ', '.join(mylist)
                        
                            
                            
                        
                            
                        
                    else:
                        print('ligne 74')
                        for p in range(0, len(npage)):
                            print(npage)
                            print('ligne 77')
                            n =' '.join(npage[p]).split() 
                            print(n)
                            mylist.append(''.join(n))
                        mylist.insert(0, str(int(mylist[0]) - 1))   
                        mystring = ', '.join(mylist)
                else:
                    print('ligne 81')
                    for a in range(0, len(npage)):
                        
                        n =' '.join(npage[a]).split() 
                        mylist.append(''.join(n))
                    mylist.insert(0, str(int(mylist[0]) - 1))   
                    mystring = ', '.join(mylist)
            else:
                print('ligne 89')
                for a in range(0, len(npage)):
                    print('ligne 91')
                    n =' '.join(npage[a]).split() 
                    mylist.append(''.join(n))
                mylist.insert(0, str(int(mylist[0]) - 1))   
                mystring = ', '.join(mylist)
        else:
            print('ligne 97')
            for a in range(0, len(npage)):
                print('ligne 99')
                n =' '.join(npage[a]).split() 
                mylist.append(''.join(n))
            mylist.insert(0, str(int(mylist[0]) - 1))   
            mystring = ', '.join(mylist)
        print('ligne 68')
        print(mystring)
    else:
        print('ligne 9')
        for a in range(0, len(npage)):
            print('ligne 984')
            n =' '.join(npage[a]).split() 
            mylist.append(''.join(n))
        mylist.insert(0, str(int(mylist[0]) - 1))   
        mystring = ', '.join(mylist)
    print('lige 6')
    print(mystring)            
    return mystring

# Function for Table Extraction
def extracTable(file, lst):
    
    print('la liste est:',lst)
    print('taille',len(lst))
    print(type(lst))
    
    
    tables = camelot.read_pdf(file, pages=lst, flavor='stream', multiple_tables=True)
    print('étape passée')

    print(tables.n)
    HTMLTable = []
    for i in range(0, tables.n):
        print('ligne 124')
        j = 0
        d = tables[i].df.shape
        dim1 = list(d)[0]-1
        dim2 = list(d)[1]-1
        start = tables[i].df.iloc[0,0]
        if start !="":
            print('ligne 131')
            """end = tables[i].df.iloc[dim1,dim2]
            is_content_extracted = False
            previous_end = ""
            while (end == "") and ((dim2 - j) >= 0) or (len(end) < 3):
                if (dim2 - j == -4  ):
                    break
                print('ligne 134')
                print('ligne 135',dim2 - j)
                print('ligne 136',len(end))
                
                #end = tables[i].df.iloc[dim1,dim2-j]
                
                print('ligne 139',len(end))
                j = j+1
                if (end == previous_end):
                    is_content_extracted = True
                    break
                previous_end = end
    

            if is_content_extracted:
                break
            """    
            print('ligne 137')
            tables[i].df.columns = tables[i].df.iloc[0]
            tables[i].df.drop([0], inplace = True)
            tablesConv = tables[i].df.to_html()
            row ={'table' : tablesConv, 'start' : start}
            HTMLTable.append(row)
            print('ligne 143')
    return HTMLTable

# Function for Table Extraction and Insertion
def extractInsertTable(text, HTMLTable):
    
    for i in range(0,len(HTMLTable)):
        table = HTMLTable[i]['table']
        start = HTMLTable[i]['start']
        #end = HTMLTable[i]['end']
        print('ligne 106')
        if (len(end) > 20):
            print('ligne 108')
            words = end.split()
            word = words[-3:]
            #end = ' '.join(word)
        start = start.replace(" ", "\s*")
        start = start.replace("-", "-\s*")
        start = start.replace("(", "\(")
        start = start.replace(")", "\)")
        start = start.replace("**", "\**")
        """end = end.replace(" ", "\s*")
        end = end.replace("-", "-\s*")
        end = end.replace("(", "\(")
        end = end.replace(")", "\)")
        end = end.replace("**", "\**")
        """
        oldTables = r"(?=\s%s)(.*?)(?=%s)" %(start, end)
        if (re.search(oldTables, text, re.DOTALL)):
            print('ligne 124')
            matches = re.search(oldTables, text, re.DOTALL)
            extractedOldTables = matches.group()
            text = text.replace(extractedOldTables, table)
    print(text)
    return text

# Function to move and rename extracted PDF files
def moveFile(path, file, name):
    renameFile = "mv " + path + "/" + file + " " + path + "/" + name + ".pdf"
    os.system(renameFile)
    moveCommand = "mv " + path + "/" + name + ".pdf" + " ./storedFiles"
    os.system(moveCommand)

def extract_text_from_pdf(file_path):
    """
    Extrait le texte d'un fichier PDF.

    Args:
        file_path (str): Chemin complet vers le fichier PDF.

    Returns:
        str: Texte extrait.
    """
    try:
        reader = PdfReader(file_path)
        text = "".join([page.extract_text() or "" for page in reader.pages])
        return text.replace("DÉNOMINATION DU MÉDICAMENT", "DENOMINATION DU MEDICAMENT")
    except Exception as e:
        print(f"Erreur lors de l'extraction du texte du fichier {file_path}: {e}")
        return ""

# Function for PDF sections extraction
def ExtractPDF(path,nom):
    # Find PDF files
    pdfFiles = []
    wordFiles = []
    if len(os.listdir(path)) == 0:
        print ("Wainting for new document")
    else:
        for filename in os.listdir(path):
            if filename.endswith('.doc'):
                wordFiles.append(filename)
                wordFiles.sort(key=str.lower)
                convertToPDF(path, filename)
                removeFile(path, filename)
            elif filename.endswith('.docx'):
                wordFiles.append(filename)
                wordFiles.sort(key=str.lower)
                convertToPDF(path, filename)
                removeFile(path, filename)
        for filename in os.listdir(path):
            if filename.endswith('.pdf'):
                pdfFiles.append(filename)
                pdfFiles.sort(key=str.lower)
        print('\nHere are the PDF files found in the repository: ', pdfFiles)
        
    #Extract text
    #Extract drug name
    for file in pdfFiles:
        file_path = path + "/" + file
        text = extract_text_from_pdf(file_path)  
        text = text.replace("DÉNOMINATION DU MÉDICAMENT", "DENOMINATION DU MEDICAMENT")
        listr = re.split("(?=1. DENOMINATION DU MEDICAMENT)", text)
        for lst in listr :
            if (re.findall(r"([^.]DENOMINATION DU MEDICAMENT[^.]*\.)",lst) ):
                nameDrug = re.findall(r"([^.]DENOMINATION DU MEDICAMENT[^.]*\.)",lst) 
                stopw = ['\\n','2.','DENOMINATION','DU','MEDICAMENT', 'ET', 'VOIE(S)','D’ADMINISTRATION']
                Listwords =' '.join(nameDrug).split() 
                resultwords  = [word for word in Listwords if word not in stopw]
                if resultwords != []:
                    firstWordDrug = resultwords[0]
                else :
                    firstWordDrug = nom
                DrugName = ' '.join(resultwords)
                
                # Extract sections 
                section = [match.group(0) for match in rx.finditer(lst)]
                patterns = ['Effets indésirables','Fertilité, grossesse et allaitement','Fécondité, grossesse et allaitement','Contre-indications']
                # Find sections : Effets indésirables, grossesse et allaitement , Contre-indications
                for pattern in patterns:
                    for i in range(0,len(section)):
                        print(i)
                        print(len(section))
                        
                        if re.search(pattern,section[i]):
                            if (pattern == "Fertilité, grossesse et allaitement") or (pattern == "Fécondité, grossesse et allaitement"):
                                print("détecté")
                                lst_dict = {'Drug Name': DrugName, 'keyword': 'Grossesse et allaitement' , 'corpus':section[i],  'PDFName' : file}
                                mongo.MongoInsert(databaseName, firstWordDrug, lst_dict)
                                print(lst_dict)
                            
                            elif (pattern == 'Effets indésirables'):
                                
                                page = extractPageNumber(section[i])
                                print('ligne 198')
                                print(path + "/" + file, page)
                                tableau = extracTable(path + "/" + file, page)
                                print('ligne 200')
                                
                                section[i] = extractInsertTable(section[i],tableau)
                                lst_dict = {'Drug Name': DrugName, 'keyword': pattern, 'corpus':section[i], 'page':page, 'table': tableau, 'PDFName' : file}
                                mongo.MongoInsert(databaseName, firstWordDrug, lst_dict)
                                print(lst_dict)
                                
                            
                            else: 
                                lst_dict = {'Drug Name': DrugName, 'keyword': pattern, 'corpus':section[i],  'PDFName' : file}
                                mongo.MongoInsert(databaseName, firstWordDrug, lst_dict)
                                print(lst_dict)

        #moveFile(path, file, firstWordDrug)
        #SQLMigration(databaseName, DBsql, IPAdrress)
        #print(firstWordDrug, "is extracted and stored.")
        
 
 
#code ajouté         
def downloadPDFFromURL(url, folder):
    # Extract the filename from the URL
    filename = url.split("/")[-1]
    print(f"Téléchargement du fichier : {filename}")
    filepath = os.path.join(folder, filename)
    print(f"Dossier : {filepath}")
    # Send a GET request to the URL
    print(f"URL :  {url}")
    response = requests.get(url)
    if response.status_code == 200:
        # sauvegarder le fichier
        with open(filepath, 'wb') as file:
            file.write(response.content)
        print("téléchargement pdf réussi: ", filename)
        return filename
    else:
        print("erreur.")










def check_pdf(url):
    return url.lower().endswith('.pdf')

import os
import shutil

def vider_dossier(dossier):
    
    if os.path.exists(dossier):
        for nom_fichier in os.listdir(dossier):
            chemin = os.path.join(dossier, nom_fichier)
            if os.path.isfile(chemin):
                os.remove(chemin)
            elif os.path.isdir(chemin):
                shutil.rmtree(chemin)
        print("Le dossier a été vidé avec succès.")
    else:
        print("Le dossier spécifié n'existe pas.")


def pdf_file(file,nom,path):
    file_data = parser.from_file(path + "/" + file)
    time.sleep(5)
    text = file_data['content'] 
    text = text.replace("DÉNOMINATION DU MÉDICAMENT", "DENOMINATION DU MEDICAMENT")
    listr = re.split("(?=1. DENOMINATION DU MEDICAMENT)", text)
    for lst in listr :
        if (re.findall(r"([^.]DENOMINATION DU MEDICAMENT[^.]*\.)",lst) ):
            nameDrug = re.findall(r"([^.]DENOMINATION DU MEDICAMENT[^.]*\.)",lst) 
            stopw = ['\\n','2.','DENOMINATION','DU','MEDICAMENT', 'ET', 'VOIE(S)','D’ADMINISTRATION']
            Listwords =' '.join(nameDrug).split() 
            resultwords  = [word for word in Listwords if word not in stopw]
            if resultwords != []:
                firstWordDrug = resultwords[0]
            else :
                firstWordDrug = nom
            DrugName = ' '.join(resultwords)
            
            # Extract sections 
            section = [match.group(0) for match in rx.finditer(lst)]
            patterns = ['Effets indésirables','Fertilité, grossesse et allaitement','Fécondité, grossesse et allaitement','Contre-indications']
            # Find sections : Effets indésirables, grossesse et allaitement , Contre-indications
            for pattern in patterns:
                for i in range(0,len(section)):
                    print(i)
                    print(len(section))
                    
                    if re.search(pattern,section[i]):
                        if (pattern == "Fertilité, grossesse et allaitement") or (pattern == "Fécondité, grossesse et allaitement"):
                            print("détecté")
                            lst_dict = {'Drug Name': DrugName, 'keyword': 'Grossesse et allaitement' , 'corpus':section[i],  'PDFName' : file}
                            mongo.MongoInsert(databaseName, firstWordDrug, lst_dict)
                            print(lst_dict)
                           
                        elif (pattern == 'Effets indésirables'):
                            
                            page = extractPageNumber(section[i])
                            print('ligne 198')
                            print(path + "/" + file, page)
                            tableau = extracTable(path + "/" + file, page)
                            print('ligne 200')
                            
                            section[i] = extractInsertTable(section[i],tableau)
                            lst_dict = {'Drug Name': DrugName, 'keyword': pattern, 'corpus':section[i], 'page':page, 'table': tableau, 'PDFName' : file}
                            mongo.MongoInsert(databaseName, firstWordDrug, lst_dict)
                            print(lst_dict)
                                
                            
                        else: 
                            lst_dict = {'Drug Name': DrugName, 'keyword': pattern, 'corpus':section[i],  'PDFName' : file}
                            mongo.MongoInsert(databaseName, firstWordDrug, lst_dict)
                            print(lst_dict)

#while True:
    #pathToFiles = './code_ansm_2023/repository'
    #ExtractPDF(pathToFiles,'test')
    #time.sleep(5)
    #print ("\nThere is no documents in the repository " + pathToFiles)
    #break 