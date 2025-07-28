#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web App Streamlit pour la génération automatique d'articles sur les rassemblements de voitures anciennes
"""

import streamlit as st
import time
import re
from datetime import datetime, timedelta
from article_generator import ArticleAutomator
import io
import zipfile
import json
import streamlit.components.v1 as components

# Configuration de la page
st.set_page_config(
    page_title="🚗 Générateur d'Articles - Rassemblements Auto",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS custom pour améliorer l'apparence
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
    }
    .success-box {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    .warning-box {
        background: #fff3cd;
        border: 1px solid #ffeaa7;
        color: #856404;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    .error-box {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
        color: #721c24;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def init_session_state():
    """Initialise les variables de session"""
    if 'generated_article' not in st.session_state:
        st.session_state.generated_article = None
    if 'generation_stats' not in st.session_state:
        st.session_state.generation_stats = None
    if 'is_generating' not in st.session_state:
        st.session_state.is_generating = False
    if 'progress_data' not in st.session_state:
        st.session_state.progress_data = {}

def create_copy_button(text_to_copy: str, button_label: str = "📋 Copier") -> None:
    """Crée un bouton pour copier du texte dans le presse-papier"""
    copy_button_id = f"copy_button_{hash(text_to_copy) % 10000}"
    
    # Échapper le texte pour JavaScript (éviter les problèmes avec les backslashes)
    escaped_text = text_to_copy.replace('\\', '\\\\').replace('`', '\\`').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r')
    
    # JavaScript pour copier dans le presse-papier
    copy_script = f"""
    <script>
    function copyToClipboard_{copy_button_id}() {{
        const textToCopy = "{escaped_text}";
        navigator.clipboard.writeText(textToCopy).then(function() {{
            // Succès
            const button = document.getElementById('copy_btn_{copy_button_id}');
            const originalText = button.innerHTML;
            button.innerHTML = '✅ Copié !';
            button.style.backgroundColor = '#28a745';
            setTimeout(function() {{
                button.innerHTML = originalText;
                button.style.backgroundColor = '#007bff';
            }}, 2000);
        }}, function(err) {{
            // Erreur
            console.error('Erreur de copie: ', err);
            alert('Erreur lors de la copie. Utilisez Ctrl+C manuellement.');
        }});
    }}
    </script>
    
    <button 
        id="copy_btn_{copy_button_id}"
        onclick="copyToClipboard_{copy_button_id}()" 
        style="
            background-color: #007bff;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
            margin: 5px 0;
        "
    >
        {button_label}
    </button>
    """
    
    components.html(copy_script, height=60)

def get_weekend_options():
    """Génère les options de week-end"""
    options = {}
    for weeks_ahead in range(6):  # Les 6 prochains week-ends
        today = datetime.now()
        days_until_saturday = (5 - today.weekday()) % 7
        if days_until_saturday == 0 and today.weekday() == 5:
            days_until_saturday = 0
        elif days_until_saturday == 0:
            days_until_saturday = 6
            
        saturday = today + timedelta(days=days_until_saturday + (weeks_ahead * 7))
        sunday = saturday + timedelta(days=1)
        
        if weeks_ahead == 0:
            label = f"Ce week-end ({saturday.strftime('%d/%m')} - {sunday.strftime('%d/%m')})"
        elif weeks_ahead == 1:
            label = f"Week-end prochain ({saturday.strftime('%d/%m')} - {sunday.strftime('%d/%m')})"
        else:
            label = f"Dans {weeks_ahead} semaines ({saturday.strftime('%d/%m')} - {sunday.strftime('%d/%m')})"
        
        options[label] = weeks_ahead
    
    return options

def sidebar_config():
    """Interface de configuration dans la sidebar"""
    st.sidebar.markdown("## 🔧 Configuration")
    
    # Vérification de la clé API
    api_key = st.sidebar.text_input(
        "🔑 Clé API Gemini",
        type="password",
        help="Obtenez votre clé sur https://aistudio.google.com/app/apikey"
    )
    
    if not api_key:
        st.sidebar.warning("⚠️ Clé API Gemini requise")
        return None
    
    # Sélection du week-end
    weekend_options = get_weekend_options()
    selected_weekend = st.sidebar.selectbox(
        "📅 Week-end ciblé",
        options=list(weekend_options.keys()),
        index=1  # Week-end prochain par défaut
    )
    weeks_ahead = weekend_options[selected_weekend]
    
    # Options de recherche
    use_search = st.sidebar.checkbox(
        "🔍 Recherche Google",
        value=True,
        help="Utilise la recherche Google pour des données en temps réel"
    )
    
    # Format de sortie
    wordpress_format = st.sidebar.checkbox(
        "📝 Format WordPress",
        value=False,
        help="Génère le contenu au format WordPress Gutenberg blocks"
    )
    
    # Configuration avancée
    with st.sidebar.expander("⚙️ Paramètres avancés"):
        max_workers = st.slider(
            "⚡ Nombre de workers",
            min_value=1,
            max_value=5,
            value=3,
            help="Tier gratuit: max 3 recommandé"
        )
        
        safe_mode = st.checkbox(
            "🛡️ Mode safe",
            value=True,
            help="Délais entre requêtes pour éviter les quotas"
        )
        
        if safe_mode:
            max_workers = 1
            st.info("Mode safe : 1 worker forcé")
    
    return {
        'api_key': api_key,
        'weeks_ahead': weeks_ahead,
        'use_search': use_search,
        'max_workers': max_workers,
        'safe_mode': safe_mode,
        'weekend_label': selected_weekend,
        'wordpress_format': wordpress_format
    }

def display_header():
    """Affiche l'en-tête principal"""
    st.markdown("""
    <div class="main-header">
        <h1>🚗 Générateur d'Articles Automatique</h1>
        <h3>Rassemblements de Voitures Anciennes</h3>
        <p>Génération intelligente avec Google Search et Gemini AI</p>
    </div>
    """, unsafe_allow_html=True)

