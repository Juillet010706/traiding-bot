# ============================================================
# CONFIGURATION DU BOT DE TRADING - SCALPING PAXG/USDT
# ============================================================
# Ce fichier contient tous les réglages du bot.
# Tu peux modifier les valeurs ci-dessous pour ajuster le comportement.

# --- PAIRE DE TRADING ---
# PAXG = token or sur Binance, USDT = dollar stable
SYMBOLE = "PAXG/USDT"

# --- TIMEFRAME (intervalle des bougies) ---
# Pour le scalping on utilise des bougies courtes : "1m", "3m", "5m", "15m"
TIMEFRAME = "1m"  # bougies de 1 minute

# --- PARAMETRES DE LA STRATEGIE ---
# EMA = Moyenne Mobile Exponentielle (suit la tendance)
EMA_COURTE = 9      # EMA rapide (réagit vite aux changements de prix)
EMA_LONGUE = 21     # EMA lente (montre la tendance générale)

# RSI = Relative Strength Index (indique si c'est suracheté/survendu)
RSI_PERIODE = 14    # nombre de bougies pour calculer le RSI
RSI_SURVENTE = 30   # en dessous = le prix a trop baissé (signal d'achat)
RSI_SURACHAT = 70   # au dessus = le prix a trop monté (signal de vente)

# --- GESTION DU RISQUE ---
CAPITAL_INITIAL = 1000.0     # capital de départ en USDT (paper trading)
TAILLE_POSITION_PCT = 2.0    # % du capital par trade (ex: 2% = 20$ sur 1000$)
STOP_LOSS_PCT = 0.3          # % de perte max par trade avant de couper
TAKE_PROFIT_PCT = 0.5        # % de gain visé par trade

# --- PARAMETRES DU BOT ---
INTERVALLE_SECONDES = 10     # délai entre chaque vérification (en secondes)
NB_BOUGIES = 100             # nombre de bougies à récupérer pour l'analyse

# --- MODE ---
PAPER_TRADING = True         # True = simulation, False = argent réel (NE PAS CHANGER POUR L'INSTANT)
