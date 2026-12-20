# Features ajoutées à GearShare

Le socle de GearShare est construit TP après TP (séances 1 à 6). Le projet final est dans
[`seances/seance-6-dev-agentic/tp/gearshare/`](seances/seance-6-dev-agentic/tp/gearshare/).
Chaque feature ci-dessous a suivi le même parcours : fiche feature validée, plan validé, un
commit par étape du plan, revue par l'agent relecteur, recette manuelle, pull request fusionnée.

| Feature | Ce qu'elle fait | Fiche | Plan | PR |
|---|---|---|---|---|
| Avis (TP 6) | Le prêteur clôture un prêt ; l'emprunteur laisse ensuite une note de 1 à 5 et un commentaire ; la moyenne, le nombre d'avis et les avis s'affichent sur l'annonce. | [fiche](seances/seance-6-dev-agentic/tp/gearshare/docs/features/avis/fiche.md) | [plan](seances/seance-6-dev-agentic/tp/gearshare/docs/features/avis/plan.md) | [#1](https://github.com/YacineOu/fullstack-data-application-2026/pull/1) |
| Historique | Page « Mes réservations » : toutes les réservations de l'utilisateur connecté, de la plus récente à la plus ancienne, avec le matériel, les dates et le statut. | [fiche](seances/seance-6-dev-agentic/tp/gearshare/docs/features/historique/fiche.md) | [plan](seances/seance-6-dev-agentic/tp/gearshare/docs/features/historique/plan.md) | [#2](https://github.com/YacineOu/fullstack-data-application-2026/pull/2) |
| Recherche | Recherche par titre (sans tenir compte des majuscules) et case « disponibles seulement » sur la liste des objets, avec un message quand rien ne correspond. | [fiche](seances/seance-6-dev-agentic/tp/gearshare/docs/features/recherche/fiche.md) | [plan](seances/seance-6-dev-agentic/tp/gearshare/docs/features/recherche/plan.md) | [#3](https://github.com/YacineOu/fullstack-data-application-2026/pull/3) |

## Lancer le projet

```bash
cd seances/seance-6-dev-agentic/tp/gearshare
cp .env.example .env          # pour autre chose qu'un essai local : JWT_SECRET=$(openssl rand -hex 32)
docker compose up --build     # site : http://localhost:8080 · API : http://localhost:8000/docs
```

Tests (une seule fois, créer la base de test, puis lancer la suite) :

```bash
docker compose exec db createdb -U gearshare gearshare_test
docker compose run --rm backend pytest
```

## Essayer les features

1. Sur http://localhost:8080, créer deux comptes (« Se connecter », puis « Créer un compte ») :
   un prêteur et un emprunteur.
2. **Recherche** : en tant que prêteur, publier deux ou trois objets, puis taper une partie d'un
   titre dans le champ de recherche de la liste, avec ou sans « disponibles seulement ».
3. **Historique** : en tant qu'emprunteur, réserver un objet, puis ouvrir « Mes réservations »
   dans la barre du haut.
4. **Avis** : en tant que prêteur, ouvrir l'objet et cliquer sur « Clôturer le prêt » ; en tant
   qu'emprunteur, laisser un avis sur la fiche de l'objet ; déconnecté, la moyenne et l'avis
   restent visibles.

L'utilisation de l'IA pour ces features et pour les TP est décrite dans
[`UTILISATION-IA.md`](UTILISATION-IA.md).
