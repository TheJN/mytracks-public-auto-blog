# 🚗 Web App - Générateur d'Articles Auto

Interface web moderne pour la génération automatique d'articles sur les rassemblements de voitures anciennes.

## 🚀 Lancement rapide

### **Local**
```bash
# Installation
pip install -r requirements_streamlit.txt

# Lancement
streamlit run streamlit_app.py
```

### **Cloud (Streamlit Cloud)**
1. Fork ce repository sur GitHub
2. Connectez-vous sur [share.streamlit.io](https://share.streamlit.io)
3. Déployez en un clic !

## 🎯 Fonctionnalités

### **Interface intuitive**
- 🔧 **Configuration simple** : Sidebar avec tous les paramètres
- 📅 **Sélecteur de week-end** : Les 6 prochains week-ends disponibles
- 🔍 **Recherche Google native** : Données en temps réel
- ⚙️ **Paramètres avancés** : Workers, mode safe, etc.

### **Génération intelligente**
- ⚡ **Traitement parallèle** : Jusqu'à 5 workers simultanés
- 🛡️ **Gestion des quotas** : Retry automatique et mode safe
- 📊 **Progrès en temps réel** : Barre de progression et logs
- 🎯 **Gestion d'erreurs** : Messages clairs et solutions

### **Résultats professionnels**
- 📄 **Prévisualisation** : Rendu Markdown en temps réel
- 📋 **Copy-paste facile** : Zone de texte sélectionnable
- 📥 **Export multiple** : .md et .json avec métadonnées
- 📊 **Statistiques détaillées** : Performance et diagnostics

## 🔧 Configuration

### **Clé API Gemini**
1. Obtenez votre clé sur [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Collez-la dans la sidebar (🔑 Clé API Gemini)
3. La clé est stockée temporairement dans la session

### **Paramètres recommandés**

#### **Tier gratuit (10 req/min)**
- Workers : 1
- Mode safe : ✅ Activé
- Durée : ~13 minutes

#### **Plan payant**
- Workers : 3-5
- Mode safe : ❌ Désactivé
- Durée : ~2-3 minutes

## 🎨 Interface

### **Sidebar - Configuration**
```
🔧 Configuration
🔑 Clé API Gemini : [Input masqué]
📅 Week-end ciblé : [Dropdown]
🔍 Recherche Google : [Checkbox]
📝 Format WordPress : [Checkbox]

⚙️ Paramètres avancés
⚡ Nombre de workers : [Slider 1-5]
🛡️ Mode safe : [Checkbox]
```

### **Main - Génération**
```
🚗 Générateur d'Articles Automatique
📅 Week-end prochain (23/12 - 24/12)
🔍 Recherche Google : ✅ Activée
⚡ Workers : 1 | 🛡️ Mode safe : ✅

[🚀 Générer l'article]

📊 Progression : ████████ 8/13 (62%)
⚡ Traitement : Île-de-France...

[Logs temps réel]
✅ Bretagne (2.3s)
⏳ Quota dépassé - attente 67s
✅ Centre-Val de Loire (1.8s)
```

### **Résultats - Tabs**
```
[📄 Article] [📝 WordPress] [📊 Statistiques] [⬇️ Export]

Tab Article:
- Prévisualisation avec rendu Markdown
- Zone de texte pour copy-paste

Tab WordPress (si activé):
- Code WordPress Gutenberg blocks
- Instructions d'utilisation WordPress
- Zone de copy-paste optimisée

Tab Statistiques:
- Métriques de performance
- Configuration utilisée
- Conseils d'optimisation

Tab Export:
- Téléchargement .md/.html selon format
- Export .json avec métadonnées
- Instructions spécifiques au format
```

## 🛡️ Sécurité

### **Gestion des clés API**
- ✅ Stockage en session (pas de persistance)
- ✅ Input masqué (type="password")
- ✅ Pas de logs de la clé API
- ✅ Reset automatique à la fermeture

### **Gestion des erreurs**
- ✅ Validation de la clé API
- ✅ Retry automatique (429, 5xx)
- ✅ Messages d'erreur contextuels
- ✅ Fallback gracieux

## 📱 Responsive Design

### **Desktop**
- Layout large avec sidebar
- 4 colonnes pour les métriques
- Tabs horizontaux

### **Mobile**
- Sidebar collapsible
- Colonnes adaptatives
- Interface tactile optimisée

## 🚀 Déploiement

### **Streamlit Cloud (Gratuit)**
1. **GitHub** : Push le code sur GitHub
2. **Connect** : Connectez votre compte sur share.streamlit.io
3. **Deploy** : Sélectionnez le repository et `streamlit_app.py`
4. **Secrets** : Ajoutez `GEMINI_API_KEY` dans les secrets (optionnel)

### **Autres plateformes**
- **Heroku** : Avec `Procfile`
- **Railway** : Détection automatique
- **Render** : Build avec requirements_streamlit.txt

## 🔄 Workflow utilisateur

### **1. Configuration (30s)**
```
Sidebar → Clé API → Week-end → Options
```

### **2. Génération (2-13min)**
```
Clic bouton → Progrès temps réel → Résultats
```

### **3. Export (10s)**
```
Copy-paste OU Téléchargement → Article prêt !
```

## 💡 Conseils d'utilisation

### **Performance optimale**
- Mode safe pour le tier gratuit
- 3-5 workers pour les comptes payants
- Recherche Google pour plus de précision

### **Gestion des quotas**
- Surveillez les métriques d'erreurs
- Activez le mode safe si nécessaire
- Attendez entre les générations

### **Export professionnel**
- Utilisez les métadonnées JSON pour l'archivage
- Copy-paste direct pour publication rapide
- Vérifiez les statistiques avant export

## 🆚 Comparaison CLI vs Web App

| Fonctionnalité | CLI | Web App |
|---|---|---|
| Installation | pip + .env | URL directe |
| Configuration | Fichier .env | Interface graphique |
| Feedback | Texte terminal | Barres de progression |
| Résultats | Fichier .md | Preview + Export |
| Partage | Fichier local | URL partageable |
| Mobile | ❌ | ✅ |
| Débutants | ⚠️ Technique | ✅ Intuitif |

## 🎉 Avantages de la Web App

1. **Accessibilité** : Aucune installation requise
2. **Simplicité** : Interface point-and-click
3. **Feedback** : Progrès visuel en temps réel
4. **Partage** : URL publique partageable
5. **Mobile** : Utilisable sur smartphone/tablette
6. **Export** : Multiple formats et métadonnées
7. **Sécurité** : Gestion sécurisée des API keys

## 📝 **Format WordPress**

Nouvelle fonctionnalité pour une intégration parfaite avec WordPress !

### **Format de sortie WordPress :**
```html
<!-- wp:heading {"className":""} -->
<h2 class="wp-block-heading">Rassemblement voiture ancienne ce week end : Provence-Alpes-Côte d'Azur</h2>
<!-- /wp:heading -->

<!-- wp:heading {"level":3} -->
<h3 class="wp-block-heading"><strong>Saillans (Drôme 26)</strong></h3>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Un grand <strong>rassemblement</strong> organisé par MT Classic Car...</p>
<!-- /wp:paragraph -->
```

### **Comment utiliser :**
1. ✅ **Activez** "📝 Format WordPress" dans la sidebar
2. 🚀 **Générez** l'article normalement
3. 📝 **Allez** dans l'onglet "WordPress"
4. 📋 **Copiez** tout le contenu
5. 🔧 **Dans WordPress** : Mode éditeur → Code → Coller → Visuel
6. 🎉 **Publiez** !

### **Avantages :**
- ✅ **Copy-paste direct** : Bouton de copie automatique + zone de texte
- ✅ **Format natif** : Gutenberg blocks WordPress
- ✅ **Format propre** : Seulement H2 (régions), H3 (villes) et P (descriptions)
- ✅ **Pas d'intro** : Contenu prêt à insérer directement dans un article existant
- ✅ **Export HTML** : Fichier .html téléchargeable

La web app transforme un outil technique en solution accessible à tous ! 🚗✨ 