def generate_article_with_progress(config):
    """Génère l'article avec affichage du progrès en temps réel"""
    
    # Configurer l'automatiseur avec la clé API
    import os
    os.environ['GEMINI_API_KEY'] = config['api_key']
    
    try:
        automator = ArticleAutomator()
    except Exception as e:
        st.error(f"❌ Erreur d'initialisation : {e}")
        return None, None
    
    # Conteneurs pour l'affichage en temps réel
    progress_container = st.container()
    log_container = st.container()
    
    with progress_container:
        progress_bar = st.progress(0)
        status_text = st.empty()
    
    with log_container:
        log_area = st.empty()
    
    # Initialiser les logs
    logs = []
    start_time = time.time()
    
    # Calculer les dates
    saturday, sunday = automator.get_next_weekend_dates(config['weeks_ahead'])
    weekend_dates = automator.format_dates_for_prompt(saturday, sunday)
    
    status_text.text(f"📅 Week-end ciblé : {weekend_dates}")
    logs.append(f"🚗 Démarrage de la génération - {config['weekend_label']}")
    
    if config['use_search']:
        logs.append("🔍 Mode recherche Google activé")
    if config['safe_mode']:
        logs.append("🛡️ Mode safe activé")
    if config['wordpress_format']:
        logs.append("📝 Format WordPress activé")
    
    logs.append(f"⚡ Configuration : {config['max_workers']} workers")
    
    # Générer l'introduction selon le format
    if config['wordpress_format']:
        article = automator.generate_wordpress_intro(weekend_dates)
    else:
        article = automator.generate_article_intro(weekend_dates)
    
    # Traitement des régions
    total_regions = len(automator.regions)
    completed = 0
    quota_errors = 0
    results = {}
    
    status_text.text(f"⚡ Traitement de {total_regions} régions...")
    
    import concurrent.futures
    with concurrent.futures.ThreadPoolExecutor(max_workers=config['max_workers']) as executor:
        # Soumettre tous les jobs
        future_to_region = {
            executor.submit(
                automator.process_region_parallel, 
                region, 
                weekend_dates, 
                config['use_search'], 
                config['safe_mode']
            ): region 
            for region in automator.regions
        }
        
        # Collecter les résultats avec mise à jour en temps réel
        for future in concurrent.futures.as_completed(future_to_region):
            region_name = future_to_region[future]
            try:
                region, content, success = future.result()
                results[region] = (content, success)
                completed += 1
                
                # Mise à jour du progrès
                progress = completed / total_regions
                progress_bar.progress(progress)
                
                if success:
                    status = "✅"
                    logs.append(f"✅ [{completed}/{total_regions}] {region}")
                else:
                    status = "⚠️"
                    if "quota" in str(content).lower():
                        quota_errors += 1
                    logs.append(f"⚠️ [{completed}/{total_regions}] {region} - Pas de contenu")
                
                status_text.text(f"{status} [{completed}/{total_regions}] {region}")
                
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                    quota_errors += 1
                    logs.append(f"⏳ [{completed+1}/{total_regions}] {region_name} - Quota dépassé, retry automatique...")
                else:
                    logs.append(f"❌ [{completed+1}/{total_regions}] {region_name} - Erreur: {str(e)[:50]}...")
                
                results[region_name] = ("", False)
                completed += 1
                
                progress = completed / total_regions
                progress_bar.progress(progress)
                status_text.text(f"❌ [{completed}/{total_regions}] {region_name}")
            
            # Mise à jour des logs
            log_area.text("\n".join(logs[-10:]))  # Afficher les 10 derniers logs
    
    # Assembler l'article final
    status_text.text("📝 Assemblage de l'article...")
    for region in automator.regions:
        content, success = results.get(region, ("", False))
        article += f"\n## {region}\n\n"
        
        if success and content:
            article += content + "\n\n"
        else:
            if config['wordpress_format']:
                no_content = "Aucun <strong>rassemblement de voitures anciennes</strong> trouvé pour cette région ce week-end."
                article += f"""<!-- wp:paragraph -->
<p>{no_content}</p>
<!-- /wp:paragraph -->

"""
            else:
                article += f"Aucun **rassemblement de voitures anciennes** trouvé pour cette région ce week-end.\n\n"
    
    # Statistiques finales
    end_time = time.time()
    duration = end_time - start_time
    
    stats = {
        'duration': duration,
        'total_regions': total_regions,
        'successful_regions': sum(1 for _, (_, success) in results.items() if success),
        'quota_errors': quota_errors,
        'config': config,
        'weekend_dates': weekend_dates
    }
    
    # Conversion finale en WordPress si nécessaire
    if config['wordpress_format']:
        status_text.text("🔄 Conversion au format WordPress...")
        article = automator.convert_to_wordpress_format(article)
    
    progress_bar.progress(1.0)
    status_text.text("🎉 Article généré avec succès !")
    logs.append(f"🎉 Génération terminée en {duration:.1f}s")
    log_area.text("\n".join(logs[-10:]))
    
    return article, stats

