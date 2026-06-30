# Marge Projet

Addon Odoo 18 pour analyser la marge par projet depuis les comptes analytiques.

Le module ajoute un dashboard dans Projet > Reporting > Marge Projet avec :

- Projet
- Crédit
- Débit
- Solde
- Marge en pourcentage

Formule :

```text
Solde = Crédit - Débit
Marge (%) = Solde / Crédit * 100
```

Dépendances Odoo : `account`, `project`.
