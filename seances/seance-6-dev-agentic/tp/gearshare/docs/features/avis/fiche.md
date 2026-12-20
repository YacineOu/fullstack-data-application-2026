# Fiche feature — avis

**Statut** : validée
**Auteurs** : Yacine Oualiken
**Date** : 2026-12-20

## 1. Le problème

Les emprunteurs hésitent à réserver du matériel auprès d'un prêteur qu'ils ne connaissent
pas, faute d'informations sur sa fiabilité. Les prêteurs sérieux ne peuvent pas non plus
faire reconnaître les expériences positives vécues par les emprunteurs.

Le signal disponible est une enquête où six utilisateurs sur dix déclarent hésiter à
emprunter du matériel à quelqu'un qu'ils ne connaissent pas.

## 2. L'hypothèse et la métrique

> Si les emprunteurs peuvent partager leur expérience après un prêt et que cette réputation
> est visible sur les annonces, alors ils réserveront plus souvent auprès de prêteurs qu'ils
> ne connaissent pas et les annonces concernées convertiront mieux.

- **Métrique principale** : taux de réservation des annonces dont le prêteur a au moins un
  avis, comparé à celui des annonces sans avis. Cible : une hausse relative de 20 % trois
  mois après la mise en ligne.
- **Métrique secondaire** : part des prêts terminés qui reçoivent un avis. Cible : au moins
  40 %.

## 3. Les utilisateurs concernés

- **Emprunteur** : veut évaluer la fiabilité d'un prêteur avant de réserver et partager son
  expérience après un prêt terminé.
- **Prêteur / propriétaire du matériel** : veut clôturer explicitement un prêt actif et
  construire sa réputation grâce aux retours des emprunteurs.
- **Visiteur non connecté** : veut consulter la réputation affichée sur une annonce; il ne
  peut ni clôturer un prêt ni publier un avis.

## 4. User stories et critères d'acceptation

### US-01 — Clôturer un prêt

En tant que prêteur propriétaire du matériel, je veux marquer une réservation active comme
terminée afin que l'emprunteur puisse ensuite partager son expérience.

```text
AC-01.1  Given je suis connecté et propriétaire du matériel d'une réservation active
         When  je clôture cette réservation
         Then  son statut devient « terminée » et l'emprunteur peut déposer un avis.

AC-01.2  Given je ne suis pas connecté
         When  je tente de clôturer une réservation
         Then  ma demande est refusée et la réservation reste inchangée.

AC-01.3  Given je suis connecté mais ne suis pas propriétaire du matériel
         When  je tente de clôturer la réservation
         Then  ma demande est refusée et la réservation reste inchangée.

AC-01.4  Given la réservation n'existe pas
         When  je tente de la clôturer
         Then  une indication signale que la réservation est introuvable.

AC-01.5  Given la réservation est déjà terminée ou annulée
         When  je tente de la clôturer
         Then  ma demande est refusée et son statut ne change pas.
```

### US-02 — Donner un avis sur un prêt terminé

En tant qu'emprunteur, je veux noter le prêteur et éventuellement décrire mon expérience
après un prêt terminé afin d'aider les prochains emprunteurs à choisir.

```text
AC-02.1  Given je suis connecté, emprunteur d'une réservation terminée, et n'ai pas encore
               donné d'avis pour cette réservation
         When  je soumets une note entière de 1 à 5 et un commentaire facultatif de
               1 000 caractères maximum
         Then  mon avis est enregistré une seule fois pour cette réservation.

AC-02.2  Given je ne suis pas connecté
         When  je tente de publier un avis
         Then  ma demande est refusée et aucun avis n'est publié.

AC-02.3  Given je suis connecté mais ne suis pas l'emprunteur de la réservation
         When  je tente de publier un avis
         Then  ma demande est refusée et aucun avis n'est publié.

AC-02.4  Given la réservation est active ou annulée
         When  je tente de publier un avis
         Then  ma demande est refusée et aucun avis n'est publié.

AC-02.5  Given un avis existe déjà pour cette réservation
         When  je tente d'en publier un autre
         Then  ma demande est refusée et l'avis existant reste inchangé.

AC-02.6  Given la note n'est pas un entier compris entre 1 et 5, ou le commentaire dépasse
               1 000 caractères
         When  je soumets l'avis
         Then  ma demande est refusée et aucun avis n'est publié.

AC-02.7  Given la réservation n'existe pas
         When  je tente de publier un avis pour celle-ci
         Then  une indication signale que la réservation est introuvable.
```

### US-03 — Consulter la réputation d'un prêteur

En tant qu'utilisateur ou visiteur, je veux consulter la note moyenne, le nombre d'avis et
les avis associés à une annonce afin d'évaluer l'expérience des emprunteurs précédents.

```text
AC-03.1  Given une annonce a reçu des avis
         When  je consulte cette annonce, connecté ou non
         Then  je vois la note moyenne, le nombre d'avis, ainsi que chaque note, commentaire,
               nom affiché de l'auteur et date de publication.

AC-03.2  Given une annonce n'a encore reçu aucun avis
         When  je la consulte, connecté ou non
         Then  la réputation est indiquée comme indisponible et aucun avis n'est affiché.

AC-03.3  Given l'annonce consultée n'existe pas
         When  je tente de l'afficher
         Then  une indication signale qu'elle est introuvable.
```

