# Plan d'implémentation — avis

**Fiche** : [fiche.md](fiche.md)
**Statut** : validé

## 1. Rappel du périmètre

- User stories couvertes par ce plan : US-01, US-02 et US-03.
- Hors plan (renvoyé à une itération suivante) : notation de l'emprunteur, profil public,
  modération et signalement, réponse du prêteur, modification ou suppression d'avis, pièces
  jointes, notation multi-critères et clôture automatique.

## 2. Décisions retenues

- La clôture est une action distincte : `POST /reservations/{reservation_id}/cloturer`.
- La publication d'un avis utilise `POST /reservations/{reservation_id}/avis`.
- La réputation publique est consultable sur `GET /items/{item_id}/reputation`.
- Les règles d'autorisation et métier vivent dans les services. L'identité de l'utilisateur vient
  du jeton, jamais du corps de la requête.
- Le modèle `Avis` comporte la réservation, l'auteur, la note, le commentaire facultatif et la date
  de publication.
- La base garantit un avis au plus par réservation, une note entre 1 et 5 et une longueur de
  commentaire maximale de 1 000 caractères.
- Les contraintes sont nommées : `avis_reservation_unique`, `avis_note_bornee`,
  `avis_commentaire_longueur`, `avis_reservation_fk` et `avis_auteur_fk`.
- La suppression d'une réservation supprime son avis. La moyenne et le nombre d'avis sont calculés
  à la consultation.

## 3. Étapes

### Étape 1 — Clôturer une réservation active

- **Objectif** : permettre au propriétaire du matériel de terminer une réservation active.
- **Fichiers touchés** :
  - `backend/app/services/reservation.py`
  - `backend/app/routers/reservations.py`
  - `backend/tests/test_autorisations.py`
  - `backend/tests/test_services.py`
- **Changements** :
  - Ajouter `ReservationService.cloturer()`.
  - Chercher la réservation avant de vérifier l'autorisation afin de renvoyer `404` si elle
    n'existe pas.
  - Autoriser uniquement le propriétaire du matériel.
  - Refuser toute réservation dont le statut n'est pas `active`, avec un conflit métier.
  - Ajouter `POST /reservations/{reservation_id}/cloturer`, qui exige une authentification.
- **Tests à écrire** :
  - `test_ac_01_1_cloturer_reservation_active` : le statut passe à `terminee`.
  - `test_ac_01_2_cloturer_anonyme_refuse` : `401` et statut inchangé.
  - `test_ac_01_3_cloturer_autre_utilisateur_refuse` : `403` et statut inchangé.
  - `test_ac_01_4_cloturer_reservation_introuvable` : `404`.
  - `test_ac_01_5_cloturer_reservation_non_active_refuse` : refus pour les statuts `terminee` et
    `annulee`.
- **Critères d'acceptation couverts** : AC-01.1 à AC-01.5.
- **Vérification** :

  ```bash
  docker compose run --rm backend pytest -k "ac_01"
  docker compose run --rm backend pytest
  ```

### Étape 2 — Ajouter le modèle Avis et sa migration

- **Objectif** : persister les avis et faire garantir leurs invariants par la base.
- **Fichiers touchés** :
  - `backend/app/models/avis.py`
  - `backend/app/models/__init__.py`
  - `backend/app/models/reservation.py`
  - `backend/app/models/user.py`
  - `backend/alembic/versions/<migration>.py`
  - `backend/tests/test_avis.py`
- **Changements** :
  - Ajouter la table des avis et ses relations ORM.
  - Ajouter les contraintes nommées :
    - `avis_reservation_unique` sur la réservation ;
    - `avis_note_bornee` sur la note ;
    - `avis_commentaire_longueur` sur la longueur du commentaire ;
    - `avis_reservation_fk` vers la réservation, avec suppression en cascade ;
    - `avis_auteur_fk` vers l'utilisateur auteur.
  - La migration `downgrade()` supprime la table `avis` et toutes les contraintes qui lui
    appartiennent.
  - Ne pas ajouter de tests nommés `test_ac_` dans cette étape : les contraintes de base sont
    vérifiées par les deux tests dédiés ci-dessous.
- **Tests à écrire** :
  - `test_avis_contrainte_unique_en_base` : une deuxième ligne pour la même réservation est
    refusée par la contrainte d'unicité.
  - `test_avis_contrainte_note_en_base` : une note hors de l'intervalle autorisé est refusée par
    la contrainte de base.
