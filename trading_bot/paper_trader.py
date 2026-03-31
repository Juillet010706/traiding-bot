# ============================================================
# MOTEUR DE PAPER TRADING (SIMULATION)
# ============================================================
# Ce module simule les achats et ventes SANS utiliser d'argent réel.
# Il garde une trace de :
# - Ton solde en USDT
# - Ta position actuelle (si tu possèdes du PAXG)
# - L'historique de tous tes trades
# - Ton profit/perte total

import json
import os
from datetime import datetime
from trading_bot import config


class PaperTrader:
    def __init__(self):
        self.solde_usdt = config.CAPITAL_INITIAL   # argent disponible
        self.position = None                        # position ouverte (None = pas de position)
        self.historique = []                        # liste de tous les trades
        self.nb_trades_gagnants = 0
        self.nb_trades_perdants = 0
        self.profit_total = 0.0

        # Charger l'état précédent si il existe
        self._charger_etat()

    def a_une_position(self):
        """Vérifie si on a une position ouverte (si on a acheté)."""
        return self.position is not None

    def acheter(self, prix):
        """
        Simule un achat au prix donné.
        On investit un pourcentage du capital (défini dans config).
        """
        if self.a_une_position():
            return None  # on a déjà acheté, on ne peut pas racheter

        # Calculer combien on investit
        montant_usdt = self.solde_usdt * (config.TAILLE_POSITION_PCT / 100)
        quantite = montant_usdt / prix

        # Calculer les niveaux de stop-loss et take-profit
        stop_loss = prix * (1 - config.STOP_LOSS_PCT / 100)
        take_profit = prix * (1 + config.TAKE_PROFIT_PCT / 100)

        # Enregistrer la position
        self.position = {
            "prix_entree": prix,
            "quantite": quantite,
            "montant_usdt": montant_usdt,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "date_entree": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

        # Retirer le montant du solde
        self.solde_usdt -= montant_usdt

        self._sauvegarder_etat()

        return {
            "action": "ACHAT",
            "prix": round(prix, 2),
            "quantite": round(quantite, 6),
            "montant": round(montant_usdt, 2),
            "stop_loss": round(stop_loss, 2),
            "take_profit": round(take_profit, 2),
        }

    def vendre(self, prix, raison="signal"):
        """
        Simule une vente au prix donné.
        Calcule le profit ou la perte.
        """
        if not self.a_une_position():
            return None  # rien à vendre

        # Calculer le résultat
        montant_vente = self.position["quantite"] * prix
        profit = montant_vente - self.position["montant_usdt"]
        profit_pct = (profit / self.position["montant_usdt"]) * 100

        # Mettre à jour les statistiques
        self.solde_usdt += montant_vente
        self.profit_total += profit

        if profit >= 0:
            self.nb_trades_gagnants += 1
        else:
            self.nb_trades_perdants += 1

        # Enregistrer dans l'historique
        trade = {
            "date_entree": self.position["date_entree"],
            "date_sortie": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "prix_entree": round(self.position["prix_entree"], 2),
            "prix_sortie": round(prix, 2),
            "quantite": round(self.position["quantite"], 6),
            "profit": round(profit, 2),
            "profit_pct": round(profit_pct, 2),
            "raison": raison,
        }
        self.historique.append(trade)

        resultat = {
            "action": "VENTE",
            "prix": round(prix, 2),
            "profit": round(profit, 2),
            "profit_pct": round(profit_pct, 2),
            "raison": raison,
        }

        # Fermer la position
        self.position = None

        self._sauvegarder_etat()

        return resultat

    def verifier_stop_loss_take_profit(self, prix_actuel):
        """
        Vérifie si le prix a atteint le stop-loss ou take-profit.
        C'est la protection automatique contre les grosses pertes.
        """
        if not self.a_une_position():
            return None

        # Stop-loss : le prix est descendu trop bas → on vend pour limiter la perte
        if prix_actuel <= self.position["stop_loss"]:
            return self.vendre(prix_actuel, raison="STOP-LOSS")

        # Take-profit : le prix a atteint notre objectif → on vend pour prendre le gain
        if prix_actuel >= self.position["take_profit"]:
            return self.vendre(prix_actuel, raison="TAKE-PROFIT")

        return None

    def obtenir_stats(self):
        """Retourne les statistiques actuelles du paper trading."""
        nb_total = self.nb_trades_gagnants + self.nb_trades_perdants
        taux_reussite = 0
        if nb_total > 0:
            taux_reussite = (self.nb_trades_gagnants / nb_total) * 100

        return {
            "solde": round(self.solde_usdt, 2),
            "profit_total": round(self.profit_total, 2),
            "nb_trades": nb_total,
            "trades_gagnants": self.nb_trades_gagnants,
            "trades_perdants": self.nb_trades_perdants,
            "taux_reussite": round(taux_reussite, 1),
            "position_ouverte": self.a_une_position(),
        }

    def _sauvegarder_etat(self):
        """Sauvegarde l'état actuel dans un fichier JSON."""
        etat = {
            "solde_usdt": self.solde_usdt,
            "position": self.position,
            "historique": self.historique,
            "nb_trades_gagnants": self.nb_trades_gagnants,
            "nb_trades_perdants": self.nb_trades_perdants,
            "profit_total": self.profit_total,
        }
        chemin = os.path.join(os.path.dirname(__file__), "etat_paper_trading.json")
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(etat, f, indent=2, ensure_ascii=False)

    def _charger_etat(self):
        """Charge l'état précédent depuis le fichier JSON (si il existe)."""
        chemin = os.path.join(os.path.dirname(__file__), "etat_paper_trading.json")
        if os.path.exists(chemin):
            with open(chemin, "r", encoding="utf-8") as f:
                etat = json.load(f)
            self.solde_usdt = etat.get("solde_usdt", config.CAPITAL_INITIAL)
            self.position = etat.get("position")
            self.historique = etat.get("historique", [])
            self.nb_trades_gagnants = etat.get("nb_trades_gagnants", 0)
            self.nb_trades_perdants = etat.get("nb_trades_perdants", 0)
            self.profit_total = etat.get("profit_total", 0.0)
