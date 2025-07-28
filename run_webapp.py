#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de lancement rapide pour la web app Streamlit
"""

import subprocess
import sys
import os

def install_requirements():
    """Installe les dépendances si nécessaire"""
    try:
        import streamlit
        import google.genai
        print("✅ Dépendances déjà installées")
    except ImportError:
        print("📦 Installation des dépendances...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", 
            "-r", "requirements_streamlit.txt"
        ])
        print("✅ Installation terminée")

def launch_webapp():
    """Lance la web app Streamlit"""
    print("🚗 Lancement de la web app...")
    print("📱 URL locale : http://localhost:8501")
    print("💡 Appuyez sur Ctrl+C pour arrêter")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.headless", "true",
            "--server.port", "8501",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Web app arrêtée")

def main():
    """Fonction principale"""
    print("="*50)
    print("🚗 Web App - Générateur d'Articles Auto")
    print("="*50)
    
    # Vérifier que les fichiers nécessaires existent
    required_files = ["streamlit_app.py", "article_generator.py", "requirements_streamlit.txt"]
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"❌ Fichiers manquants : {', '.join(missing_files)}")
        return 1
    
    # Installer les dépendances
    install_requirements()
    
    # Lancer l'application
    launch_webapp()
    
    return 0

if __name__ == "__main__":
    sys.exit(main()) 