#!/bin/bash

set -e  # arrête le script à la première erreur

# 1. Vérifier si on est déjà dans un venv
if [ -n "$VIRTUAL_ENV" ]; then
    echo "OK, Venv actif : $VIRTUAL_ENV"
else
    echo "NO  Aucun venv actif."

    # Créer le venv s'il n'existe pas
    if [ ! -d "venv" ]; then
        echo "Création du venv..."
        python3.8 -m venv venv
    fi

    # L'activer
    source venv/bin/activate
    echo "OK Venv activé"
fi

# 2. Installer les dépendances
if [ -f "ressource/requirements.txt" ]; then
    echo "Installation des dépendances..."
    pip install --upgrade pip
    pip install -r ressource/requirements.txt
else
    echo "requirements.txt introuvable"
    exit 1
fi
# 3. Lancer le serveur Django (optionnel)
python manage.py migrate
python manage.py runserver
