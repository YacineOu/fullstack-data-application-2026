# Review — migrations, exceptions, N+1 et contrat de l'API (TP 2, séance 4)

## 1. Migration initiale : relecture

`alembic revision --autogenerate -m "schema initial"` → `alembic/versions/8e246575f90a_schema_initial.py`.

| Vérification | Résultat |
|---|---|
| Tables dans le bon ordre (`users` avant `items` avant `reservations`) | ✅ |
| Clés étrangères avec le bon `ondelete` | ✅ `items.owner_id` → `RESTRICT`, `reservations.borrower_id` → `RESTRICT`, `reservations.item_id` → `CASCADE` (décisions de la séance 3) |
| Contraintes `CHECK` présentes et nommées | ✅ `items_tarif_jour_positif`, `reservations_dates_coherentes`, `reservations_statut_valide` |
| Index sur les clés étrangères | ✅ `ix_items_owner_id`, `ix_reservations_item_id`, `ix_reservations_borrower_id` |
| `downgrade()` dans l'ordre inverse | ✅ |

**Ce que j'ai corrigé (dans le modèle, pas dans la migration) :** la première migration générée
laissait PostgreSQL nommer les clés primaires, l'`UNIQUE` de l'email et les clés étrangères
(`users_email_key`, `items_owner_id_fkey`...), alors qu'en séance 3 toutes nos contraintes étaient
nommées. J'ai ajouté une `naming_convention` au `MetaData` de `Base` (`app/models/base.py`), supprimé
le fichier et régénéré : `users_pk`, `users_email_unique`, `items_owner_id_fk`, etc. Ces noms
stables serviront à intercepter « email déjà utilisé » en `409` (séance 5).

Cycle testé : `alembic upgrade head` → `alembic downgrade base` → `alembic upgrade head` : sans erreur.

## 2. Le piège du renommage (étape 3bis)

Deux items en base (Vélo de ville 8.50, Perceuse 5.00), puis `tarif_jour` renommé en `prix_jour`
dans le modèle `Item`, et `alembic revision --autogenerate -m "renommage tarif_jour"`.

**Migration générée :**

```python
def upgrade() -> None:
    op.add_column('items', sa.Column('prix_jour', sa.Numeric(precision=8, scale=2), nullable=False))
    op.drop_column('items', 'tarif_jour')
```

Alembic ne voit pas un renommage : il voit une colonne qui disparaît et une autre qui apparaît.

**Ma prédiction :** les tarifs seraient perdus (`drop_column` efface `tarif_jour` et ses valeurs). En
plus, `prix_jour NOT NULL` ne peut pas être ajoutée à une table qui contient déjà des lignes.

**Ce qui s'est passé en l'appliquant :**

```text
psycopg.errors.NotNullViolation: column "prix_jour" of relation "items" contains null values
```

La migration a échoué dès `add_column`. Comme PostgreSQL exécute le DDL dans une transaction,
**rien n'a été modifié** : les deux tarifs étaient intacts. Sur une table vide, ou si la colonne
avait été nullable, la migration aurait réussi et **les tarifs auraient été effacés sans erreur**.
Elle aurait aussi supprimé en silence la contrainte `CHECK` (qui porte sur la colonne supprimée),
autogenerate ne détectant pas les `CHECK`.

**Correction à la main :**

```python
def upgrade() -> None:
    op.alter_column("items", "tarif_jour", new_column_name="prix_jour")


def downgrade() -> None:
    op.alter_column("items", "prix_jour", new_column_name="tarif_jour")
```

Résultat après `alembic upgrade head` : `SELECT id, titre, prix_jour FROM items` → 8.50 et 5.00,
données conservées, et la contrainte suit la colonne (`CHECK (prix_jour > 0)`).
Retour arrière : `alembic downgrade -1`, fichier supprimé, `tarif_jour` remis dans le modèle ;
`alembic check` → « No new upgrade operations detected ».

## 3. Traduction des exceptions métier en HTTP

**Choix : un gestionnaire d'exceptions global** (`app/main.py`, table `STATUS_PAR_EXCEPTION` :
introuvable → 404, conflit → 409, accès refusé → 403), parce qu'un seul endroit garantit des codes
cohérents dans toute l'API sans répéter un `try`/`except` dans chaque route.

**Point de contrôle de l'étape 1** — une exception après un ajout à la session : `get_db` fait
`rollback()`, donc **rien n'est écrit**. Vérifié avec `POST /items` et un `owner_id` inexistant :

| Version | Code obtenu | Items en base avant / après |
|---|---|---|
| Sans contrôle dans le service (la FK lève une `IntegrityError`) | **500** | 23 / 23 |
| Avec contrôle dans `ItemService.creer` (`RessourceIntrouvable`) | **404** `Utilisateur 999 introuvable` | 23 / 23 |

La 500 n'était pas le bon code : c'est au **service** de vérifier que le propriétaire existe.

## 4. Le N+1 (étape 5)

`ItemRead` contient désormais `owner: UserSummary` (`id` et `display_name` uniquement, jamais
`email` ni `password_hash`). 20 utilisateurs et 20 items insérés en une commande
(`INSERT ... SELECT ... FROM generate_series(1, 20)`) : 21 items en base, appartenant à
21 propriétaires distincts (mesure faite dans Docker, script `_claude/tp4-2-etape5.bat`).

| `GET /items?limit=50` | Requêtes `SELECT` |
|---|---|
| Avant | **22** (1 pour les items + 1 par propriétaire) |
| Après `selectinload(Item.owner)` dans `ItemRepository.find_all` | **2** (items + `SELECT ... FROM users WHERE users.id IN (...)`) |

La ligne qui déclenchait le N+1 n'est pas une boucle écrite à la main : c'est la **sérialisation
par `response_model=list[ItemRead]`**. Pydantic lit `item.owner` sur chaque objet, et chaque
accès à la relation non chargée déclenche un `SELECT` (lazy loading). `SQL_ECHO` remis à `false`.

## 5. Modifications imposées au frontend par les changements de contrat

| Changement de contrat de l'API | Modification dans `frontend/` |
|---|---|
| `POST /items` exige `owner_id` (un item a un propriétaire) | `owner_id = DEMO_USER_ID` envoyé par la route de création, avec `# TODO séance 5` |
| `POST /reservations` exige `borrower_id` | `borrower_id = DEMO_USER_ID` envoyé par la route de réservation, avec `# TODO séance 5` |
| `POST /reservations` renvoie `409` (créneau pris, item indisponible) | le formulaire de réservation affiche aussi les `409`, plus seulement les `422` |
| `tarif_jour` devient un `Numeric` sérialisé en chaîne (`"8.50"`) | aucune : le template affiche la valeur telle quelle (« 8.50 € », mieux que « 8.5 € ») |
| `GET /items` renvoie `owner` | colonne « Propriétaire » ajoutée à la liste et au détail (enrichissement, pas une obligation) |

La liste et le détail n'ont demandé **aucune** modification pour continuer à fonctionner.
