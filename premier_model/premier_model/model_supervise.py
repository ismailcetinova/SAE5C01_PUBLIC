import pandas as pd
from sklearn.feature_selection import chi2
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.feature_extraction.text import TfidfTransformer
from sklearn.naive_bayes import MultinomialNB

df = pd.read_csv('csv_multi_classes.csv')
df.head()


category_id_df = df[['classe', 'class_index']].drop_duplicates().sort_values('class_index')
category_to_id = dict(category_id_df.values)
id_to_category = dict(category_id_df[['class_index', 'classe']].values)
print(df.head())



french_stop_words = ['a', 'ai', 'aie', 'aient', 'aies', 'ait', 'alors', 'as', 'au', 'aucun', 'aura', 'aurai', 'auraient', 'aurais', 'aurait', 'auras', 'aurez', 'auriez', 'aurions', 'aurons', 'auront', 'aussi', 'autre', 'aux', 'avaient', 'avais', 'avait', 'avant', 'avec', 'avez', 'aviez', 'avions', 'avoir', 'avons', 'ayant', 'beaucoup', 'car', 'ce', 'ceci', 'cela', 'celà', 'ces', 'cet', 'cette', 'ceux', 'chaque', 'ci', 'comme', 'comment', 'd', 'dans', 'de', 'des', 'du', 'dedans', 'dehors', 'depuis', 'derrière', 'des', 'dessous', 'devant', 'devez', 'devra', 'devraient', 'devrais', 'devrait', 'devras', 'devrez', 'devriez', 'devrions', 'devrons', 'devront', 'doit', 'doivent', 'donc', 'dont', 'dos', 'droite', 'du', 'dès', 'déjà', 'elle', 'elles', 'en', 'encore', 'es', 'est', 'et', 'eu', 'eue', 'eues', 'euh', 'eus', 'eusse', 'eussent', 'eusses', 'eussiez', 'eussions', 'eut', 'eux', 'eûmes', 'eût', 'eûtes', 'fait', 'façon', 'fera', 'ferai', 'feraient', 'ferais', 'ferait', 'feras', 'ferez', 'feriez', 'ferions', 'ferons', 'feront', 'fois', 'font', 'force', 'furent', 'fus', 'fusse', 'fussent', 'fusses', 'fussiez', 'fussions', 'fut', 'fûmes', 'fût', 'fûtes', 'ha', 'haut', 'hors', 'ici', 'il', 'ils', 'j', 'je', 'juste', 'la', 'la', 'laquelle', 'le', 'le', 'lequel', 'les', 'les', 'lesquelles', 'lesquels', 'leur', 'leurs', 'lui', 'là', 'ma', 'maintenant', 'mais', 'mes', 'mien', 'mienne', 'miennes', 'miens', 'moi', 'moins', 'mon', 'ne', 'ni', 'nommés', 'notre', 'nous', 'ou', 'où', 'par', 'parce', 'pas', 'peut', 'peu', 'plupart', 'pour', 'pourquoi', 'quand', 'que', 'quel', 'quelle', 'quelles', 'quels', 'qui', 'sa', 'sans', 'se', 'sera', 'serai', 'seraient', 'serais', 'serait', 'seras', 'serez', 'seriez', 'serions', 'serons', 'seront', 'ses', 'si', 'sien', 'sienne', 'siennes', 'siens', 'soi', 'soit', 'sont', 'sous', 'soyez', 'soyons', 'suis', 'sur', 'ta', 'tandis', 'te', 'tellement', 'tels', 'tes', 'toi', 'ton', 'tous', 'tout', 'trop', 'très', 'tu', 'un', 'une', 'va', 'vais', 'vas', 'vers', 'vu', 'ça', 'étaient', 'étais', 'était', 'étant', 'état', 'étiez', 'étions', 'été', 'étés', 'êtes', 'être']


tfidf = TfidfVectorizer(sublinear_tf=True, min_df=5, norm='l2', encoding='latin-1', ngram_range=(1, 2), stop_words=french_stop_words)
features = tfidf.fit_transform(df.corpus).toarray()
labels = df.class_index
print(features.shape)


N = 2
for Classe, t in sorted(category_to_id.items()):
  features_chi2 = chi2(features, labels == t)
  indices = np.argsort(features_chi2[0])
  feature_names = np.array(tfidf.get_feature_names_out())[indices]
  unigrams = [v for v in feature_names if len(v.split(' ')) == 1]
  bigrams = [v for v in feature_names if len(v.split(' ')) == 2]
  print("# '{}':".format(Classe))
  print("  . Most correlated unigrams:\n. {}".format('\n. '.join(unigrams[-N:])))
  print("  . Most correlated bigrams:\n. {}".format('\n. '.join(bigrams[-N:])))




X_train, X_test, y_train, y_test = train_test_split(df['corpus'], df['classe'], random_state = 0)
count_vect = CountVectorizer()
X_train_counts = count_vect.fit_transform(X_train)
tfidf_transformer = TfidfTransformer()
X_train_tfidf = tfidf_transformer.fit_transform(X_train_counts)
clf = MultinomialNB().fit(X_train_tfidf, y_train)


#print(clf.predict(count_vect.transform(["Hypersensibilité à la substance active ou à lun des excipients mentionnés à la rubrique 6.1. Voir les rubriques 4.4 et 4.8."])))

from sklearn.metrics import accuracy_score, recall_score, precision_score, f1_score


import pandas as pd
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score

# Prédire les classes pour l'ensemble de test
X_test_counts = count_vect.transform(X_test)
X_test_tfidf = tfidf_transformer.transform(X_test_counts)
predicted_labels = clf.predict(X_test_tfidf)

# Liste des classes uniques dans y_test
unique_classes = df['classe'].unique()

# Créez un dictionnaire pour stocker les métriques par classe
metrics_by_class = {}

for class_name in unique_classes:
    # Filtrer les prédictions et les vraies étiquettes pour la classe actuelle
    y_true_class = (y_test == class_name)
    y_pred_class = (predicted_labels == class_name)
    
    # Calculer les métriques pour la classe actuelle
    accuracy = accuracy_score(y_true_class, y_pred_class)
    precision = precision_score(y_true_class, y_pred_class)
    recall = recall_score(y_true_class, y_pred_class)
    f1 = f1_score(y_true_class, y_pred_class)
    
    # Stocker les métriques dans le dictionnaire
    metrics_by_class[class_name] = {
        'Accuracy': accuracy,
        'Precision': precision,
        'Recall': recall,
        'F1-Score': f1
    }

# Créer un DataFrame à partir du dictionnaire
metrics_df = pd.DataFrame(metrics_by_class).T
metrics_df.index.name = 'Class'  # Nommez l'index du DataFrame

# Afficher le DataFrame
print(metrics_df)