## 5. Hors périmètre

- Modifier ou supprimer un avis après sa publication.
- Noter l'emprunteur par le prêteur (prévu en V2).
- Signaler ou modérer les avis.
- Répondre à un avis en tant que prêteur.
- Joindre des photos ou d'autres pièces aux avis.
- Noter plusieurs critères : le MVP utilise une note globale de 1 à 5.
- Clôturer automatiquement un prêt à sa date de fin : le prêteur le clôture explicitement.

## 6. Évaluation technique

### 6.1. Impacts par couche

| Couche | Impact |
|---|---|
| Base de données (tables, contraintes, migration) | Ajouter les avis liés à une réservation et à son emprunteur; garantir une seule note par réservation, une note entière de 1 à 5 et la longueur maximale du commentaire par des contraintes adaptées. La suppression d'une réservation supprime son avis; la suppression du matériel supprime déjà ses réservations. Ajouter une migration. |
| Modèle métier (règles, où elles sont vérifiées) | Ajouter les règles de publication et de clôture dans les services; calculer la moyenne et le nombre d'avis associés au prêteur / à l'annonce. |
| API (routes, codes de statut) | Ajouter les opérations de clôture et de dépôt d'avis, ainsi que la consultation publique de la réputation et des avis. |
| Autorisation (qui a le droit de quoi) | Le propriétaire du matériel clôture uniquement une réservation active; seul l'emprunteur connecté d'une réservation terminée peut publier un avis; la consultation est publique. |
| Frontend (écrans, formulaires) | Ajouter l'action de clôture pour le propriétaire, le formulaire d'avis après clôture, et l'affichage public de la note moyenne, du nombre et des avis (note, commentaire, nom affiché, date) sur l'annonce. |
| Prérequis absents de l'existant | Aucun modèle, dépôt, service, schéma ou route d'avis n'existe. Le statut `terminee` est prévu par le modèle, mais le service et le formulaire de réservation ne permettent actuellement pas de clôturer un prêt. La consultation des réservations est protégée par authentification; un affichage public des avis et de la réputation est à prévoir. |

### 6.2. Risques

- **Sécurité** : vérifier côté service que l'auteur est l'emprunteur et que le propriétaire agit bien sur son propre matériel; ne pas se fier à l'identité ou au rôle transmis par le formulaire.
- **Données existantes** : les réservations déjà au statut « terminée » à la mise en ligne sont éligibles à un avis; aucun avis antérieur n'est à reprendre.
- **Performance** : agréger le nombre et la moyenne sans charger inutilement tout l'historique; vérifier le coût d'affichage des avis sur les annonces.

### 6.3. Taille estimée

**M** — la feature touche la base, les règles métier, les opérations API authentifiées et publiques,
ainsi que plusieurs vues du frontend. La clôture du prêt est un prérequis fonctionnel à la
publication d'un avis.

## 7. Options et compromis

| Question | Option A | Option B | Décision et raison |
|---|---|---|---|
| Quand un avis devient-il possible ? | Après la clôture explicite par le prêteur | Dès que la date de fin est passée | Option A : seul le prêteur sait si le matériel a réellement été rendu; une date passée ne prouve pas que le prêt a eu lieu. |
| Où afficher la réputation ? | Sur l'annonce du matériel uniquement | Sur l'annonce et sur un profil public du prêteur | Option A : c'est là que l'emprunteur décide de réserver; il n'existe pas de profil public. Un profil est renvoyé au backlog. |
| Comment présenter la réputation ? | Moyenne et nombre d'avis, avec les notes/commentaires | Moyenne et nombre uniquement | Option A : afficher aussi chaque avis avec la note, le commentaire, le nom affiché de l'auteur et la date de publication; un commentaire invisible n'apporte pas de confiance. |
| Comment calculer la moyenne ? | À la consultation à partir des avis | Valeur agrégée maintenue lors de chaque publication | Option A : aucune donnée dupliquée à maintenir, et le volume d'avis par annonce restera faible. |

## 8. MVP et itérations suivantes

- **MVP** : US-01, US-02 et US-03; clôture explicite d'une réservation active par le
  propriétaire, avis unique de l'emprunteur après clôture, et consultation publique de la
  réputation sur l'annonce.
- **V2** : permettre au prêteur de noter l'emprunteur.
- **Plus tard / backlog** : profil public du prêteur, modération et signalement, réponse du
  prêteur, modification ou suppression d'avis, pièces jointes et notation multi-critères.

## 9. Questions ouvertes

- **Réservations déjà terminées** : elles sont éligibles à un avis après la mise en ligne.
- **Informations affichées pour chaque avis** : le nom affiché de l'auteur et la date de
  publication accompagnent la note et le commentaire.
- **Suppression** : un avis est supprimé avec sa réservation; la suppression du matériel
  supprime déjà ses réservations, et donc leurs avis.
