#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script d'automatisation pour la rédaction d'articles sur les rassemblements de voitures anciennes
Utilise l'API Gemini de Google pour générer du contenu région par région
"""

import os
import re
import time
import random
from datetime import datetime, timedelta
from typing import List, Dict
import concurrent.futures
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

class ArticleAutomator:
    def __init__(self):
        """Initialise l'automatiseur d'articles"""
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY non trouvée dans les variables d'environnement")
        
        self.client = genai.Client(api_key=self.api_key)
        self.model = "gemini-2.5-flash"
        
        # Liste des régions françaises
        self.regions = [
            "Auvergne-Rhône-Alpes",
            "Bourgogne-Franche-Comté", 
            "Bretagne",
            "Centre-Val de Loire",
            "Corse",
            "Grand Est",
            "Hauts-de-France",
            "Île-de-France",
            "Normandie",
            "Nouvelle-Aquitaine",
            "Occitanie",
            "Pays de la Loire",
            "Provence-Alpes-Côte d'Azur"
        ]
        
        # Mots-clés à mettre en gras
        self.keywords_to_bold = [
            "rassemblement voiture", "rassemblements voitures", "rassemblement de voitures",
            "expositions", "exposition",
            "voitures de collection", "voiture de collection",
            "voitures anciennes", "voiture ancienne",
            "véhicules anciens", "véhicule ancien",
            "concentration", "festival", "salon auto", "salon automobile"
        ]

    def get_next_weekend_dates(self, weeks_ahead: int = 0) -> tuple:
        """Calcule les dates du prochain week-end (ou de celui dans X semaines)"""
        today = datetime.now()
        days_until_saturday = (5 - today.weekday()) % 7
        if days_until_saturday == 0 and today.weekday() == 5:  # Si c'est déjà samedi
            days_until_saturday = 0
        elif days_until_saturday == 0:  # Si c'est dimanche
            days_until_saturday = 6
            
        next_saturday = today + timedelta(days=days_until_saturday + (weeks_ahead * 7))
        next_sunday = next_saturday + timedelta(days=1)
        
        return next_saturday, next_sunday

    def format_dates_for_prompt(self, saturday: datetime, sunday: datetime) -> str:
        """Formate les dates pour le prompt"""
        months = {
            1: "janvier", 2: "février", 3: "mars", 4: "avril",
            5: "mai", 6: "juin", 7: "juillet", 8: "août",
            9: "septembre", 10: "octobre", 11: "novembre", 12: "décembre"
        }
        
        if saturday.month == sunday.month:
            return f"{saturday.day} et {sunday.day} {months[saturday.month]}"
        else:
            return f"{saturday.day} {months[saturday.month]} et {sunday.day} {months[sunday.month]}"

    def create_prompt(self, region: str, weekend_dates: str) -> str:
        """Crée le prompt pour une région donnée"""
        prompt = f"""Donne-moi la liste des rassemblements de voitures anciennes pour le week-end du {weekend_dates} pour la région {region}.
Classe les départements par ordre alphabétique.
Pour chaque rassemblement, indique sous H3 le nom de la ville suivi du département entre parenthèses (exemple : Nantes (Loire-Atlantique 44)).
Dans le texte, mets en avant les informations principales : type d'événement, date, heure, lieu, animations ou spécificités.
Écris sous forme de paragraphes sans liste à puces.
Respecte le format suivant :

{region}
[Ville (Département numéro)]
Texte décrivant le rassemblement.

