# Utilisation de l'IA dans ce dépôt

Ce document explique comment j'ai utilisé l'IA pour les TP 1 à 6 et pour les features ajoutées
à GearShare (historique, recherche), ce que j'ai décidé, ce que j'ai vérifié, et où les agents
se sont trompés.

## Les outils

- **Claude** (assistant d'Anthropic), utilisé comme exécutant principal : il a écrit la plus
  grande partie du code, des tests, des scripts de vérification et des réponses, à partir de mes
  consignes. Il ne poussait rien lui-même : chaque commit et chaque push passaient par un script
  que je lançais.
- **GitHub Copilot** dans VS Code, avec le skill `fiche-feature` et les agents `planificateur` et
  `relecteur` du TP 6 : rédaction des fiches feature, des plans et revue des branches. Je tapais
  les prompts et je répondais à ses questions.

## Ma façon de travailler

1. **Avancer une étape à la fois.** Pour chaque TP, l'agent préparait une étape ; je lançais les
   vérifications (tests, commandes Docker), je contrôlais le résultat, puis on passait à la
   suivante.
2. **Prouver par une capture.** Les captures sous les consignes viennent de commandes que j'ai
   lancées sur ma machine ; quand une capture ne montrait pas le bon résultat, je l'ai refaite.
3. **Respecter l'énoncé à la lettre.** J'ai imposé que le texte du prof ne soit jamais modifié,
   que seules les réponses demandées soient ajoutées, et qu'elles soient placées sous leur
   consigne. Les premières versions de l'agent mettaient captures et réponses dans une section
   « Mon rendu » en fin de fichier, avec du contenu non demandé : je les ai fait reprendre.
4. **Décider moi-même.** Les choix suivants sont les miens : ne pas faire le TP 0 (optionnel),
   le niveau de détail des réponses, l'ajout de deux features après le TP 6 et le choix de
   celles-ci (historique et recherche, parmi celles du sujet), la validation des fiches et des
   plans avant tout code, et la fusion de chaque pull request.
5. **Garder une trace.** Pour les features : fiche et plan validés dans `docs/features/`, un
   commit par étape du plan, la revue du relecteur et les décisions prises sur chaque défaut dans
   la description des pull requests #1, #2 et #3.

## Où l'IA s'est trompée, et ce qui a été corrigé

| Situation | Erreur | Comment elle a été vue | Correction |
|---|---|---|---|
| TP 2 | Un fichier de test du prof (`test_health.py`) réécrit, et un nom de projet ajouté au compose | Ma demande de vérifier que rien du prof n'était modifié | Fichier restauré à l'identique, ajout retiré |
| TP 4, N+1 | Première mesure à 22 requêtes avant **et** après : le backend n'avait pas rechargé le code | Résultat incohérent avec la correction | Redémarrage du backend entre les deux mesures : 22 → 2 |
| TP 2 à 5 | Captures et réponses regroupées en fin de README, avec des textes non demandés | Ma relecture des README | Chaque capture et chaque réponse déplacée sous sa consigne, le reste retiré |
| TP 5 et 6 | Questions « Vérifiez votre compréhension » laissées sans réponse | Ma relecture | Réponses ajoutées sous chaque question |
| TP 5 | Une copie de document du TP 4 recopiée dans une ancienne version (21 items au lieu de 22) | Vérification fichier par fichier avant validation | Recopié à l'identique depuis la version finale |
| TP 6, étape 0 | `AGENTS.md` absent du commit : le `.gitignore` du dépôt l'ignore | Contrôle du journal des commits | Ajout forcé de ce seul fichier |
| TP 6, étape 3 | Copilot a écrit la fiche dans le projet du TP 1, sans utiliser le skill (VS Code ouvert sur le mauvais dossier) | Fiche hors template, qui contredisait les décisions du TP | Fiche écartée, dossier corrigé, fiche refaite avec le skill |
| TP 6, plan des avis | Le prérequis (clôturer un prêt) n'était pas la première étape, et les vérifications étaient vides | Checklist de l'étape 4 | Remarques renvoyées au planificateur, plan corrigé |
| TP 6, revue des avis | Le relecteur signale une relation manquante qui existe bien | Lecture de la ligne citée | Défaut écarté, raison écrite dans la PR #1 |
| Feature recherche | Le test « limite de 100 » ne créait que 3 objets | Revue par le relecteur | Test refait avec 105 objets |

## Ce que j'en retiens

- Un agent va vite, mais il **ajoute** volontiers ce qui n'est pas demandé : relire chaque fichier
  contre l'énoncé est ce qui m'a pris le plus de temps, et c'est ce qui a trouvé le plus d'erreurs.
- Le contexte décide de tout : ouvert sur le mauvais dossier, Copilot a produit un document
  plausible mais faux.
- La revue par un agent neuf a trouvé un vrai trou dans un test, mais aussi un faux positif : ses
  remarques se vérifient avant d'être appliquées.
