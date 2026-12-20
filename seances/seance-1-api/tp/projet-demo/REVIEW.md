# Review — ressource `reservations` (étape 6)

**Agent utilisé :** GitHub Copilot (VS Code), avec en contexte `SPEC-reservations.md` et `app/routers/items.py`.
**Démarche :** mode **Plan** d'abord (plan relu et validé, il couvrait toute la spec), puis mode **Agent** (« Implémente ce plan »).
**Fichiers produits par Copilot :** `app/schemas/reservation.py`, `app/routers/reservations.py`, modification de `app/main.py`.

Chaque ligne ci-dessous a été vérifiée **en lisant le code** et **en appelant l'API** (`/docs`), pas seulement en relisant le plan.

## Points de contrôle

| Point de contrôle | OK / KO | Vérification / ce que j'ai corrigé |
|---|---|---|
| Les codes de statut correspondent à la spec (201, 404, 409) | OK | Testé : création → 201 ; `GET /reservations/999` → 404 ; 2ᵉ annulation de la même réservation → 409. Rien à corriger. |
| `response_model` présent sur les 4 routes | OK | Présent sur les 4 décorateurs (`ReservationRead` ou `list[ReservationRead]`). |
| La validation `date_fin > date_debut` est bien dans le schéma Pydantic | OK | `@model_validator(mode="after")` dans `ReservationCreate`, aucun `if` dans le router. Testé : dates inversées → 422, dates égales → 422. |
| Le router n'accède pas au stockage de `items` | OK | Aucun import de `app.routers.items` ; stockage propre `RESERVATIONS` (nom différent de `FAKE_DB`, ce qui évite toute confusion). |
| Pas d'`async def` sans `await` | OK | Toutes les routes sont en `def` synchrone. |
| Aucune dépendance ajoutée dans `requirements.txt` (ou justifiée) | OK | `git diff requirements.txt` vide. |
| Les routes littérales sont déclarées avant les routes paramétrées | OK (sans objet) | Routes : `""`, `"/{reservation_id}"`, `"/{reservation_id}/annuler"`. Aucune route littérale du type `/reservations/xxx` ne peut être capturée par `/{reservation_id}`. |
| Le code renvoie une réponse cohérente pour `POST /reservations/999/annuler` | OK | 404 `"Réservation 999 introuvable"` (et non 500 ni 409). |

## Ce que Copilot a ajouté au-delà de la spec (et mon avis)

| Ajout | Avis |
|---|---|
| `extra="forbid"` sur `ReservationCreate` | **Gardé.** Cohérent avec `ItemCreate`. Testé : envoyer `"statut": "annulee"` à la création → 422, un client ne peut donc pas créer une réservation déjà annulée. |
| `statut` typé `Literal["active", "annulee"]` | **Gardé.** Plus strict qu'un `str` ; les deux valeurs apparaissent dans `/docs`. |
| `Path(ge=1)` sur `reservation_id`, `Query(ge=1)` sur `item_id` | **Gardé.** Même convention que `items` (`GET /reservations/0` → 422). |
| Inclusion du router dans `main.py` | **Attendu** : je l'avais demandé dans la spec (sans cela, `/docs` n'afficherait pas la ressource). |

## Problèmes trouvés par les tests, que la spec ne couvrait pas

Ces cas sont **conformes à la spec** mais posent problème pour GearShare. Ce sont des trous **dans ma spec**, pas des erreurs de Copilot : l'agent a fait ce qui était demandé, ni plus ni moins.

| Test | Résultat | Problème | Décision |
|---|---|---|---|
| `POST /reservations` avec `item_id: 999` (item inexistant) | 201 | On peut réserver du matériel qui n'existe pas. | Non corrigé : la spec interdit l'accès au stockage de `items`. À traiter en séance 3/4 avec une clé étrangère en base. |
| Deux réservations actives du même item qui se chevauchent (10→12 et 11→13 janvier) | 201 et 201 | **Double réservation** du même matériel. | Non corrigé ici (hors spec) ; à ajouter dans la spec v2 : `409` si chevauchement avec une réservation active du même item. |
| Réservation dans le passé (`2020-01-10` → `2020-01-12`) | 201 | Date de début passée acceptée. | À ajouter dans la spec v2 (`date_debut >= aujourd'hui`, dans le validateur Pydantic). |
| Message du 422 de dates | `loc: ["body"]`, `msg: "Value error, …"` | L'erreur pointe sur tout le corps, pas sur `date_fin`. | Accepté : c'est le comportement normal d'un `model_validator` (solution de référence du TP). |

**Leçon :** l'agent respecte la spec à la lettre. Ce qui n'est pas écrit dans la spec n'est pas fait, et la review doit chercher ce qui *manque*, pas seulement ce qui est faux.

## Bonus — bug trouvé et corrigé sur `items` (code de l'étape 4)

En testant les cas limites, j'ai trouvé un bug grave dans le `PATCH /items/{item_id}` (code repris de l'énoncé) :

- **Reproduction :** créer un item, puis `PATCH /items/1` avec `{"titre": null}`.
- **Avant :** `500 Internal Server Error`. `ItemUpdate` accepte `null` (le type est `str | None`), donc `exclude_unset=True` garde la valeur et l'item est enregistré avec `titre = None`. Ensuite `ItemRead` refuse ce `None` : **`GET /items/1` et même `GET /items` renvoient 500 pour tout le monde**. Un seul appel casse la liste.
- **Bug lié :** `ItemUpdate` n'avait pas `extra="forbid"`, donc `{"titrre": "X"}` (faute de frappe) était ignoré sans erreur, contrairement au `POST`.
- **Correction** (`app/schemas/item.py`) : `extra="forbid"` + un `model_validator` qui refuse `null` **explicite** sur `titre`, `tarif_jour` et `disponible` (`description` reste effaçable, il est facultatif). Import en double supprimé au passage.
- **Après :** `{"titre": null}` → 422, `{"titrre": "X"}` → 422, `{"description": null}` → 200, `{"tarif_jour": 7}` → 200 sans toucher aux autres champs.
