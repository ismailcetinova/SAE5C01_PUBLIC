import pandas as pd
from gensim.models.doc2vec import TaggedDocument
from gensim.utils import simple_preprocess
from sklearn.model_selection import train_test_split
import ast
from unidecode import unidecode
import nltk
nltk.download('wordnet')

import re
import string
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from gensim.utils import simple_preprocess
from gensim.parsing.preprocessing import strip_tags
from gensim.models.doc2vec import TaggedDocument
from lbl2vec import Lbl2Vec
stop_words = set(stopwords.words('french'))
lemmatizer = WordNetLemmatizer()

# Fonction de nettoyage du texte
def clean_text(text):
    # Convertir en minuscules
    text = text.lower()
    # Supprimer les balises HTML (si présentes)
    text = re.sub('<.*?>', '', text)
    # Supprimer la ponctuation
    text = text.translate(str.maketrans('', '', string.punctuation))
    # Tokenization
    tokens = word_tokenize(text)
    # Supprimer les mots vides
    tokens = [token for token in tokens if token not in stop_words]
    # Lemmatisation
    tokens = [lemmatizer.lemmatize(token) for token in tokens]
    # Rejoindre les tokens pour reformer le texte nettoyé
    cleaned_text = ' '.join(tokens)
    
    return cleaned_text

# Charger le fichier CSV contenant les textes et la classe associée à chacun
corpus_csv_filename = 'corpus_dans_csv.csv'
corpus_df = pd.read_csv(corpus_csv_filename,sep=',')
corpus_df['corpus'] = corpus_df['corpus'].apply(clean_text)

# Charger le fichier CSV pour les mots-clés et les classes
keywords_csv_filename = 'mots_cles_dans_csv.csv'
labels = pd.read_csv(keywords_csv_filename,sep=';')

train_df, test_df = train_test_split(corpus_df, test_size=0.33, random_state=42)






# on sépare les keywords et on les conserve dans une liste

labels['keyword'] = labels['keyword'].apply(lambda x: ast.literal_eval(x))
labels['keyword'] = labels['keyword'].apply(lambda x: [unidecode(keyword) for keyword in x])


# on obtient le nombre de keywords par classe
labels['number_of_keyword'] = labels['keyword'].apply(lambda row: len(row))

labels['class_index'] = labels.index

# Merge pour obtenir les indices de classe dans train_df
train_df = pd.merge(corpus_df, labels, left_on='classe', right_on='class_name', how='left')
train_df = train_df[['classe','corpus', 'class_index']]
print('ligne 64')
print(train_df)
# Merge pour obtenir les indices de classe dans test_df
test_df = pd.merge(corpus_df, labels, left_on='classe', right_on='class_name', how='left')
test_df = test_df[['classe','corpus', 'class_index']]
print(test_df)







# doc: document text string
# returns tokenized document
# strip_tags removes meta tags from the text
# simple preprocess converts a document into a list of lowercase tokens, ignoring tokens that are too short or too long 
# simple preprocess also removes numerical values as well as punktuation characters
def tokenize(doc):
    return simple_preprocess(strip_tags(doc), deacc=True, min_len=2, max_len=15)

# add data set type column
train_df['data_set_type'] = 'train'
test_df['data_set_type'] = 'test'

# concat train and test data
df_corpus = pd.concat([train_df,test_df]).reset_index(drop=True)
print('ligne 51')
print(df_corpus['corpus'])
# reduce dataset to only articles that belong to classes where we defined our keywords
df_corpus = df_corpus[df_corpus['class_index'].isin(list(labels['class_index']))]

# tokenize and tag documents for Lbl2Vec training
df_corpus['tagged_docs'] = df_corpus.apply(lambda row: TaggedDocument(tokenize(row['corpus']), [str(row.name)]), axis=1)

# add doc_key column
df_corpus['doc_key'] = df_corpus.index.astype(str)

# add class_name column
df_corpus = df_corpus.merge(labels, left_on='class_index', right_on='class_index', how='left')

print(df_corpus.columns)



new_keywords_list = labels['keyword'].tolist()
print(new_keywords_list)
# init model with parameters
Lbl2Vec_model = Lbl2Vec(keywords_list=new_keywords_list, tagged_documents=df_corpus['tagged_docs'][df_corpus['data_set_type'] == 'train'], label_names=list(labels.class_name), similarity_threshold=0.43, min_num_docs=50, epochs=10)
print(labels.keyword)
# train model
Lbl2Vec_model.fit()

from sklearn.metrics import f1_score

# predict similarity scores
model_docs_lbl_similarities = Lbl2Vec_model.predict_model_docs()
print('ligne 123')

# merge DataFrames to compare the predicted and true category labels
evaluation_train = model_docs_lbl_similarities.merge(df_corpus[df_corpus['data_set_type'] == 'train'], left_on='doc_key', right_on='doc_key')
y_true_train1 = evaluation_train['class_name']
y_pred_train1 = evaluation_train['most_similar_label']

print('F1 score:',f1_score(y_true_train1, y_pred_train1, average='micro'))



# predict similarity scores of new test documents (they were not used during Lbl2Vec training)
new_docs_lbl_similarities = Lbl2Vec_model.predict_new_docs(tagged_docs=df_corpus['tagged_docs'][df_corpus['data_set_type']=='test'])

# merge DataFrames to compare the predicted and true topic labels
evaluation_test = new_docs_lbl_similarities.merge(df_corpus[df_corpus['data_set_type']=='test'], left_on='doc_key', right_on='doc_key')
y_true_test = evaluation_test['class_name']
y_pred_test = evaluation_test['most_similar_label']

print('F1 score:',f1_score(y_true_test, y_pred_test, average='micro'))
print("F1' score:",f1_score(y_true_train1, y_pred_train1, average='micro'))


# text dont on va chercher à classifier
#new_text = "Affections du système nerveux"

# Prétraitement du nouveau texte
#preprocessed_text = tokenize(new_text)

# Créer un TaggedDocument pour le nouveau texte
#new_tagged_doc = TaggedDocument(preprocessed_text, ['new_doc'])

# Prédiction de similarité pour les nouveaux textes
#new_docs_lbl_similarities = Lbl2Vec_model.predict_new_docs(tagged_docs=[new_tagged_doc])

# Prédiction de similarité pour les nouveaux textes 
#new_docs_lbl_similarities = Lbl2Vec_model.predict_new_docs(tagged_docs=[new_tagged_doc])

# Obtention de la classe prédite pour le nouveau texte
#predicted_class_name = new_docs_lbl_similarities['most_similar_label'].iloc[0]

#print("Le nouveau texte appartient à la classe :", predicted_class_name)





