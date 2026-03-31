# ============================================================
# BOT PRINCIPAL - BOUCLE DE TRADING
# ============================================================
# C'est le cerveau du bot. Il :
# 1. Récupère les données de marché
# 2. Analyse avec la stratégie
# 3. Exécute les ordres (en paper trading)
# 4. Affiche les résultats en temps réel

import time
from datetime import datetime
from colorama import Fore, Style, init

from trading_bot import config
from trading_bot.exchange import creer_connexion, recuperer_bougies, recuperer_prix_actuel
from trading_bot.strategy import calculer_indicateurs, generer_signal, obtenir_resume
from trading_bot.paper_trader import PaperTrader

# Initialiser les couleurs dans le terminal
init(autoreset=True)


def afficher_entete():
    """Affiche le titre du bot au démarrage."""
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"   BOT DE SCALPING - {config.SYMBOLE}")
    print(f"   Mode: {'PAPER TRADING (simulation)' if config.PAPER_TRADING else 'REEL'}")
    print(f"   Timeframe: {config.TIMEFRAME}")
    print(f"   Stratégie: EMA({config.EMA_COURTE}/{config.EMA_LONGUE}) + RSI({config.RSI_PERIODE})")
    print(f"{'='*60}{Style.RESET_ALL}\n")


def afficher_etat(resume, signal, stats, position):
    """Affiche l'état actuel du bot dans le terminal."""
    heure = datetime.now().strftime("%H:%M:%S")

    # Couleur du signal
    if signal == "ACHETER":
        couleur_signal = Fore.GREEN
    elif signal == "VENDRE":
        couleur_signal = Fore.RED
    else:
        couleur_signal = Fore.YELLOW

    print(f"\n{Fore.CYAN}[{heure}] --- Analyse en cours ---{Style.RESET_ALL}")
    print(f"  Prix actuel : {Fore.WHITE}${resume['prix']}{Style.RESET_ALL}")
    print(f"  EMA {config.EMA_COURTE}       : {resume['ema_courte']}")
    print(f"  EMA {config.EMA_LONGUE}      : {resume['ema_longue']}")
    print(f"  RSI         : {resume['rsi']}")
    print(f"  Signal      : {couleur_signal}{signal}{Style.RESET_ALL}")
    print(f"  ---")
    print(f"  Solde       : {Fore.WHITE}${stats['solde']}{Style.RESET_ALL}")

    couleur_profit = Fore.GREEN if stats['profit_total'] >= 0 else Fore.RED
    print(f"  Profit total: {couleur_profit}${stats['profit_total']}{Style.RESET_ALL}")
    print(f"  Trades      : {stats['nb_trades']} ({stats['trades_gagnants']}W / {stats['trades_perdants']}L)")

    if stats['nb_trades'] > 0:
        print(f"  Taux réussite: {stats['taux_reussite']}%")

    if position:
        pnl = ((resume['prix'] - position['prix_entree']) / position['prix_entree']) * 100
        couleur_pnl = Fore.GREEN if pnl >= 0 else Fore.RED
        print(f"  Position    : {Fore.MAGENTA}OUVERTE{Style.RESET_ALL} (entrée: ${position['prix_entree']})")
        print(f"  PnL actuel  : {couleur_pnl}{pnl:+.2f}%{Style.RESET_ALL}")
        print(f"  Stop-Loss   : ${position['stop_loss']:.2f}")
        print(f"  Take-Profit : ${position['take_profit']:.2f}")


def afficher_trade(resultat):
    """Affiche un trade qui vient d'être exécuté."""
    if resultat is None:
        return

    if resultat["action"] == "ACHAT":
        print(f"\n  {Fore.GREEN}{'='*40}")
        print(f"  >>> ACHAT EXECUTÉ <<<")
        print(f"  Prix   : ${resultat['prix']}")
        print(f"  Montant: ${resultat['montant']}")
        print(f"  SL     : ${resultat['stop_loss']} | TP: ${resultat['take_profit']}")
        print(f"  {'='*40}{Style.RESET_ALL}")

    elif resultat["action"] == "VENTE":
        couleur = Fore.GREEN if resultat['profit'] >= 0 else Fore.RED
        print(f"\n  {couleur}{'='*40}")
        print(f"  >>> VENTE EXECUTÉE ({resultat['raison']}) <<<")
        print(f"  Prix   : ${resultat['prix']}")
        print(f"  Profit : ${resultat['profit']} ({resultat['profit_pct']:+.2f}%)")
        print(f"  {'='*40}{Style.RESET_ALL}")


def lancer_bot():
    """
    Fonction principale qui lance la boucle de trading.
    Le bot tourne en continu jusqu'à ce que tu l'arrêtes (Ctrl+C).
    """
    afficher_entete()

    # Initialiser la connexion et le paper trader
    print(f"{Fore.YELLOW}Connexion à Binance...{Style.RESET_ALL}")
    exchange = creer_connexion()
    trader = PaperTrader()

    print(f"{Fore.GREEN}Connecté ! Le bot démarre...{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Appuie sur Ctrl+C pour arrêter le bot.{Style.RESET_ALL}")

    while True:
        try:
            # 1. Récupérer les bougies
            df = recuperer_bougies(exchange)

            # 2. Calculer les indicateurs
            df = calculer_indicateurs(df)

            # 3. Générer le signal
            signal = generer_signal(df)

            # 4. Récupérer le prix actuel
            prix = recuperer_prix_actuel(exchange)

            # 5. Vérifier stop-loss / take-profit d'abord
            resultat_sltp = trader.verifier_stop_loss_take_profit(prix)
            if resultat_sltp:
                afficher_trade(resultat_sltp)

            # 6. Exécuter selon le signal
            if signal == "ACHETER" and not trader.a_une_position():
                resultat = trader.acheter(prix)
                afficher_trade(resultat)

            elif signal == "VENDRE" and trader.a_une_position():
                resultat = trader.vendre(prix, raison="SIGNAL")
                afficher_trade(resultat)

            # 7. Afficher l'état actuel
            resume = obtenir_resume(df)
            stats = trader.obtenir_stats()
            afficher_etat(resume, signal, stats, trader.position)

            # 8. Attendre avant la prochaine analyse
            time.sleep(config.INTERVALLE_SECONDES)

        except KeyboardInterrupt:
            print(f"\n\n{Fore.YELLOW}Bot arrêté par l'utilisateur.{Style.RESET_ALL}")
            stats = trader.obtenir_stats()
            print(f"\n{Fore.CYAN}=== RÉSUMÉ FINAL ==={Style.RESET_ALL}")
            print(f"  Solde final   : ${stats['solde']}")
            print(f"  Profit total  : ${stats['profit_total']}")
            print(f"  Nb trades     : {stats['nb_trades']}")
            print(f"  Taux réussite : {stats['taux_reussite']}%")
            print()
            break

        except Exception as e:
            print(f"\n{Fore.RED}Erreur: {e}{Style.RESET_ALL}")
            print(f"Nouvelle tentative dans 30 secondes...")
            time.sleep(30)
