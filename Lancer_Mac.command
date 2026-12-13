#!/bin/bash
cd "$(dirname "$0")" || exit 1

if command -v python3 >/dev/null 2>&1; then
    PYTHON=python3
elif command -v python >/dev/null 2>&1; then
    PYTHON=python
else
    echo "Python 3.10 ou plus récent est nécessaire : https://www.python.org/downloads/"
    read -r -p "Appuie sur Entrée pour fermer..." _
    exit 1
fi

"$PYTHON" lancer_jeu.py "$@"
CODE=$?

if [ "$CODE" -ne 0 ]; then
    echo
    read -r -p "Le jeu s'est arrêté avec une erreur. Appuie sur Entrée pour fermer..." _
fi
exit "$CODE"
