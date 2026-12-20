# Fiche feature — recherche

**Statut** : validée
**Auteurs** : Yacine Oualiken
**Date** : 2026-12-20

## 1. Le problème

Quand le catalogue grandit, les visiteurs doivent parcourir une liste de plus en plus longue
pour retrouver un objet qui les intéresse. Ils ne peuvent pas facilement repérer les annonces
correspondant à leur besoin.

Le signal est l'intuition produit fournie au cadrage; elle reste à confirmer par la mesure de
l'usage et des réservations après une recherche.

## 2. L'hypothèse et la métrique

> Si les visiteurs peuvent retrouver les objets correspondant à leur besoin et distinguer ceux
> que leur propriétaire marque comme disponibles, ils utiliseront davantage le catalogue pour
> trouver un objet et réserveront plus souvent après une recherche.

- **Métrique principale** : part des sessions du catalogue qui utilisent la recherche.
- **Métrique secondaire** : taux de réservation après une recherche.
- **Source de mesure MVP** : journaux d'accès du frontend. Compter les ouvertures de `/items` avec `q` ou `disponible`, puis les comparer aux ouvertures de `/items` sans paramètre. Ce comptage d'ouvertures sert de proxy et ne distingue pas les sessions uniques. Le lien avec les réservations est reporté en V2.

## 3. Les utilisateurs concernés

- **Tout visiteur, connecté ou non** : cherche un objet dans le catalogue et peut choisir de ne
  voir que les objets que leur propriétaire marque comme disponibles.

## 4. User stories et critères d'acceptation

### US-01 — Rechercher et filtrer le catalogue

En tant que visiteur, je veux rechercher un objet par son titre et filtrer les annonces
disponibles afin de trouver plus facilement un objet qui m'intéresse.

```text
AC-01.1  Given le catalogue contient des objets dont le titre inclut le texte recherché
         When  je lance une recherche, avec ou sans majuscules différentes
         Then  je vois les objets dont le titre contient ce texte, sans distinction de casse.

AC-01.2  Given le catalogue contient des objets disponibles et indisponibles
         When  je choisis « disponibles seulement », seul ou avec un texte recherché
         Then  je vois uniquement les objets dont le propriétaire a marqué la disponibilité,
               parmi ceux correspondant aussi au texte recherché le cas échéant.

AC-01.3  Given j'ai saisi un texte et éventuellement choisi « disponibles seulement »
         When  les résultats s'affichent
         Then  le texte saisi et l'état de la case restent visibles dans le formulaire.

AC-01.4  Given aucun objet du catalogue couvert par la liste (au plus 100 objets) ne correspond
               à mes critères
         When  je lance la recherche
         Then  je vois « Aucun objet ne correspond à votre recherche. » et un lien « Voir tous
               les objets » qui réaffiche le catalogue sans filtre.

AC-01.5  Given le champ de recherche est vide et aucun filtre n'est sélectionné
         When  j'affiche le catalogue
         Then  je vois le catalogue sans filtre, dans la limite actuelle de 100 objets.

AC-01.6  Given je consulte le catalogue, connecté ou non
         When  je lance une recherche ou applique le filtre de disponibilité
         Then  les résultats sont accessibles de la même manière, sans connexion requise.
```

Il n'y a pas de refus d'accès ou de validation prévu pour cette recherche publique; l'absence
de correspondance est un état vide traité par AC-01.4, et non un refus.

## 5. Hors périmètre

- Rechercher dans la description.
- Trier les résultats.
- Filtrer par prix ou par propriétaire.
- Tolérer les fautes de frappe.
- Proposer de l'autocomplétion.
- Ajouter une pagination au-delà de la limite actuelle de 100 objets.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Le titre et le champ booléen de disponibilité existent déjà. Aucun changement de schéma ni migration n'est attendu pour le MVP. |
| Modèle métier (règles, où elles sont vérifiées) | La liste backend accepte déjà un texte de recherche appliqué au titre sans distinction de casse et un filtre sur le champ `disponible`; ces critères doivent pouvoir être combinés. La disponibilité reflète la valeur déclarée par le propriétaire, indépendamment des réservations. |
| API (routes, codes de statut) | La route publique de liste accepte déjà les paramètres de recherche et de disponibilité. Le service transmet les filtres au dépôt. Aucun nouveau code de statut ou endpoint n'est attendu. |
| Autorisation (qui a le droit de quoi) | La liste et la recherche restent publiques; aucun jeton n'est nécessaire. |
| Frontend (écrans, formulaires) | Ajouter un formulaire GET avec le champ de recherche par titre et la case « disponibles seulement », leur soumission combinée, la conservation des valeurs et l'état sans résultat avec le lien « Voir tous les objets ». L'URL des résultats est partageable; le frontend demande déjà jusqu'à 100 objets. |
| Prérequis absents de l'existant | L'API et le dépôt prennent déjà en charge les deux filtres, mais le client API frontend ne transmet pas ces paramètres et la page du catalogue ne présente aucun formulaire de recherche ni l'état vide demandé. Les journaux d'accès du frontend sont disponibles; aucun événement dédié ni lien entre une recherche et une réservation n'existe pour le MVP. |

### 6.2. Risques

- **Sécurité** : faible; la recherche est publique et ne porte que sur les annonces déjà
  exposées dans le catalogue.
- **Données existantes** : aucun changement de données; la case utilise la disponibilité
  déclarée par le propriétaire et ne signifie pas que tous les créneaux sont libres.
- **Performance** : le catalogue est limité à 100 objets dans l'interface actuelle. Le filtre
  existant sur le titre utilise une recherche contenant le texte; surveiller les temps de
  réponse si le volume du catalogue augmente.
- **Mesure** : les journaux comptent les ouvertures de `/items` avec ou sans paramètres et fournissent une estimation des usages, pas des sessions uniques. L'attribution des réservations après recherche nécessite un événement dédié, reporté en V2.

### 6.3. Taille estimée

**S** — les filtres sont déjà disponibles côté backend; le MVP porte principalement sur leur transmission par le frontend et sur le formulaire et les états de la page catalogue. Le comptage via les journaux d'accès est léger; l'événement dédié et l'attribution aux réservations sont reportés en V2.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Comment lancer la recherche ? | Soumission explicite du formulaire | Mise à jour automatique pendant la saisie | Option A : un formulaire GET évite le JavaScript, conformément à la règle du projet, et laisse une URL de résultats partageable. |
| Comment mesurer les métriques ? | Ajouter un événement de mesure dédié | Utiliser un outil ou des journaux existants s'ils permettent d'identifier les sessions et conversions | Option B pour le MVP : comparer les ouvertures de `/items` avec `q` ou `disponible` aux ouvertures sans paramètre. L'événement dédié et le lien avec les réservations sont reportés en V2. |

## 8. MVP et itérations suivantes

- **MVP** : US-01 — recherche insensible à la casse sur le titre, filtre de disponibilité
  combinable, conservation des critères, affichage sans filtre lorsque la recherche est vide,
  et état sans résultat avec retour à tous les objets. La liste reste limitée à 100 objets et
  accessible sans connexion.
- **V2** : ajouter un événement dédié et relier les recherches aux réservations pour mesurer le taux de réservation après une recherche et affiner la mesure des sessions.
- **Plus tard / backlog** : recherche dans la description, tri, filtres par prix ou propriétaire,
  tolérance aux fautes, autocomplétion et pagination.

## 9. Questions ouvertes

- Aucune. Les journaux d'accès du frontend servent de mesure proxy pour le MVP; un événement dédié et l'attribution des réservations après recherche sont prévus en V2.