Fournis uniquement la réponse, sans ajouter de commentaires ni phrases superflues."""
        
        return prompt

    def query_gemini(self, prompt: str, use_search: bool = False, max_retries: int = 3) -> str:
        """Interroge l'API Gemini avec retry automatique en cas de quota dépassé"""
        for attempt in range(max_retries + 1):
            try:
                contents = [
                    types.Content(
                        role="user",
                        parts=[types.Part.from_text(text=prompt)],
                    ),
                ]
                
                # Configuration avec ou sans outils de recherche
                if use_search:
                    tools = [types.Tool(googleSearch=types.GoogleSearch())]
                    generate_config = types.GenerateContentConfig(
                        thinking_config=types.ThinkingConfig(thinking_budget=-1),
                        tools=tools,
                        response_mime_type="text/plain",
                    )
                else:
                    generate_config = types.GenerateContentConfig(
                        thinking_config=types.ThinkingConfig(thinking_budget=-1),
                        response_mime_type="text/plain",
                    )
                
                # Générer le contenu en streaming et collecter la réponse
                response_text = ""
                for chunk in self.client.models.generate_content_stream(
                    model=self.model,
                    contents=contents,
                    config=generate_config,
                ):
                    if chunk.text:
                        response_text += chunk.text
                
                return response_text
                
            except Exception as e:
                error_str = str(e)
                
                # Gérer spécifiquement l'erreur 429 (quota dépassé)
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                    if attempt < max_retries:
                        # Extraire le délai de retry si disponible
                        retry_delay = self._extract_retry_delay(error_str)
                        if retry_delay is None:
                            # Délai progressif : 60s, 120s, 180s
                            retry_delay = 60 * (attempt + 1)
                        
                        # Ajouter un petit délai aléatoire pour éviter la synchronisation
                        jitter = random.uniform(0, 10)
                        total_delay = retry_delay + jitter
                        
                        print(f"⏳ Quota dépassé - Attente {int(total_delay)}s avant retry {attempt + 1}/{max_retries}")
                        time.sleep(total_delay)
                        continue
                    else:
                        print(f"❌ Quota épuisé après {max_retries} tentatives")
                        return ""
                
                # Autres erreurs temporaires (500, 502, 503)
                elif any(code in error_str for code in ["500", "502", "503", "INTERNAL", "UNAVAILABLE"]):
                    if attempt < max_retries:
                        delay = min(2 ** attempt, 30) + random.uniform(0, 5)  # Backoff exponentiel
                        print(f"⏳ Erreur temporaire - Retry dans {int(delay)}s (tentative {attempt + 1}/{max_retries})")
                        time.sleep(delay)
                        continue
                
                # Autres erreurs non récupérables
                print(f"❌ Erreur lors de l'appel à l'API Gemini : {e}")
                return ""
        
        return ""

    def _extract_retry_delay(self, error_str: str) -> int:
        """Extrait le délai de retry de l'erreur si disponible"""
        try:
            import json
            # Chercher retryDelay dans l'erreur
            if "'retryDelay': '" in error_str:
                start = error_str.find("'retryDelay': '") + len("'retryDelay': '")
                end = error_str.find("'", start)
                delay_str = error_str[start:end]
                if delay_str.endswith('s'):
                    return int(delay_str[:-1])
            return None
        except:
            return None

    def process_region_parallel(self, region: str, weekend_dates: str, use_search: bool = False, safe_mode: bool = False) -> tuple:
        """Traite une région de manière asynchrone"""
        try:
            # En mode safe, ajouter un délai avant chaque requête
            if safe_mode:
                delay = random.uniform(6, 12)  # 6-12 secondes pour rester sous 10/minute
                print(f"🛡️  Délai sécurisé de {int(delay)}s pour {region}")
                time.sleep(delay)
            
            base_prompt = self.create_prompt(region, weekend_dates)
            
            if use_search:
                # Avec recherche Google, on améliore le prompt
                search_prompt = f"""Recherche d'abord sur Google les rassemblements de voitures anciennes prévus pour le week-end du {weekend_dates} dans la région {region}.

Ensuite, {base_prompt}

Si tu trouves des événements récents via la recherche, utilise-les en priorité. Sinon, génère des événements plausibles."""
                content = self.query_gemini(search_prompt, use_search=True)
            else:
                content = self.query_gemini(base_prompt, use_search=False)
            
            if content:
                formatted_content = self.apply_bold_formatting(content)
                return region, formatted_content, True
            else:
                return region, "", False
                
        except Exception as e:
            print(f"⚠️ Erreur pour la région {region}: {e}")
            return region, "", False

    def apply_bold_formatting(self, text: str) -> str:
        """Applique la mise en gras aux mots-clés spécifiés"""
        for keyword in self.keywords_to_bold:
            # Recherche insensible à la casse
            pattern = re.compile(re.escape(keyword), re.IGNORECASE)
            text = pattern.sub(f"**{keyword}**", text)
        
        return text

    def generate_article_intro(self, weekend_dates: str) -> str:
        """Génère l'introduction de l'article"""
        intro = f"""# Rassemblements de voitures anciennes : week-end du {weekend_dates}

Ce week-end du {weekend_dates}, les passionnés d'automobiles anciennes auront l'embarras du choix ! 
Découvrez notre sélection d'**expositions** et de **rassemblements de voitures** de collection organisés 
dans toute la France. Que vous soyez collectionneur chevronné ou simple amateur de belles mécaniques, 
ces événements vous promettent de belles rencontres autour de **voitures anciennes** d'exception.

"""
        return intro

    def generate_full_article(self, weeks_ahead: int = 0, use_search: bool = False, max_workers: int = 5, safe_mode: bool = False) -> str:
        """Génère l'article complet pour toutes les régions en parallèle"""
        print("🚗 Démarrage de la génération de l'article...")
        
        # Calculer les dates du week-end
        saturday, sunday = self.get_next_weekend_dates(weeks_ahead)
        weekend_dates = self.format_dates_for_prompt(saturday, sunday)
        
        print(f"📅 Week-end ciblé : {weekend_dates}")
        if use_search:
            print("🔍 Mode recherche web activé")
        
        # Ajuster le nombre de workers pour éviter les quotas
        if max_workers > 3:
            print("💡 Conseil : Avec le tier gratuit, max 3 workers recommandés pour éviter les quotas")
            max_workers = min(max_workers, 3)
        
        # Générer l'introduction
        article = self.generate_article_intro(weekend_dates)
        
        # Traitement parallèle des régions
        print(f"⚡ Traitement parallèle de {len(self.regions)} régions (max {max_workers} workers)...")
        print("📊 Quota tier gratuit : 10 requêtes/minute")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Soumettre tous les jobs
            future_to_region = {
                executor.submit(self.process_region_parallel, region, weekend_dates, use_search, safe_mode): region 
                for region in self.regions
            }
            
            # Collecter les résultats
            results = {}
            completed = 0
            quota_errors = 0
            
            for future in concurrent.futures.as_completed(future_to_region):
                region_name = future_to_region[future]
                try:
                    region, content, success = future.result()
                    results[region] = (content, success)
                    completed += 1
                    
                    if success:
                        status = "✅"
                    else:
                        status = "⚠️"
                        if "quota" in str(content).lower():
                            quota_errors += 1
                    
                    print(f"{status} [{completed}/{len(self.regions)}] {region}")
                    
                except Exception as e:
                    error_str = str(e)
                    if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                        quota_errors += 1
                    print(f"❌ [{completed+1}/{len(self.regions)}] {region_name} - Erreur: {e}")
                    results[region_name] = ("", False)
                    completed += 1
            
            # Afficher un résumé des erreurs de quota
            if quota_errors > 0:
                print(f"\n⚠️  {quota_errors} erreurs de quota détectées")
                print("💡 Conseils pour éviter les quotas :")
                print("   - Réduire le nombre de workers (1-2 max)")
                print("   - Attendre quelques minutes entre les exécutions")
                print("   - Considérer un upgrade vers un plan payant")
        
        # Assembler l'article dans l'ordre des régions
        print("\n📝 Assemblage de l'article...")
        for region in self.regions:
            content, success = results.get(region, ("", False))
            
            # Ajouter le titre de région (H2)
            article += f"\n## {region}\n\n"
            
            if success and content:
                article += content + "\n\n"
            else:
                article += f"Aucun **rassemblement de voitures anciennes** trouvé pour cette région ce week-end.\n\n"
        
        print("🎉 Génération de l'article terminée !")
        return article

    def save_article(self, article: str, filename: str = None) -> str:
        """Sauvegarde l'article dans un fichier"""
        if not filename:
            saturday, sunday = self.get_next_weekend_dates()
            date_str = saturday.strftime("%Y-%m-%d")
            filename = f"article_rassemblements_{date_str}.md"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(article)
        
        print(f"📄 Article sauvegardé dans {filename}")
        return filename


