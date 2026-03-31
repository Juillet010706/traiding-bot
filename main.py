# ============================================================
# POINT D'ENTRÉE DU BOT DE TRADING
# ============================================================
# Pour lancer le bot, ouvre un terminal dans ce dossier et tape :
#   python main.py
#
# Pour arrêter le bot, appuie sur Ctrl+C

import sys
import os

# Ajouter le dossier parent au chemin (pour que les imports marchent)
sys.path.insert(0, os.path.dirname(__file__))

from trading_bot.bot import lancer_bot

if __name__ == "__main__":
    lancer_bot()
