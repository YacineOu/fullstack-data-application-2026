# Fiche feature — historique

**Statut** : validée
**Auteurs** : Yacine Oualiken
**Date** : 2026-12-20

## 1. Le problème

Les emprunteurs réguliers ne retrouvent pas facilement leurs réservations passées ou à venir.
Pour revoir un emprunt, ils doivent se souvenir du matériel et retrouver sa fiche. Il n'existe
pas de vue centralisant leurs réservations.

Le signal est l'intuition produit fournie au cadrage; elle reste à confirmer par la mesure de
l'usage et des réservations en double.

## 2. L'hypothèse et la métrique

> Si les emprunteurs peuvent retrouver leurs réservations passées, en cours et à venir au même
> endroit, ils consulteront plus facilement leurs emprunts et réserveront moins souvent deux fois
> le même créneau.

- **Métrique principale** : part des utilisateurs connectés qui ouvrent « Mes réservations » au
  moins une fois au cours d'un mois.
- **Métrique secondaire** : évolution du nombre de doublons, définis comme deux réservations
  actives du même utilisateur pour le même matériel dont les périodes se chevauchent. Comparer
  le mois précédant la mise en ligne au mois suivant.
- **Source de mesure MVP** : journaux d'accès du serveur frontend, avec une ligne par ouverture de
  `/mes-reservations`. Un événement de mesure dédié est renvoyé en V2.

## 3. Les utilisateurs concernés

- **Emprunteur connecté** : veut retrouver en un seul endroit ses réservations à venir, terminées
  et annulées, leurs dates et leur statut, puis accéder à la fiche du matériel.
- **Visiteur non connecté** : ne peut pas consulter un historique.
- **Prêteur** : l'historique de ses prêts n'est pas inclus dans le MVP.

## 4. User stories et critères d'acceptation

### US-01 — Consulter mes réservations

En tant qu'emprunteur connecté, je veux retrouver mes réservations et accéder au matériel associé
afin de suivre mes emprunts passés et à venir.

```text
AC-01.1  Given je suis connecté et j'ai des réservations de différents statuts
         When  j'ouvre « Mes réservations »
         Then  je vois uniquement mes réservations, avec le matériel, les dates de début et de
               fin et le statut enregistré, de la date de début la plus récente à la plus
               ancienne.

AC-01.2  Given d'autres utilisateurs ont des réservations mais je n'en ai aucune
         When  j'ouvre « Mes réservations »
         Then  aucune réservation d'un autre utilisateur ne s'affiche.

AC-01.3  Given je suis connecté et n'ai aucune réservation
         When  j'ouvre « Mes réservations »
         Then  la page s'affiche normalement avec le message « Vous n'avez encore aucune
               réservation. » et le lien « Voir les objets disponibles » vers la liste des
               objets.

AC-01.4  Given je ne suis pas connecté
         When  je tente d'ouvrir « Mes réservations »
         Then  l'accès à l'historique m'est refusé et je suis invité à me connecter.

AC-01.5  Given une réservation apparaît dans mon historique
         When  je sélectionne le matériel associé
         Then  la fiche de ce matériel s'affiche.
```

## 5. Hors périmètre

- L'historique des prêts du côté prêteur.
- Les filtres et la pagination de l'historique.
- L'export de l'historique.
- La modification ou l'annulation d'une réservation depuis l'historique.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Le modèle contient déjà les réservations, leur emprunteur, leurs dates et leur statut; `borrower_id` est indexé. Aucune nouvelle table ne semble nécessaire. Un index composite pourra être évalué si le tri par emprunteur et date devient coûteux. |
| Modèle métier (règles, où elles sont vérifiées) | Ajouter une lecture de l'historique filtrée par l'emprunteur connecté et ordonnée par date de début décroissante. Les statuts existants sont `active`, `terminee` et `annulee`; une réservation dont la date est passée mais qui n'a pas été clôturée reste affichée avec son statut enregistré (`active`). La clôture en « terminée » reste une action explicite du prêteur. |
| API (routes, codes de statut) | Prévoir une lecture dédiée à l'historique de l'utilisateur courant, dont la réponse inclut l'identifiant et le titre du matériel. La liste de l'historique renvoie toutes les réservations de l'emprunteur, sans pagination; la pagination est prévue en V2 si le volume le nécessite. |
| Autorisation (qui a le droit de quoi) | L'accès nécessite une authentification. Le filtrage par emprunteur doit être fait côté backend depuis l'identité du jeton, jamais à partir d'un identifiant d'utilisateur fourni par le navigateur. Cette règle de confidentialité s'applique à la nouvelle page uniquement; la fiche matériel conserve les réservations visibles pour signaler les créneaux pris. |
| Frontend (écrans, formulaires) | Ajouter la page « Mes réservations », le lien de navigation visible pour un utilisateur connecté, l'état vide demandé et les liens vers les fiches du matériel. |
| Prérequis absents de l'existant | Il n'existe ni page ni lien « Mes réservations », ni lecture backend filtrée par emprunteur. La liste API actuelle exige un jeton mais renvoie les réservations sans restriction à l'emprunteur; la fiche d'un objet affiche aussi les dates et statuts de toutes ses réservations aux utilisateurs connectés, comportement conservé hors de cette page et renvoyé au backlog pour réévaluation. La réponse API actuelle ne fournit pas le titre de l'objet; la nouvelle réponse devra inclure l'identifiant et le titre en une seule requête. Les journaux d'accès du serveur frontend fournissent une ligne par ouverture de `/mes-reservations`; aucun événement dédié n'est requis pour le MVP. La suppression d'un objet supprime actuellement ses réservations en cascade, comportement conservé et renvoyé au backlog. |

