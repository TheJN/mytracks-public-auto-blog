# Algo de recommandation


## ✅ **Résumé général**

L’équipe discute en profondeur de la conception d’un **algorithme de recommandation de véhicules d’occasion**, visant à combiner :

1. **Filtres techniques bruts** (prix, carburant, boîte, nombre de places…).
2. **Critères “interprétables”** (autonomie, confort, esthétique, écologie…) qui ne sont pas strictement présents dans la base de données mais peuvent être dérivés ou inférés.
3. **Scoring final réalisé par un LLM** (vu comme un vendeur automobile expert), qui prend en compte le profil utilisateur + une shortlist de véhicules (20–30 max).

Le tout doit permettre de **fournir une recommandation personnalisée même avec peu d'infos précises** de la part de l'utilisateur.

---

## 🧩 **Points importants évoqués**

| Thème | Idée clé |
| --- | --- |
| **1. Étapes de filtrage** | Filtrage en 2-3 temps :– Filtres techniques stricts (budget, transmission, dispo…)– Interprétation douce (autonomie, confort…)– Scoring LLM final |
| **2. Filtres “bruts” vs “interprétables”** | Les filtres bruts sont des contraintes strictes (prix, boîte auto), les critères interprétables pondèrent les résultats (ex : confort, look, fiabilité). |
| **3. Importance du LLM** | Vu comme un **vendeur automobile expert**, qui reçoit un contexte riche et classe les véhicules (jusqu'à 30) selon le profil utilisateur. |
| **4. Risques du sur-filtrage** | Trop filtrer trop tôt peut tuer la diversité. Mieux vaut **ordonner que filtrer** quand il y a de la masse. |
| **5. Stratégie de scoring** | Pondération par critères (ex : 40% dispo, 20% confort, etc.). Possibilité d’avoir un score final combiné (algo + LLM). |
| **6. Vision long terme** | Enrichir la base avec des critères calculés : confort, éco, look, via sourcing externe (Fiches Auto, forums) ou feedback utilisateurs. |
| **7. Robustesse de l’algo** | L’algo doit être **modulable**, **résilient au manque d’input**, et capable de produire un top 5 même avec très peu d’infos. |
| **8. Ciblage de l'utilisateur** | L’utilisateur cible est un **non expert**, donc l’interface et l’intelligence de l’algo doivent le “porter” tout au long du process. |

---

## ⚙️ **Schéma fonctionnel de l’algorithme**

```

[1] Filtres bruts (hard filter)
    - Prix, boîte, nombre de portes, etc.
    - Objectif : ramener à une shortlist raisonnable (~100-500 véhicules)
↓
[2] Disponibilité réelle
    - Supprimer les véhicules rares/non visibles
↓
[3] Enrichissement + Scoring interne (math interprétable)
    - Écologie, confort, autonomie, popularité, fiabilité
    - Pondération dynamique selon profil utilisateur
↓
[4] Shortlist finale (~30 véhicules max)
↓
[5] Recommandation LLM (rôle de vendeur expert)
    - Classement personnalisé selon le profil complet
    - Capacité à donner une justification
↓
[6] Résultats visibles à l'utilisateur
    - Top 5–10 avec un bouton “Voir plus”

```

---

## 🛠️ **Features discutées ou envisagées**

| Feature | Description | Utilité |
| --- | --- | --- |
| **Filtrage dynamique** | Évolue selon les infos fournies. Ne filtre pas à l’extrême si les données sont faibles. | Évite l'effet "zéro résultat" |
| **Pondération par critères** | Chaque critère (éco, confort, autonomie) a un poids défini par l'utilisateur ou par défaut. | Flexibilité dans la recommandation |
| **Scoring mathématique interne** | Donne une note à chaque véhicule selon les critères interprétables connus. | Ordonne les résultats avant le LLM |
| **Enrichissement des données** | Requêtes API / scraping (FichesAuto, avis forums) pour estimer confort, look, fiabilité, etc. | Rendre les critères subjectifs exploitables |
| **LLM expert** | Classe les véhicules en se mettant dans la peau d’un vendeur auto expérimenté. | Humanise la recommandation |
| **Historique et feedback user** | À terme, possibilité de remonter les véhicules aimés pour profils similaires. | Apprentissage continu |
| **Explication du score à l’utilisateur** | “Cette voiture a été recommandée car elle répond à vos critères de confort et autonomie.” | Gagne en transparence et pédagogie |

---

## 📌 Prochaines actions suggérées

1. **Formaliser les règles de scoring interne** (interprétables) → pondérations, seuils, valeurs par défaut.
2. **Définir la limite max de véhicules avant LLM** (ex : 20–30).
3. **Préparer des jeux de tests** avec divers profils utilisateurs (beaucoup vs peu d’info).
4. **Expérimenter les prompts LLM sur des shortlist de véhicules** pour affiner la formulation et la qualité du classement.
5. **Identifier les sources fiables** pour enrichir la base de données subjectives (forums, FichesAuto…).