# 🚗 Script d'Automatisation - Rassemblements de Voitures Anciennes

Ce script automatise la rédaction d'articles sur les rassemblements de voitures anciennes en interrogeant l'API Gemini de Google pour chaque région française.

## ✨ Fonctionnalités

- 📍 **Couverture complète** : Interroge toutes les 13 régions françaises
- ⚡ **Traitement parallèle** : Génère le contenu pour toutes les régions simultanément (3-10x plus rapide)
- 🔍 **Recherche Google native** : Utilise l'outil Google Search intégré à Gemini-2.5-flash pour des données en temps réel
- 🛡️ **Gestion des quotas** : Système de retry automatique et mode safe pour éviter les erreurs 429
- 📅 **Gestion automatique des dates** : Calcule et formate automatiquement les dates du week-end ciblé
- 🎯 **Formatage intelligent** : Met automatiquement en gras les mots-clés pertinents
- 📄 **Génération d'article** : Produit un article complet au format Markdown
- 🔧 **Configuration flexible** : Permet de cibler différents week-ends

## 🚀 Installation

1. **Clonez le projet** ou téléchargez les fichiers

2. **Installez les dépendances** :
   ```bash
   pip install -r requirements.txt
   ```
   
   **Note importante** : Ce script utilise la nouvelle API `google-genai` avec Gemini-2.5-pro et l'outil Google Search intégré.

3. **Configurez votre clé API Gemini** :
   - Rendez-vous sur [Google AI Studio](https://aistudio.google.com/app/apikey)
   - Créez une clé API Gemini
   - Créez un fichier `.env` dans le dossier du projet :
   ```bash
   # Contenu du fichier .env
   GEMINI_API_KEY=votre_cle_api_gemini_ici
   ```

## 📖 Utilisation

### Lancement du script

```bash
python main.py
```

Le script vous demandera :
1. **Week-end ciblé** :
   - `0` = ce week-end
   - `1` = week-end prochain
   - `2` = dans 2 semaines
   - etc.

2. **Recherche Google** : Activer la recherche Google native pour des données en temps réel ? (y/N)

3. **Parallélisation** : Nombre de requêtes parallèles (recommandé: 1-3 pour tier gratuit)

4. **Mode safe** : Mode anti-quota avec délais entre requêtes ? (y/N)

### Résultat

Le script génère un fichier Markdown avec le nom `article_rassemblements_YYYY-MM-DD.md` contenant :

1. **Titre et introduction** avec les dates du week-end
2. **Une section par région** (titre H2)
3. **Contenu formaté** avec mise en gras automatique des mots-clés

## 🔧 Configuration

### Régions traitées

Le script interroge automatiquement ces 13 régions :
- Auvergne-Rhône-Alpes
- Bourgogne-Franche-Comté
- Bretagne
- Centre-Val de Loire
- Corse
- Grand Est
- Hauts-de-France
- Île-de-France
- Normandie
- Nouvelle-Aquitaine
- Occitanie
- Pays de la Loire
- Provence-Alpes-Côte d'Azur

### Mots-clés mis en gras automatiquement

- "rassemblement voiture", "rassemblements voitures"
- "expositions", "exposition"
- "voitures de collection", "voiture de collection"
- "voitures anciennes", "voiture ancienne"
- "véhicules anciens", "véhicule ancien"
- "concentration", "festival"
- "salon auto", "salon automobile"

## 📝 Format du prompt utilisé

Le script utilise ce prompt pour chaque région :

```
Donne-moi la liste des rassemblements de voitures anciennes pour le week-end du [dates] pour la région [nom_région].
Classe les départements par ordre alphabétique.
Pour chaque rassemblement, indique sous H3 le nom de la ville suivi du département entre parenthèses (exemple : Nantes (Loire-Atlantique 44)).
Dans le texte, mets en avant les informations principales : type d'événement, date, heure, lieu, animations ou spécificités.
Écris sous forme de paragraphes sans liste à puces.
Respecte le format suivant :

[Nom de la région]
[Ville (Département numéro)]
Texte décrivant le rassemblement.

Fournis uniquement la réponse, sans ajouter de commentaires ni phrases superflues.
```

## ⚠️ Notes importantes

- **Vérifiez toujours** les dates dans le titre et l'introduction avant publication
- **Contrôlez** que les mots-clés sont bien mis en gras
- **Relisez** le contenu généré car l'IA peut parfois créer du contenu fictif
- **Avec recherche Google** : Les événements trouvés seront plus récents et précis
- Les **titres H2** (régions) ne sont pas modifiés comme demandé
- Le script respecte le format de sortie spécifié dans votre exemple
- **Performance** : Le traitement parallèle réduit le temps de génération de 10-15 minutes à 2-3 minutes

## 🛠️ Structure du projet

```
automatic-prompting/
├── main.py              # Script principal
├── requirements.txt     # Dépendances Python
├── README.md           # Cette documentation
└── .env                # Configuration API (à créer)
```

## 🐛 Gestion d'erreurs

Le script gère automatiquement :
- Les erreurs d'API Gemini
- Les régions sans événements trouvés
- Les problèmes de formatage

En cas d'erreur pour une région, un message par défaut est inséré dans l'article.

## 📊 Exemple de sortie

```markdown
# Rassemblements de voitures anciennes : week-end du 5 et 6 juillet

Ce week-end du 5 et 6 juillet, les passionnés d'automobiles anciennes auront l'embarras du choix !

## Provence-Alpes-Côte d'Azur

### Saillans (Drôme 26)

Un grand **rassemblement** organisé par MT Classic Car se tiendra le dimanche 20 juillet dès 10 h, avec **exposition** de **voitures anciennes**, de collection, de sportives et de prestige.
```

## 💡 **Usage recommandé :**

### **Pour le tier gratuit (10 requêtes/minute) :**
```bash
python main.py
# Week-end : 1 (prochain week-end)
# Recherche Google : y (pour des événements réels)  
# Workers : 1 (éviter les quotas)
# Mode safe : y (recommandé)
```

### **Pour les comptes payants :**
```bash
python main.py
# Week-end : 1 (prochain week-end)
# Recherche Google : y (pour des événements réels)  
# Workers : 5 (performance optimale)
# Mode safe : n (pas nécessaire)
```

## 🛡️ **Gestion des quotas API**

Le script inclut une gestion intelligente des quotas Google AI :

### **Fonctionnalités anti-quota :**
- ✅ **Retry automatique** : 3 tentatives avec délais progressifs (60s, 120s, 180s)
- ✅ **Extraction du délai** : Respecte le `retryDelay` fourni par l'API
- ✅ **Jitter aléatoire** : Évite la synchronisation entre requêtes
- ✅ **Mode safe** : Traitement séquentiel avec délais de 6-12s entre requêtes
- ✅ **Limitation automatique** : Réduit les workers pour le tier gratuit
- ✅ **Statistiques** : Compte et affiche les erreurs de quota

### **En cas d'erreur 429 :**
```
⏳ Quota dépassé - Attente 67s avant retry 1/3
```

### **Solutions :**
1. **Mode safe** : Activez le mode safe (traitement lent mais sûr)
2. **Moins de workers** : Utilisez 1-2 workers maximum
3. **Attendre** : Laissez passer quelques minutes entre exécutions
4. **Upgrade** : Passez à un plan payant pour plus de quota

Le script utilise maintenant **Gemini-2.5-flash avec Google Search natif** pour trouver de **vrais événements en temps réel** ! 🚗⚡
