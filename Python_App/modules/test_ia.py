from pymongo import MongoClient
# Example: reuse your existing OpenAI setup
from openai import OpenAI
from bson.objectid import ObjectId
import tiktoken

def count_tokens(text):
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))

def resume_ia(nom_medicament):
  client = MongoClient("mongodb://localhost:27017/") 
  db = client["medicament"]  
  collection = db["extracted_texts"]  
  documents = collection.find_one({"name_medicament": nom_medicament, "grossesse": {"$exists": True}})

  if not documents:
        return "Aucun document trouvé pour ce médicament."
  
  elements = []
  for key in ["grossesse", "effet_indesirable", "contre_indication"]:
    if key in documents and documents[key]:  
      elements.append(documents[key])

  if not elements:
    return "Aucune information pertinente pour ce médicament."
        

#Réponse en JSON structuré
  prompt = "Résume les éléments clés du médicament " + nom_medicament + " suivant en français : " + " ".join(elements)
  token_count = count_tokens(prompt)

  if token_count > 4096:
     prompt = prompt[:4096]


  # Point to the local server
  client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")

  completion = client.chat.completions.create(
    model="model-identifier",
    messages=[
      {"role": "user", "content": prompt}
    ],
    temperature=0.7,
    top_p=1,
    frequency_penalty=0,
    presence_penalty=0
  )

  #ChainOfThoughts a regarder

  return completion.choices[0].message.content