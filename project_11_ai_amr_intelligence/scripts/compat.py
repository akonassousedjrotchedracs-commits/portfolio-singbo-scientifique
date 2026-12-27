"""Compatibilite des versions de scikit-learn pour la regression logistique.

scikit-learn 1.10 a deprecie le parametre « C » de LogisticRegression au profit
de « alpha », avec alpha = 1/C, et annonce son retrait en 1.14. Ecrire « C »
cesse donc de fonctionner a partir de 1.14 ; ecrire « alpha » ne fonctionne pas
avant 1.10. Les scripts publies passent par cette fonction pour s'executer de
part et d'autre de la bascule, sans quoi la reproduction depend de la version
installee chez le lecteur.

Force de regularisation retenue : alpha = 1,0, soit C = 1,0. C'est la valeur par
defaut de scikit-learn, conservee faute d'une raison de s'en ecarter. Elle n'a
pas ete choisie par recherche sur grille, et c'est une limite assumee : les
comparaisons de ce projet portent sur des protocoles d'evaluation, non sur
l'optimisation des modeles. Un reglage par recherche imbriquee deplacerait les
valeurs absolues, pas l'ecart entre protocoles, qui est le resultat rapporte.
"""

from __future__ import annotations

import inspect

from sklearn.linear_model import LogisticRegression

#: Force de regularisation, documentee ci-dessus. alpha = 1/C.
ALPHA = 1.0

_ACCEPTE_ALPHA = "alpha" in inspect.signature(
    LogisticRegression.__init__).parameters


def regression_logistique(**kw) -> LogisticRegression:
    """LogisticRegression regularisee a ALPHA, quelle que soit la version."""
    if _ACCEPTE_ALPHA:
        kw.setdefault("alpha", ALPHA)
    else:
        kw.setdefault("C", 1.0 / ALPHA)
    return LogisticRegression(**kw)


def version_parametre() -> str:
    """Nom du parametre employe, pour le consigner dans les rapports."""
    return "alpha" if _ACCEPTE_ALPHA else "C"