def display_results(article, stats):
    """Affiche les résultats de la génération"""
    if not article or not stats:
        return
    
    st.markdown("---")
    st.markdown("## 🎉 Article généré !")
    
    # Statistiques
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "⏱️ Durée",
            f"{stats['duration']:.1f}s"
        )
    
    with col2:
        st.metric(
            "✅ Régions traitées",
            f"{stats['successful_regions']}/{stats['total_regions']}"
        )
    
    with col3:
        st.metric(
            "⚠️ Erreurs quota",
            stats['quota_errors']
        )
    
    with col4:
        format_type = "WordPress" if stats['config'].get('wordpress_format', False) else "Markdown"
        st.metric(
            "📝 Format",
            format_type
        )
    
    # Tabs pour l'affichage
    if stats['config'].get('wordpress_format', False):
        tab1, tab2, tab3, tab4 = st.tabs(["📄 Article", "📝 WordPress", "📊 Statistiques", "⬇️ Export"])
    else:
        tab1, tab2, tab3 = st.tabs(["📄 Article", "📊 Statistiques", "⬇️ Export"])
    
    with tab1:
        if stats['config'].get('wordpress_format', False):
            st.markdown("### Prévisualisation Markdown")
            # Reconvertir en markdown pour l'affichage
            markdown_version = article.replace('<!-- wp:paragraph -->\n<p><strong>', '### ').replace('</strong></p>\n<!-- /wp:paragraph -->', '')
            markdown_version = re.sub(r'<!-- wp:paragraph -->\n<p>(.*?)</p>\n<!-- /wp:paragraph -->', r'\1', markdown_version)
            markdown_version = markdown_version.replace('<strong>', '**').replace('</strong>', '**')
            st.markdown(markdown_version)
        else:
            st.markdown("### Prévisualisation")
            st.markdown(article)
        
        # Zone de texte pour copier-coller
        format_label = "WordPress (prêt pour copy-paste)" if stats['config'].get('wordpress_format', False) else "Article complet (Markdown)"
        st.markdown("### Copier-coller")
        
        # Bouton de copie rapide
        if stats['config'].get('wordpress_format', False):
            col1, col2 = st.columns([1, 2])
            with col1:
                create_copy_button(article, "📋 Copier le code WordPress")
            with col2:
                st.markdown("*Format WordPress prêt pour l'éditeur*")
        
        st.text_area(
            format_label,
            value=article,
            height=400,
            help="Sélectionnez tout (Ctrl+A) puis copiez (Ctrl+C) OU utilisez le bouton ci-dessus"
        )
    
    # Tab WordPress (si activé)
    if stats['config'].get('wordpress_format', False):
        with tab2:
            st.markdown("### 📝 Format WordPress - Prêt pour copy-paste")
            st.markdown("**Instructions :** Copiez le contenu et collez-le directement dans l'éditeur WordPress (mode Code/HTML)")
            
            # Bouton de copie en haut
            col1, col2 = st.columns([1, 3])
            with col1:
                create_copy_button(article, "📋 Copier tout le code WordPress")
            with col2:
                st.markdown("*Cliquez pour copier automatiquement dans le presse-papier*")
            
            # Zone de copie spécialement optimisée pour WordPress
            st.text_area(
                "Code WordPress Gutenberg (format propre - sans intro)",
                value=article,
                height=500,
                help="Format WordPress Gutenberg blocks - Seulement H2, H3 et P pour chaque région"
            )
            
            st.markdown("""
            **💡 Comment utiliser dans WordPress :**
            1. **Cliquez** sur le bouton "📋 Copier" ci-dessus OU sélectionnez tout le texte (Ctrl+A) puis copiez (Ctrl+C)
            2. Dans votre éditeur WordPress, cliquez sur les **trois points** ⋮ en haut à droite
            3. Sélectionnez **"Éditeur de code"** ou **"Code editor"**
            4. **Collez le contenu** (Ctrl+V)
            5. Cliquez sur **"Éditeur visuel"** pour voir le résultat
            6. **Publiez** votre article ! 🚀
            
            ✨ **Format optimisé :** Seulement les régions (H2), villes (H3) et descriptions (P) - Pas d'intro !
            """)
        
        tab_stats = tab3
        tab_export = tab4
    else:
        tab_stats = tab2
        tab_export = tab3

    with tab_stats:
        st.markdown("### Détails de génération")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
                         **Configuration utilisée :**
             - Week-end : {weekend_label}
             - Recherche Google : {use_search}
             - Workers : {max_workers}
             - Mode safe : {safe_mode}
             - Format WordPress : {wordpress_format}
             """.format(**stats['config']))
        
        with col2:
            st.markdown(f"""
            **Résultats :**
            - Durée totale : {stats['duration']:.1f} secondes
            - Régions réussies : {stats['successful_regions']}/{stats['total_regions']}
            - Erreurs de quota : {stats['quota_errors']}
            - Taux de succès : {(stats['successful_regions']/stats['total_regions']*100):.1f}%
            """)
        
        if stats['quota_errors'] > 0:
            st.markdown("""
            <div class="warning-box">
                <strong>⚠️ Erreurs de quota détectées</strong><br>
                Conseils pour améliorer les performances :<br>
                • Activez le mode safe<br>
                • Réduisez le nombre de workers à 1-2<br>
                • Attendez quelques minutes entre générations<br>
                • Considérez un upgrade vers un plan payant
            </div>
            """, unsafe_allow_html=True)
    
    with tab_export:
        st.markdown("### Options d'export")
        
        # Définir le type de fichier selon le format
        if stats['config'].get('wordpress_format', False):
            file_extension = "html"
            mime_type = "text/html"
            format_name = "WordPress (.html)"
        else:
            file_extension = "md"
            mime_type = "text/markdown"
            format_name = "Markdown (.md)"
        
        # Bouton de téléchargement principal
        filename = f"article_rassemblements_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.{file_extension}"
        
        st.download_button(
            label=f"📥 Télécharger l'article ({format_name})",
            data=article,
            file_name=filename,
            mime=mime_type
        )
        
        # Export JSON avec métadonnées
        export_data = {
            'article': article,
            'stats': stats,
            'generated_at': datetime.now().isoformat(),
            'version': '2.0',
            'format': 'wordpress' if stats['config'].get('wordpress_format', False) else 'markdown'
        }
        
        st.download_button(
            label="📊 Télécharger avec métadonnées (.json)",
            data=json.dumps(export_data, indent=2, ensure_ascii=False),
            file_name=filename.replace(f'.{file_extension}', '.json'),
            mime="application/json"
        )
        
        # Informations supplémentaires selon le format
        if stats['config'].get('wordpress_format', False):
            st.info("💡 Le fichier .html peut être importé directement dans WordPress via l'éditeur de code")
        else:
            st.info("💡 Le fichier .md peut être converti en HTML ou utilisé dans tout éditeur Markdown")

def main():
    """Fonction principale de l'application"""
    init_session_state()
    display_header()
    
    # Configuration dans la sidebar
    config = sidebar_config()
    
    if not config:
        st.warning("⚠️ Veuillez configurer votre clé API Gemini dans la sidebar pour commencer.")
        st.markdown("""
        ### 🚀 Comment commencer :
        1. **Obtenez une clé API** sur [Google AI Studio](https://aistudio.google.com/app/apikey)
        2. **Collez la clé** dans la sidebar (🔑 Clé API Gemini)
        3. **Configurez vos préférences** (week-end, recherche Google, etc.)
        4. **Cliquez sur "Générer l'article"** 🚗
        
        ### ✨ Fonctionnalités :
        - 🔍 **Recherche Google** intégrée pour des événements réels
        - ⚡ **Traitement parallèle** ultra-rapide
        - 🛡️ **Mode safe** anti-quota
        - 📱 **Interface responsive** 
        - 📥 **Export** markdown et JSON
        """)
        return
    
    # Interface principale
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown(f"### 📅 {config['weekend_label']}")
        st.markdown(f"🔍 Recherche Google : {'✅ Activée' if config['use_search'] else '❌ Désactivée'}")
        st.markdown(f"📝 Format : {'WordPress' if config['wordpress_format'] else 'Markdown'}")
        st.markdown(f"⚡ Workers : {config['max_workers']} | 🛡️ Mode safe : {'✅' if config['safe_mode'] else '❌'}")
    
    with col2:
        generate_button = st.button(
            "🚀 Générer l'article",
            type="primary",
            disabled=st.session_state.is_generating,
            use_container_width=True
        )
    
    # Gestion de la génération
    if generate_button and not st.session_state.is_generating:
        st.session_state.is_generating = True
        
        with st.spinner("Génération en cours..."):
            article, stats = generate_article_with_progress(config)
            
            if article and stats:
                st.session_state.generated_article = article
                st.session_state.generation_stats = stats
                
                st.markdown("""
                <div class="success-box">
                    🎉 <strong>Article généré avec succès !</strong><br>
                    Vous pouvez maintenant le consulter, le copier ou le télécharger ci-dessous.
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="error-box">
                    ❌ <strong>Erreur lors de la génération</strong><br>
                    Vérifiez votre clé API et votre connexion internet.
                </div>
                """, unsafe_allow_html=True)
        
        st.session_state.is_generating = False
    
    # Affichage des résultats
    if st.session_state.generated_article:
        display_results(st.session_state.generated_article, st.session_state.generation_stats)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; margin-top: 2rem;">
        🚗 Générateur d'Articles - Rassemblements Voitures Anciennes v2.0<br>
        Powered by Gemini AI & Google Search
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main() 