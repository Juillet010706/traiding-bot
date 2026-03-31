# ============================================================
# STRATEGIE DE SCALPING - EMA + RSI
# ============================================================
# La stratégie utilise 2 indicateurs techniques :
#
# 1. EMA (Moyenne Mobile Exponentielle) :
#    - EMA courte (9) : suit le prix de près
#    - EMA longue (21) : montre la tendance générale
#    - Quand la courte passe AU-DESSUS de la longue → tendance haussière
#    - Quand la courte passe EN-DESSOUS de la longue → tendance baissière
#
# 2. RSI (Relative Strength Index) :
#    - Va de 0 à 100
#    - En dessous de 30 → survendu (le prix a trop baissé, potentiel rebond)
#    - Au dessus de 70 → suracheté (le prix a trop monté, potentielle baisse)
#
# SIGNAL D'ACHAT  : EMA courte > EMA longue ET RSI < 30 (survendu)
# SIGNAL DE VENTE : EMA courte < EMA longue ET RSI > 70 (suracheté)

import ta
from trading_bot import config


def calculer_indicateurs(df):
    """
    Ajoute les indicateurs techniques (EMA + RSI) au tableau de données.
    """
    # Calcul des EMA (Exponential Moving Average)
    df["ema_courte"] = ta.trend.ema_indicator(df["close"], window=config.EMA_COURTE)
    df["ema_longue"] = ta.trend.ema_indicator(df["close"], window=config.EMA_LONGUE)

    # Calcul du RSI
    df["rsi"] = ta.momentum.rsi(df["close"], window=config.RSI_PERIODE)

    return df


def generer_signal(df):
    """
    Analyse les indicateurs et génère un signal de trading.

    Retourne :
    - "ACHETER"  : conditions d'achat remplies
    - "VENDRE"   : conditions de vente remplies
    - "ATTENDRE" : pas de signal clair
    """
    # On prend la dernière bougie (la plus récente)
    derniere = df.iloc[-1]

    ema_c = derniere["ema_courte"]
    ema_l = derniere["ema_longue"]
    rsi = derniere["rsi"]

    # Vérifier qu'on a bien des données valides
    if any(v != v for v in [ema_c, ema_l, rsi]):  # NaN check
        return "ATTENDRE"

    # --- SIGNAL D'ACHAT ---
    # La tendance est haussière (EMA courte > longue)
    # ET le RSI montre que c'est survendu (bon point d'entrée)
    if ema_c > ema_l and rsi < config.RSI_SURVENTE:
        return "ACHETER"

    # --- SIGNAL DE VENTE ---
    # La tendance est baissière (EMA courte < longue)
    # ET le RSI montre que c'est suracheté (bon point de sortie)
    if ema_c < ema_l and rsi > config.RSI_SURACHAT:
        return "VENDRE"

    # --- PAS DE SIGNAL ---
    return "ATTENDRE"


def obtenir_resume(df):
    """
    Retourne un résumé des indicateurs actuels (pour l'affichage).
    """
    derniere = df.iloc[-1]
    return {
        "prix": round(derniere["close"], 2),
        "ema_courte": round(derniere["ema_courte"], 2) if derniere["ema_courte"] == derniere["ema_courte"] else 0,
        "ema_longue": round(derniere["ema_longue"], 2) if derniere["ema_longue"] == derniere["ema_longue"] else 0,
        "rsi": round(derniere["rsi"], 2) if derniere["rsi"] == derniere["rsi"] else 0,
    }
