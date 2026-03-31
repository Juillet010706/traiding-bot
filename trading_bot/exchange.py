# ============================================================
# MODULE DE CONNEXION A BINANCE
# ============================================================
# Ce fichier gère la connexion à Binance et la récupération
# des données de marché (prix, bougies, etc.)

import ccxt
import pandas as pd
from trading_bot import config


def creer_connexion():
    """
    Crée une connexion à Binance.
    En paper trading, on n'a pas besoin de clé API.
    """
    exchange = ccxt.binance({
        "enableRateLimit": True,  # respecte les limites de Binance
    })
    return exchange


def recuperer_bougies(exchange):
    """
    Récupère les dernières bougies (candlesticks) depuis Binance.

    Chaque bougie contient :
    - timestamp : quand la bougie commence
    - open      : prix d'ouverture
    - high      : prix le plus haut
    - low       : prix le plus bas
    - close     : prix de fermeture
    - volume    : quantité échangée
    """
    donnees = exchange.fetch_ohlcv(
        config.SYMBOLE,
        timeframe=config.TIMEFRAME,
        limit=config.NB_BOUGIES,
    )

    # Convertir en tableau pandas (plus facile à manipuler)
    df = pd.DataFrame(donnees, columns=["timestamp", "open", "high", "low", "close", "volume"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    return df


def recuperer_prix_actuel(exchange):
    """
    Récupère le prix actuel du marché.
    """
    ticker = exchange.fetch_ticker(config.SYMBOLE)
    return ticker["last"]
