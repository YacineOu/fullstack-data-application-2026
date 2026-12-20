# Tests de mutation — TP séance 2

Principe (cours, section 8) : **casser volontairement le code et vérifier que la suite devient rouge**.
Chaque mutation a été appliquée seule, la suite relancée, puis le code restauré.
Suite de référence : **64 tests, tous verts, couverture 100 %**.

| # | Règle protégée | Mutation appliquée | Tests devenus rouges | Détectée ? |
|---|---|---|---|---|
| M1 | Annuler deux fois → `409` | `if reservation["statut"] == "annulee":` remplacé par `if False:` | `test_annuler_une_reservation_deja_annulee_renvoie_409`, `test_double_annulation_n_envoie_pas_de_seconde_notification` | ✅ |
| M2 | Dates égales refusées (`date_fin > date_debut` strict) | `<=` remplacé par `<` dans le `model_validator` | `test_creer_reservation_avec_dates_invalides_renvoie_422[dates égales]`, `test_dates_egales_sont_refusees_par_le_schema` | ✅ |
| M3 | `PATCH` ne modifie que les champs envoyés | `model_dump(exclude_unset=True)` remplacé par `model_dump()` | `test_patch_un_seul_champ_laisse_les_autres_inchanges`, `test_patch_peut_effacer_la_description` | ✅ |
| M4 | `DELETE` supprime vraiment | `del FAKE_DB[item_id]` remplacé par `pass` | `test_supprimer_item_renvoie_204_puis_404` | ✅ |
| M5 | Champ inconnu refusé à la création | `extra="forbid"` retiré de `ItemCreate` | `test_creation_item_invalide_renvoie_422[couleur]` | ✅ |

## Ce que ces mutations m'ont appris

- **M2 est la plus instructive.** Le cas « dates inversées » passe toujours avec la mutation :
  seul le cas limite « dates égales » la détecte. Sans ce test, la frontière `<=` / `<` ne serait
  pas protégée, alors que la couverture serait restée à 100 %. C'est exactement la limite de la
  couverture décrite en cours : elle mesure l'exécution, pas la vérification.
- **M4 n'est détectée que parce que le test relit l'item après le `DELETE`.** Un test qui
  vérifierait seulement le `204` resterait vert : le code de statut ne prouve pas l'effet de bord.
- **M5 protège une décision** (`extra="forbid"`, prise en séance 1) : quiconque « nettoie » le schéma
  en retirant cette ligne fera passer la suite au rouge.
- Les tests vérifient le **contrat HTTP** (codes, corps relus par `GET`) et jamais le contenu de
  `storage` après une action : ils survivront au passage à PostgreSQL en séance 4.
