# Fiche modele - detection-fraude (foret du TP 3)

## Usage prevu
Signaler une transaction pour verification humaine. Le client recoit une raison et un contrefactuel.

## Usages exclus
Blocage definitif sans revue humaine (loi 09-08, art. 11). Octroi de credit.

## Donnees
transactions.csv, 5 000 lignes, 11,4 % de fraudes, version DVC du TP 4 (jeu v1, md5 6203c871).

## Performances (test, 1 250 transactions)
F1 0.8636 - precision 0.8769 - rappel 0.8507.

## Explicabilite
SHAP (TreeExplainer) par decision ; graphiques globaux journalises dans MLflow.
Variables les plus influentes : montant, puis anciennete, nuit, freq_24h.

## Equite (groupe A/B fictif du TP)
Fausses alertes : A 1,08 % ; B 2,13 %. Variable proxy identifiee : anciennete.

## Alternatives interpretables mesurees
Logistique + log(montant) : F1 0.8593. EBM : F1 0.8538.

## Limites connues

1. **L'explication locale depend de la version des donnees, pas seulement du modele.**
   Mesure sur ce projet : entre les jeux DVC v1 et v2, qui ne different que par un
   rechelonnement de `montant` a rangs identiques, F1, precision, rappel, importance MDI,
   importance par permutation, valeur de base SHAP (0.1153) et plages PDP sont **inchanges**,
   alors que la decision de Mme Benali passe de P = 0,8899 a P = 0,6738. Une explication
   individuelle n'est donc reproductible que si l'on fige aussi la version des donnees.

2. **LIME n'est pas stable.** Sur 5 graines, `montant` et `nuit` gardent leur signe, mais
   `anciennete` change de signe avec 500 voisins (-0,007 a +0,060) et `freq_24h` avec
   2 000 voisins (-0,037 a +0,012). Ne communiquer au client que les causes stables.

3. **Le substitut interpretable trompe sur les fraudes.** L'arbre de profondeur 3 reproduit
   92,1 % des decisions de la foret, mais seulement 56,9 % de ses fraudes : l'accord global
   est porte par la classe majoritaire. Ne pas presenter l'arbre comme « le modele ».

4. **La foret n'est pas monotone.** Sans contrainte, le risque remonte vers 45 mois
   d'anciennete, ce qui est indefendable face a un client. La version sous contrainte
   (F1 0,8527) est preferable en production malgre l'ecart de performance.

5. **Equite : disparite non corrigee.** Le modele ne voit jamais le groupe, mais les clients
   honnetes du groupe B subissent deux fois plus de fausses alertes (2,13 % contre 1,08 %),
   via `anciennete` qui sert de proxy. Aucune mitigation n'est appliquee a ce stade.

6. **Contrefactuels partiellement inactionnables.** « Payer de jour » (P 0,89 -> 0,098) est
   actionnable ; « avoir 92 mois d'anciennete » ne l'est pas. Ne jamais envoyer au client
   un contrefactuel portant sur une variable qu'il ne controle pas.

7. **Perimetre de validite.** 4 variables, 5 000 transactions synthetiques, aucune mesure de
   derive ni de saisonnalite. Un F1 anormalement haut (ex. 0,9323 a l'etape 7) doit etre
   traite comme un signal de fuite de donnees, pas comme une amelioration.

## Revue
Auteurs : HATIM TAJIMI (binome TP 8) - revue prevue dans 6 mois.
