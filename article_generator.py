#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module de génération d'articles sur les rassemblements de voitures anciennes
Adapté pour l'utilisation avec Streamlit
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

class ArticleAutomator:
    def __init__(self, api_key: str = None):
        """Initialise l'automatiseur d'articles"""
        if api_key:
            self.api_key = api_key
        else:
            load_dotenv()
            self.api_key = os.getenv('GEMINI_API_KEY')
        
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY non trouvée dans les variables d'environnement ou non fournie")
        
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
    
    def convert_to_wordpress_format(self, markdown_content: str) -> str:
        """Convertit le contenu Markdown en format WordPress Gutenberg blocks"""
        lines = markdown_content.split('\n')
        wordpress_content = []
        skip_next_region_name = False
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Titre de région (H2) - convertir en heading WordPress
            if line.startswith('## '):
                region_title = line[3:]  # Enlever "## "
                wp_block = f"""<!-- wp:heading {{"className":""}} -->
<h2 class="wp-block-heading">Rassemblement voiture ancienne ce week end : {region_title}</h2>
<!-- /wp:heading -->"""
                wordpress_content.append(wp_block)
                wordpress_content.append('')
                skip_next_region_name = True  # Ignorer la prochaine ligne si c'est juste le nom de la région
                continue
            
            # Ignorer les lignes qui répètent juste le nom de la région après un H2
            if skip_next_region_name and not line.startswith('#') and line in [region.strip() for region in self.regions]:
                skip_next_region_name = False
                continue
            
            skip_next_region_name = False
            
            # Titre de ville (H3) - convertir en heading H3 WordPress
            if line.startswith('### '):
                city_title = line[4:]  # Enlever "### "
                # Vérifier si le titre contient déjà du gras
                if '**' in city_title:
                    # Convertir les ** en <strong>
                    city_title_html = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', city_title)
                else:
                    # Mettre tout le titre en gras
                    city_title_html = f"<strong>{city_title}</strong>"
                
                wp_block = f"""<!-- wp:heading {{"level":3}} -->
<h3 class="wp-block-heading">{city_title_html}</h3>
<!-- /wp:heading -->"""
                wordpress_content.append(wp_block)
                wordpress_content.append('')
                continue
            
            # Contenu normal - convertir les ** en <strong>
            if line and not line.startswith('#'):
                # Convertir **texte** en <strong>texte</strong>
                html_line = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', line)
                
                wp_block = f"""<!-- wp:paragraph -->
<p>{html_line}</p>
<!-- /wp:paragraph -->"""
                wordpress_content.append(wp_block)
                wordpress_content.append('')
        
        return '\n'.join(wordpress_content)
    
    def generate_wordpress_intro(self, weekend_dates: str) -> str:
        """Génère une intro vide pour WordPress (seulement les régions)"""
        return ""

    def generate_article_intro(self, weekend_dates: str) -> str:
        """Génère l'introduction de l'article"""
        intro = f"""# Rassemblements de voitures anciennes : week-end du {weekend_dates}

Ce week-end du {weekend_dates}, les passionnés d'automobiles anciennes auront l'embarras du choix ! 
Découvrez notre sélection d'**expositions** et de **rassemblements de voitures** de collection organisés 
dans toute la France. Que vous soyez collectionneur chevronné ou simple amateur de belles mécaniques, 
ces événements vous promettent de belles rencontres autour de **voitures anciennes** d'exception.

"""
        return intro 