- **Critères d'acceptation couverts** : préparation technique pour AC-02.1 et AC-02.6 ; leurs
  tests d'acceptation restent à l'étape 3.
- **Vérification** :

  ```bash
  docker compose run --rm migrate alembic upgrade head
  docker compose run --rm migrate alembic downgrade -1
  docker compose run --rm migrate alembic upgrade head
  docker compose exec db psql -U gearshare -d gearshare -c "\d avis"
  docker compose run --rm backend pytest -k "avis_contrainte"
  ```

### Étape 3 — Publier un avis

- **Objectif** : permettre à l'emprunteur d'une réservation terminée de publier un avis valide.
- **Fichiers touchés** :
  - `backend/app/schemas/avis.py`
  - `backend/app/repositories/avis.py`
  - `backend/app/services/avis.py`
  - `backend/app/routers/avis.py`
  - `backend/app/api/deps.py`
  - `backend/app/main.py`
  - `backend/tests/test_autorisations.py`
  - `backend/tests/test_services.py`
- **Changements** :
  - Ajouter un schéma d'entrée refusant les champs inconnus, avec une note entière de 1 à 5 et un
    commentaire facultatif limité à 1 000 caractères.
  - Ajouter les opérations de dépôt et de recherche d'avis au repository, sans commit.
  - Ajouter le service qui vérifie l'existence et le statut de la réservation, l'identité de
    l'emprunteur et l'absence d'avis existant.
  - Retourner `404` si la réservation n'existe pas, `403` si l'utilisateur n'est pas l'emprunteur
    et `409` si la réservation n'est pas terminée ou si un avis existe déjà.
  - Ajouter `POST /reservations/{reservation_id}/avis`, avec réponse `201`.
- **Tests à écrire** :
  - `test_ac_02_1_publier_avis_reservation_terminee` : dépôt réussi une seule fois.
  - `test_ac_02_2_publier_avis_anonyme_refuse` : `401` et aucun avis créé.
  - `test_ac_02_3_publier_avis_autre_utilisateur_refuse` : `403` et aucun avis créé.
  - `test_ac_02_4_publier_avis_reservation_active_ou_annulee_refuse` : `409` et aucun avis créé.
  - `test_ac_02_5_publier_deuxieme_avis_refuse` : l'avis initial reste inchangé.
  - `test_ac_02_6_note_invalide_ou_commentaire_trop_long_refuse` : `422` et aucun avis créé.
  - `test_ac_02_7_publier_avis_reservation_introuvable` : `404`.
- **Critères d'acceptation couverts** : AC-02.1 à AC-02.7.
- **Vérification** :

  ```bash
  docker compose run --rm backend pytest -k "ac_02"
  docker compose run --rm backend pytest
  ```

### Étape 4 — Consulter la réputation d'une annonce

- **Objectif** : exposer publiquement la moyenne, le nombre et le détail des avis d'une annonce.
- **Fichiers touchés** :
  - `backend/app/schemas/avis.py`
  - `backend/app/repositories/avis.py`
  - `backend/app/services/avis.py`
  - `backend/app/routers/avis.py`
  - `backend/app/routers/items.py`
  - `backend/app/api/deps.py`
  - `backend/app/main.py`
  - `backend/tests/test_autorisations.py`
- **Changements** :
  - Ajouter un schéma de sortie de réputation comprenant moyenne, nombre d'avis et avis détaillés.
  - Récupérer les avis avec le nom affiché de l'auteur et la date de publication ; calculer
    moyenne et nombre en base.
  - Renvoyer une réputation sans moyenne et sans avis lorsqu'il n'y en a pas.
  - Ajouter `GET /items/{item_id}/reputation` sans authentification obligatoire.
  - Renvoyer `404` si l'annonce n'existe pas.
- **Tests à écrire** :
  - `test_ac_03_1_consulter_reputation_avec_avis` : vérifie la moyenne, le nombre et les champs de
    chaque avis.
  - `test_ac_03_2_consulter_reputation_sans_avis` : vérifie la réponse sans réputation.
  - `test_ac_03_3_consulter_reputation_annonce_introuvable` : vérifie le `404`.