def main():
    """Fonction principale"""
    try:
        # Créer l'instance de l'automatiseur
        automator = ArticleAutomator()
        
        # Demander à l'utilisateur pour quel week-end générer l'article
        print("=== Générateur d'articles - Rassemblements de voitures anciennes ===")
        print("0 = ce week-end")
        print("1 = week-end prochain") 
        print("2 = dans 2 semaines")
        print("etc.")
        
        try:
            weeks_ahead = int(input("Pour quel week-end (nombre de semaines) ? [0] : ") or "0")
        except ValueError:
            weeks_ahead = 0
        
        # Demander si on active la recherche web
        search_choice = input("Activer la recherche web pour des données plus récentes ? [y/N] : ").lower()
        use_search = search_choice in ['y', 'yes', 'o', 'oui']
        
        # Demander le nombre de workers parallèles
        try:
            max_workers = int(input("Nombre de requêtes parallèles (recommandé: 1-3 pour tier gratuit) ? [3] : ") or "3")
            max_workers = max(1, min(max_workers, 10))  # Limiter entre 1 et 10
        except ValueError:
            max_workers = 3
        
        # Mode safe pour éviter les quotas
        safe_mode = input("Mode safe anti-quota (délais entre requêtes) ? [y/N] : ").lower()
        use_safe_mode = safe_mode in ['y', 'yes', 'o', 'oui']
        
        if use_safe_mode:
            max_workers = 1  # Forcer séquentiel en mode safe
            print("🛡️  Mode safe activé : traitement séquentiel avec délais")
        
        print(f"\n⚡ Configuration : {max_workers} workers parallèles, recherche web: {'activée' if use_search else 'désactivée'}, mode safe: {'activé' if use_safe_mode else 'désactivé'}")
        
        # Générer l'article complet
        article = automator.generate_full_article(weeks_ahead, use_search, max_workers, use_safe_mode)
        
        # Sauvegarder l'article
        filename = automator.save_article(article)
        
        print(f"\n🎯 Article généré avec succès : {filename}")
        print("\n📋 N'oubliez pas de :")
        print("- Vérifier les dates dans le titre et l'intro")
        print("- Contrôler que les mots-clés sont bien en gras")
        print("- Relire le contenu avant publication")
        if use_search:
            print("- Vérifier l'exactitude des événements trouvés via la recherche web")
        
    except Exception as e:
        print(f"❌ Erreur : {e}")


if __name__ == "__main__":
    main()
