# Plan d'implémentation — historique

**Fiche** : [fiche.md](fiche.md)
**Statut** : validé

## 1. Rappel du périmètre

- User stories couvertes par ce plan : US-01 — consulter ses réservations.
- Hors plan (renvoyé à une itération suivante) : historique des prêts du prêteur, filtres,
  pagination, export, modification ou annulation depuis l'historique, révision de la
  confidentialité sur les fiches matériel et conservation des réservations après suppression du
  matériel.

## 2. Décisions retenues

- Ajouter la route API `GET /reservations/moi`. Elle utilise l'identité issue du jeton
  (`CurrentUser`), jamais un identifiant fourni par le navigateur. Déclarer cette route avant
  `/reservations/{reservation_id}`.
- Renvoyer toutes les réservations de l'emprunteur, sans pagination, triées par `date_debut`
  décroissante. Conserver le statut enregistré, y compris `active` pour une réservation passée non
  clôturée.
- Inclure l'identifiant et le titre du matériel dans la réponse, chargés en une requête avec les
  réservations.
- Ne pas ajouter de table, migration ou index : le modèle existe et `borrower_id` est déjà indexé.
- Ajouter la page frontend `/mes-reservations` et un lien de navigation visible lorsque le
  navigateur a un cookie de session. Le backend reste l'autorité : un jeton absent ou invalide
  conduit à la connexion.
- Utiliser les journaux d'accès frontend existants pour mesurer les ouvertures ; aucun événement
  dédié n'est ajouté au MVP.
- Garder inchangés la liste générale des réservations, leur affichage sur les fiches matériel et la
  suppression en cascade des réservations.

## 3. Étapes

### Étape 1 — Ajouter la lecture backend de l'historique et ses tests

- **Objectif** : exposer toutes les réservations du seul emprunteur connecté, avec dates, statut et
  informations du matériel.
- **Fichiers touchés** :
  - `backend/app/routers/reservations.py`
  - `backend/app/services/reservation.py`
  - `backend/app/repositories/reservation.py`
  - `backend/app/schemas/reservation.py`
  - `backend/tests/test_historique.py` (nouveau)
- **Changements** :
  - Ajouter une méthode de repository filtrée par `borrower_id`, triée par date de début
    décroissante et chargeant le matériel sans requête par réservation.
  - Ajouter la méthode métier correspondante et un schéma de réponse comprenant l'identifiant et le
    titre du matériel.
  - Implémenter `GET /reservations/moi`, protégée et filtrée avec l'utilisateur courant.
  - Ne modifier ni les autres routes de réservations ni leurs règles d'affichage.
- **Tests à écrire dans `backend/tests/test_historique.py`** :
  - `test_ac_01_1_mes_reservations_contient_details_et_tri_decroissant` : plusieurs statuts, dates
    ordonnées, dates et titre du matériel présents.
  - `test_ac_01_2_mes_reservations_ne_retourne_que_celles_de_l_emprunteur` : une réservation d'un
    autre emprunteur n'apparaît pas.
  - `test_ac_01_3_historique_sans_reservation_retourne_liste_vide` : l'API renvoie une liste vide.
  - `test_ac_01_4_historique_anonyme_refuse` : l'API répond `401` avec `WWW-Authenticate: Bearer`.
  - `test_ac_01_5_historique_expose_item_id_et_titre` : la réponse fournit les données nécessaires
    au lien vers la fiche matériel.
- **Critères d'acceptation couverts** : AC-01.1 à AC-01.5.
- **Vérification** :

  ```bash
  docker compose run --rm backend pytest -k historique
  ```

### Étape 2 — Ajouter la page « Mes réservations »

- **Objectif** : permettre à l'emprunteur de consulter son historique et d'ouvrir les fiches des
  matériels associés.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/reservations.py`
  - `frontend/app/templates/base.html`
  - `frontend/app/templates/reservations/list.html` (nouveau)
- **Changements** :
  - Ajouter au client API un appel authentifié à `GET /reservations/moi`.
  - Ajouter `GET /mes-reservations`, qui transmet le jeton du cookie au client API et affiche les
    réservations reçues.
  - Ajouter le lien de navigation « Mes réservations » lorsque le cookie de session est présent.
  - Afficher pour chaque réservation le matériel, les dates et le statut enregistré, avec un lien
    vers `/items/{item_id}`.
  - Si la liste est vide, afficher exactement « Vous n'avez encore aucune réservation. » et le lien
    « Voir les objets disponibles » vers `/items`.
  - Laisser le gestionnaire d'erreur commun traiter les `401` : redirection vers `/connexion` et
    conservation du chemin demandé. Les accès restent comptés par les journaux frontend existants.
- **Tests à écrire** : aucun test frontend supplémentaire dans cette étape ; les tests automatisés
  restent regroupés dans `backend/tests/test_historique.py`. Les comportements de page et la
  navigation sont vérifiés lors de la recette manuelle.
- **Critères d'acceptation couverts** : AC-01.1 à AC-01.5 (affichage).
- **Vérification** :

  ```bash
  docker compose up -d --build
  docker compose run --rm backend pytest -k historique
  ```

  Puis jouer la recette manuelle ci-dessous dans le navigateur.

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | `test_ac_01_1_mes_reservations_contient_details_et_tri_decroissant` ; recette : données et ordre affichés | 1, 2 |
| AC-01.2 | `test_ac_01_2_mes_reservations_ne_retourne_que_celles_de_l_emprunteur` | 1, 2 |
| AC-01.3 | `test_ac_01_3_historique_sans_reservation_retourne_liste_vide` ; recette : message exact et lien `/items` | 1, 2 |
| AC-01.4 | `test_ac_01_4_historique_anonyme_refuse` ; recette : redirection vers la connexion | 1, 2 |
| AC-01.5 | `test_ac_01_5_historique_expose_item_id_et_titre` ; recette : clic vers la fiche matériel | 1, 2 |

## 5. Migration et retour arrière

- Aucune migration : le modèle, les réservations et l'index sur `borrower_id` existent déjà.
- Aucune donnée n'est créée ni transformée par cette feature.
- Pour annuler la feature, retirer la page et son lien frontend, puis la route, le service, le
  repository et le schéma dédiés. Les réservations existantes restent inchangées.

## 6. Recette manuelle

1. Avec un emprunteur ayant des réservations de plusieurs statuts et dates, ouvrir « Mes
   réservations » depuis la navigation. Vérifier les colonnes affichées et le tri décroissant par
   date de début.
2. Sélectionner le matériel d'une réservation et vérifier que sa fiche s'affiche.
3. Avec un utilisateur sans réservation alors qu'un autre utilisateur en a, ouvrir la page.
   Vérifier le message exact, le lien « Voir les objets disponibles » vers `/items` et l'absence des
   réservations de l'autre utilisateur.
4. Sans session, ouvrir directement `/mes-reservations`. Vérifier la redirection vers la connexion
   et le retour vers la page après connexion.
5. Vérifier dans les journaux frontend qu'une ouverture de `/mes-reservations` produit une ligne
   d'accès.
