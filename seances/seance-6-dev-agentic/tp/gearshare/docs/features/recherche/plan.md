# Plan d'implémentation — recherche

> Plan issu d’une fiche **validée** et limité au MVP. Chaque étape peut être livrée, testée et relue séparément.

**Fiche** : [fiche.md](fiche.md)
**Statut** : validé

## 1. Rappel du périmètre

- User story couverte : US-01 — rechercher le catalogue et filtrer les objets disponibles.
- Hors plan : recherche dans la description, tri, filtres par prix ou propriétaire, fautes de frappe, autocomplétion, pagination au-delà de 100 objets.
- Limite conservée : 100 objets maximum.

## 2. Décisions retenues

- La route backend publique `GET /items` conserve les paramètres `q` et `disponible`, déjà supportés.
- La recherche porte sur `Item.titre` avec une comparaison insensible à la casse.
- Les filtres sont transmis ensemble au dépôt backend.
- Le frontend utilise un formulaire HTML `GET`, sans JavaScript.
- Les critères soumis restent visibles dans l’URL et dans le formulaire.
- L’état sans résultat affiche exactement « Aucun objet ne correspond à votre recherche. » et un lien « Voir tous les objets » vers `/items`.
- Aucun changement de schéma ni aucune migration n’est nécessaire.
- Aucun nouvel événement de mesure n’est ajouté ; les journaux HTTP du frontend serviront de proxy MVP.

## 3. Étapes

### Étape 1 — Tester les filtres backend existants

- **Objectif** : couvrir les comportements de recherche, de combinaison des filtres, de limite et d’accès public du backend.

- **Fichiers touchés** :
  - `backend/tests/test_recherche.py`

- **Changements** :
  - Ajouter les fixtures locales nécessaires pour créer plusieurs objets disponibles et indisponibles.
  - Ne modifier ni la route, ni le service, ni le dépôt : ils prennent déjà en charge `q` et `disponible`.
  - Écrire des tests HTTP publics couvrant les critères du backend.

- **Tests à écrire** :
  - `test_ac_01_1_recherche_titre_insensible_casse` : vérifie que `q` trouve un titre avec une casse différente.
  - `test_ac_01_2_recherche_disponibles_seul` : vérifie le filtre `disponible=true`.
  - `test_ac_01_2_recherche_disponibles_et_texte_combines` : vérifie que les deux filtres sont cumulés.
  - `test_ac_01_5_recherche_sans_filtre_liste_limitee_100` : vérifie le catalogue sans filtre avec la limite courante.
  - `test_ac_01_6_recherche_publique_sans_connexion` : vérifie que la recherche reste accessible à un visiteur anonyme.

- **Critères d’acceptation couverts** : AC-01.1, AC-01.2, AC-01.5, AC-01.6.

- **Vérification** : la commande doit réussir sans échec.

  ```bash
  docker compose run --rm backend pytest -k recherche
  ```

### Étape 2 — Ajouter le formulaire et l’état vide frontend

- **Objectif** : transmettre les critères depuis le catalogue, conserver le formulaire soumis et afficher l’état sans résultat.

- **Fichiers touchés** :
  - `frontend/app/api_client.py`
  - `frontend/app/routers/items.py`
  - `frontend/app/templates/items/list.html`

- **Changements** :
  - Étendre `ApiClient.list_items` avec les paramètres optionnels `q` et `disponible`, tout en conservant `limit=100`.
  - Lire `q` et `disponible` dans `list_items_page`, puis appeler l’API avec ces deux paramètres.
  - Ne transmettre aucun jeton : la liste reste publique.
  - Ajouter dans la page catalogue un formulaire `GET` vers `/items` avec :
    - un champ texte nommé `q`;
    - une case « disponibles seulement » nommée `disponible`;
    - un bouton de soumission.
  - Conserver la valeur saisie dans `q` et l’état coché de `disponible` après soumission.
  - Afficher le formulaire lorsque les résultats sont disponibles comme lorsqu’ils sont vides.
  - Lorsque aucun objet ne correspond à des critères actifs, afficher exactement « Aucun objet ne correspond à votre recherche. » et un lien « Voir tous les objets » vers `/items`.
  - Lorsque aucun filtre n’est actif, conserver l’affichage du catalogue limité à 100 objets.
  - Si la recherche donne une liste vide sans filtre actif, conserver le message vide déjà existant.

- **Tests à écrire** :
  - Aucun nouveau test backend n’est ajouté dans cette étape.
  - Les tests backend créés à l’étape 1 servent de vérification de non-régression API.
  - La recette manuelle ci-dessous vérifie le formulaire, la conservation des valeurs et l’état vide.

- **Critères d’acceptation couverts** : AC-01.3, AC-01.4, AC-01.5, AC-01.6.

- **Vérification** : la commande doit réussir sans échec.

  ```bash
  docker compose run --rm backend pytest -k recherche
  ```

## 4. Traçabilité critères → tests

| Critère | Test | Étape |
|---|---|---|
| AC-01.1 | `test_ac_01_1_recherche_titre_insensible_casse` | 1 |
| AC-01.2 | `test_ac_01_2_recherche_disponibles_seul` ; `test_ac_01_2_recherche_disponibles_et_texte_combines` | 1 |
| AC-01.3 | Recette manuelle : soumission avec texte et case cochée ; valeurs conservées dans le formulaire | 2 |
| AC-01.4 | Recette manuelle : aucun résultat ; message exact et lien « Voir tous les objets » | 2 |
| AC-01.5 | `test_ac_01_5_recherche_sans_filtre_liste_limitee_100` ; recette manuelle du catalogue initial | 1, 2 |
| AC-01.6 | `test_ac_01_6_recherche_publique_sans_connexion` ; recette manuelle connectée et déconnectée | 1, 2 |

## 5. Migration et retour arrière

- Aucune migration Alembic n’est nécessaire.
- Les données existantes ne sont pas modifiées.
- Pour annuler la feature, retirer le formulaire et ses styles éventuels, retirer les paramètres du client API frontend et revenir à `GET /items` sans paramètres.
- Conserver les tests backend de la recherche : ils documentent et protègent les filtres déjà supportés par l’API.

## 6. Recette manuelle

1. Ouvrir `/items` sans paramètre : voir le catalogue limité à 100 objets.
2. Rechercher une partie du titre avec une casse différente : les objets correspondant doivent apparaître.
3. Cocher « disponibles seulement » sans texte : seuls les objets marqués disponibles doivent apparaître.
4. Saisir un texte et cocher « disponibles seulement » : vérifier que les résultats satisfont les deux critères.
5. Soumettre une recherche : vérifier que le texte reste dans le champ et que la case reste dans son état.
6. Rechercher un texte sans correspondance : voir « Aucun objet ne correspond à votre recherche. » et cliquer sur « Voir tous les objets ».
7. Vérifier que « Voir tous les objets » réaffiche le catalogue sans paramètre `q` ni `disponible`.
8. Refaire les recherches déconnecté puis connecté : les résultats doivent être identiques.
