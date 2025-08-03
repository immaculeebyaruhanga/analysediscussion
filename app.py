import pandas as pd
import numpy as np
import re
import regex
import plotly.express as px
from collections import Counter
import nltk
from nltk.tokenize import word_tokenize
from nltk.probability import FreqDist
import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from os import path
from PIL import Image
from matplotlib.gridspec import GridSpec

import emoji as emoji
import stopwords

# Charger le fichier WhatsApp
fichier = r'WhatsApp_L2_CSI.txt'
try:
    df = pd.read_csv(fichier, sep="delimiter", skip_blank_lines=True, encoding="utf-8", header=None, engine='python')
except Exception as e:
    print("Erreur lors du chargement du fichier :", e)

# Extraire la date
def donnee_date(x):
    res = re.search(r'\d{1,2}/\d{1,2}/\d{2,4}', x)
    return res.group() if res else ''

df['Date'] = df[0].apply(lambda x: donnee_date(x))

# Fusionner les lignes sans date
i = 0
while i < len(df):
    if df['Date'][i] == '':
        c = i - 1
        for j in range(i, len(df)):
            if df['Date'][j] != '':
                df.iloc[c, 0] += " " + df.iloc[j, 0]
                break
            else:
                df.iloc[c, 0] += " " + df.iloc[j, 0]
                i = j
        i = j
    else:
        i += 1

df.drop(np.where(df['Date'] == '')[0], inplace=True)
df.index = range(len(df))

# Nettoyer les dates brutes
df.iloc[:, 0] = list(map(lambda x: re.sub("../../..", "", x), df.iloc[:, 0]))

# Extraire le message
def liremessage(x):
    res = re.search(":.*", x)
    return res.group()[1:-1] if res else 'Aucun message'

df['Message'] = list(map(lambda x: liremessage(x), df.iloc[:, 0]))
df = df.drop(columns=[0], axis=1)

# Conversion de la date avec dayfirst=True pour éviter le warning
df['Date'] = pd.to_datetime(df['Date'], errors='coerce', dayfirst=True)

# Extraire jour, mois, année
df['Jour'] = df['Date'].dt.day_name()
df['Mois'] = df['Date'].dt.month_name()
df['Annee'] = df['Date'].dt.year

# Emojis
def creer_emoji(text):
    emoji_list = []
    data = regex.findall(r'\X', text, regex.UNICODE)
    for word in data:
        if emoji.is_emoji(word):
            emoji_list.append(word)
    return emoji_list

df['Emoji'] = df['Message'].apply(creer_emoji)

# Graphique linéaire simple (matplotlib)
data_g = df.groupby("Date")['Message'].count()
plt.figure(figsize=(20, 10))
data_g.plot(kind='line', color='blue')
plt.title("Nombre de messages par date")
plt.xlabel("Date")
plt.ylabel("Nombre de messages")
plt.grid(True)
# plt.show()  # Tu peux activer pour tester

#  Traitement des jours pour graphique polaire
jours_msg = (
    df.set_index("Jour")['Message']
    .groupby(level=0)
    .value_counts()
    .groupby(level=0)
    .sum()
    .reset_index(name='count')
)

# Tri des jours dans l'ordre logique
jours_ordre = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
jours_msg['Jour'] = pd.Categorical(jours_msg['Jour'], categories=jours_ordre, ordered=True)
jours_msg = jours_msg.sort_values('Jour')

# Graphique polaire avec Plotly (corrigé)
fig = px.line_polar(jours_msg, r='count', theta='Jour', line_close=True)
fig.update_traces(fill='toself')
fig.update_layout(polar=dict(radialaxis=dict(visible=True)), showlegend=True)
#fig.show()

Auteur_sms=df['auteur'].value_counts().head(10)
plt.figure(figsize=(12, 8))
Auteur_sms.plot(kind='bar', color='skyblue')
plt.title("Top 10 des auteurs du groupe de L2CSI", fontsize=16)
plt.xlabel("Nombre de message")
plt.ylabel("Auteur")
plt.gca().invert_yaxis()
plt.grid(axis='x', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.show()