- **Critères d'acceptation couverts** : AC-03.1 à AC-03.3.
- **Vérification** :

  ```bash
  docker compose run --rm backend pytest -k "ac_03"
  curl -i http://localhost:8000/items/1/reputation
  ```

### Étape 5 — Intégrer les actions et la réputation au frontend

- **Objectif** : permettre les parcours MVP depuis les pages de réservation et d'annonce.
- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/reservations.py`
  - `frontend/app/routers/items.py`
  - `frontend/app/templates/items/detail.html`
- **Changements** :
  - Ajouter au client API les appels de clôture, de publication d'avis et de consultation de
    réputation.
  - Sur le détail de l'annonce, proposer la clôture au propriétaire pour une réservation active.
  - Après clôture, proposer le formulaire d'avis à l'emprunteur si aucun avis n'a été publié.
  - Afficher la réputation et les avis sur l'annonce, même pour un visiteur non connecté.
  - Afficher un message de réputation indisponible si l'annonce n'a pas d'avis.
  - Laisser au backend l'authentification et les décisions d'autorisation.
- **Tests à écrire** :
  - Aucun test frontend automatisé dédié n'est présent dans l'existant ; vérifier les parcours
    dans la recette manuelle.
  - Les contrôles API restent couverts par les tests des étapes précédentes.
- **Critères d'acceptation couverts** : parcours interface de AC-01.1 à AC-03.3.
- **Vérification** :

  ```bash
  docker compose up -d --build
  docker compose run --rm backend pytest
  ```

  Puis jouer la recette manuelle ci-dessous dans le navigateur.

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | `test_ac_01_1_cloturer_reservation_active` | 1 |
| AC-01.2 | `test_ac_01_2_cloturer_anonyme_refuse` | 1 |
| AC-01.3 | `test_ac_01_3_cloturer_autre_utilisateur_refuse` | 1 |
| AC-01.4 | `test_ac_01_4_cloturer_reservation_introuvable` | 1 |
| AC-01.5 | `test_ac_01_5_cloturer_reservation_non_active_refuse` | 1 |
| AC-02.1 | `test_ac_02_1_publier_avis_reservation_terminee` | 3 |
| AC-02.2 | `test_ac_02_2_publier_avis_anonyme_refuse` | 3 |
| AC-02.3 | `test_ac_02_3_publier_avis_autre_utilisateur_refuse` | 3 |
| AC-02.4 | `test_ac_02_4_publier_avis_reservation_active_ou_annulee_refuse` | 3 |
| AC-02.5 | `test_ac_02_5_publier_deuxieme_avis_refuse` | 3 |
| AC-02.6 | `test_ac_02_6_note_invalide_ou_commentaire_trop_long_refuse` | 3 |
| AC-02.7 | `test_ac_02_7_publier_avis_reservation_introuvable` | 3 |
| AC-03.1 | `test_ac_03_1_consulter_reputation_avec_avis` | 4 |
| AC-03.2 | `test_ac_03_2_consulter_reputation_sans_avis` | 4 |
| AC-03.3 | `test_ac_03_3_consulter_reputation_annonce_introuvable` | 4 |

## 5. Migration et retour arrière

- La migration est réversible. Son `downgrade()` supprime la table `avis` et ses contraintes
  nommées.
- Les réservations déjà terminées restent éligibles à la publication après migration. Aucun avis
  antérieur n'est à reprendre.
- Un retour arrière après publication des avis entraîne leur suppression définitive lors du
  `downgrade`. En cas d'annulation de la feature, retirer d'abord les usages frontend et API,
  puis rétrograder la base si le modèle doit être retiré.

## 6. Recette manuelle

1. Se connecter comme propriétaire, ouvrir une réservation active et la clôturer ; vérifier que
   son statut devient `terminee`.
2. Se connecter comme emprunteur de cette réservation et publier une note valide avec un
   commentaire facultatif.
3. Tenter de publier un second avis pour la même réservation ; vérifier le refus et la
   conservation du premier avis.
4. Se déconnecter et ouvrir l'annonce ; vérifier que la moyenne, le nombre d'avis et les avis
   (note, commentaire, nom affiché, date) sont visibles.
5. Ouvrir une annonce sans avis et vérifier que la réputation est indiquée comme indisponible.
6. Vérifier qu'un utilisateur autre que le propriétaire ne peut pas clôturer une réservation et
   qu'un utilisateur autre que l'emprunteur ne peut pas publier d'avis.