### 6.2. Risques

- **Sécurité** : réutiliser la liste générale sans filtrage serveur exposerait l'historique d'autres
  emprunteurs. Cette restriction s'applique à la page d'historique; la liste des réservations sur
  la fiche matériel reste inchangée pour indiquer les créneaux pris.
- **Données existantes** : une réservation dont la date est passée mais qui n'a pas été clôturée
  reste active. La suppression du matériel continue de supprimer ses réservations; leur
  conservation après suppression est renvoyée au backlog.
- **Performance** : l'historique charge toutes les réservations de l'emprunteur sans pagination.
  Le volume par utilisateur est estimé faible; surveiller son évolution et ajouter une pagination
  en V2 si nécessaire. Le titre et l'identifiant du matériel sont inclus dans la réponse sans
  appel par réservation.
- **Mesure** : les journaux frontend comptent une ligne par ouverture de la page. Le calcul de la
  part mensuelle des utilisateurs connectés suppose de pouvoir agréger ces ouvertures par
  utilisateur; un événement dédié est prévu en V2.

### 6.3. Taille estimée

**M** — la feature ajoute une lecture filtrée et un écran complet, avec navigation, données de
matériel associées et contrôles de confidentialité à aligner sur les affichages actuels.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Comment obtenir les informations du matériel dans la liste ? | Inclure les informations utiles dans la réponse de l'historique | Charger les fiches de matériel séparément | Option A : inclure l'identifiant et le titre du matériel dans la réponse, en une seule requête et sans appel par réservation. |
| Comment respecter « toutes les réservations » sans pagination ? | Renvoyer toutes les réservations de l'emprunteur et surveiller les volumes | Appliquer une limite maximale sans pagination | Option A : le volume par utilisateur reste faible; la pagination sera ajoutée en V2 si nécessaire. |
| Comment harmoniser la confidentialité des réservations ? | Limiter la règle à la nouvelle page d'historique | Ajuster aussi les informations affichées sur les fiches matériel et la liste générale | Option A : la fiche matériel montre les réservations pour indiquer les créneaux pris; revoir cet affichage est renvoyé au backlog. |
| Comment mesurer l'ouverture mensuelle ? | Ajouter un événement de mesure dédié | Utiliser un outil de mesure déjà disponible, s'il existe | Ni A ni B pour le MVP : utiliser les journaux d'accès déjà produits par le serveur frontend, une ligne par ouverture de `/mes-reservations`. Un événement dédié est renvoyé en V2. |

## 8. MVP et itérations suivantes

- **MVP** : US-01 — consultation de toutes les réservations de l'emprunteur connecté, affichage du
  matériel, des dates et du statut, tri décroissant par date de début, état vide et accès à la
  fiche du matériel.
- **V2** : filtres par statut et période; pagination si le volume le nécessite.
- **Plus tard / backlog** : historique des prêts du prêteur, export, réévaluation de l'affichage
  des réservations sur les fiches matériel et conservation des réservations après suppression du
  matériel.

## 9. Décisions complémentaires

- La confidentialité renforcée s'applique uniquement à la nouvelle page d'historique. Les fiches
  matériel continuent d'afficher les réservations pour signaler les créneaux pris; la révision de
  cet affichage est renvoyée au backlog.
- Une réservation dont la date est passée mais qui n'a pas été clôturée s'affiche avec son statut
  enregistré (`active`). Sa clôture reste une action du prêteur.
- Une réservation disparaît avec le matériel supprimé, conformément au comportement existant. La
  conservation de l'historique après suppression du matériel est renvoyée au backlog.
- Un doublon correspond à deux réservations actives du même utilisateur pour le même matériel
  dont les périodes se chevauchent. La comparaison porte sur le mois précédant et le mois suivant
  la mise en ligne.
- La métrique d'ouverture s'appuie sur les journaux d'accès frontend existants, avec une ligne par
  ouverture de `/mes-reservations`. Un événement dédié est renvoyé en V2.
