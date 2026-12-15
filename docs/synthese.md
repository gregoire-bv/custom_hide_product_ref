# Synthèse du module `custom_hide_product_ref` (ODOO-001)

Version 20.0.1.0.0, décembre 2026. Ce document résume la demande, les choix faits, les incertitudes et ce qui reste à faire. Le mode d'emploi est dans le [README](../README.md).

## 1. La demande

Source : synthèse de la réunion du 11-12-2026, section 4, demande ODOO-001 « Personnalisation des références articles ».

- Garder les références internes dans Odoo, comme dans EBP.
- Ne pas laisser un prospect récupérer une référence constructeur sur un devis pour chercher le produit chez un concurrent.
- Dissocier la référence de la désignation et l'afficher dans une colonne dédiée sur certains documents.
- Garder la référence utilisable pour la recherche, l'historique des ventes et les statistiques.

| Document | Attendu dans la synthèse | Réalisé |
| --- | --- | --- |
| Fiche produit, interface interne | Référence visible | Inchangé |
| Devis client | Référence masquée | Fait, sans colonne |
| Bon de commande client | Colonne dédiée, « à confirmer » | Fait, colonne (hypothèse) |
| Bon de livraison | Colonne dédiée | Fait |
| Facture | Colonne dédiée | Fait |
| Avoir | « À préciser » | Fait, comme la facture (hypothèse) |
| Commande fournisseur | Visible, présentation à préciser | Inchangée |

Ajout hors synthèse, demandé en cours de route : le portail client (devis et commandes consultés en ligne) masque aussi la référence, car c'est le principal chemin par lequel un prospect pouvait la récupérer.

## 2. Choix faits

| Choix | Raison |
| --- | --- |
| Module sans réglage, actif dès l'installation | Demande de l'utilisateur ; un réglage par société, rapport ou produit pourra s'ajouter plus tard |
| Règle « tout sauf factures » abandonnée au profit du tableau ci-dessus | La synthèse demande une colonne dédiée, pas seulement la conservation du préfixe |
| Masquage par contexte au rendu (`display_default_code=False`), pour une liste fixe de rapports | Les rapports de vente et de facture impriment `line.label`, calculé selon ce contexte ; aucun gabarit à copier |
| Colonne ajoutée par héritage QWeb de `sale`, `account` et `stock` | Un changement de mise en page ne peut pas passer par le contexte |
| Devis distingué de la commande par l'état (`sale` = commande) | Les deux partagent le même rapport |
| Dépendances limitées à `sale`, `account`, `stock` | Pas de réglage, donc pas de groupe `base_module` |
| Nom du module `custom_hide_product_ref`, choisi par l'utilisateur | Cohérence dépôt, dossier et nom technique, même si le module fait aussi la colonne |
| Code écrit par Codex, tests lancés et vérifiés par Claude | Consigne de répartition du travail ; le sandbox de Codex ne joint pas PostgreSQL |

Décisions prises en cours de route :
- Surcharge de `stock.move._get_report_description_picking` : la description d'un mouvement de livraison est un texte enregistré `[ref] Nom` que le rapport retire en le comparant au nom d'affichage ; le contexte masqué faisait échouer la comparaison.
- Redéfinition de `sale.order.line.label` avec `depends_context("display_default_code")` : évite qu'un cache partagé réaffiche la référence dans une même transaction. Cela étend un champ d'Odoo depuis le module.
- Les gabarits de livraison terminée sont corrigés pour ne pas réimprimer `[ref] Nom` dans la description.

## 3. Incertitudes à lever avec la direction

1. Le bon de commande client doit-il montrer la référence en colonne ? La synthèse dit « à confirmer » ; le module l'affiche.
2. L'avoir suit-il la facture ? La synthèse dit « à préciser » ; le module l'affiche.
3. La commande fournisseur doit-elle changer de présentation ? « À préciser » ; elle reste native, avec `[ref]` dans le nom.
4. Le portail doit-il aussi masquer la référence sur une commande confirmée ? Le module la masque pour les devis et les commandes.
5. Le libellé « Référence » de la colonne se confond avec le champ « Référence » de la facture (`o.ref`) : un autre nom (« Réf. article ») est à envisager.
6. Les documents EBP de référence que la direction doit fournir n'ont pas été comparés : la mise en page n'est pas validée visuellement.
7. Les factures et avoirs relèvent de la conformité comptable : le rendu est à faire valider.

## 4. Limites connues et non traités

| Sujet | Effet |
| --- | --- |
| Lot de factures mêlant clients et fournisseurs | Le préfixe reste sur tout le lot ; imprimer séparément |
| Reçus clients (`out_receipt`) | Le préfixe disparaît sans colonne |
| Reçus d'achat (`in_receipt`) | Le préfixe est masqué |
| Tableau des reliquats de la livraison | Préfixe masqué, pas de colonne |
| Description de livraison après renommage du produit, changement de langue ou kit mrp | Le préfixe peut rester ou apparaître en double |
| Description saisie à la main contenant une référence | Non modifiée |
| Pièces jointes et PDF déjà envoyés avant l'installation | Gardent leur ancienne version |
| E-mails, interface, XML Factur-X | Inchangés |
| Bon de livraison imprimé pour une réception ou un transfert interne | Masquage et colonne appliqués aussi |
| Autres rapports (ordre de fabrication, inventaire, opérations internes) | Hors liste, inchangés |

Cas sans test automatique : pro forma de vente, lignes combo et sections repliées du bon de commande, facture avec prix ou composition repliés, facture avec remise visible, livraison avec colis ou kit, rendu dans d'autres langues que le français et l'anglais.

## 5. Ce qui pourrait être fait

- **Réglage** par société ou par rapport, si la direction veut un autre comportement selon le document ou le client.
- **Colonne** sur la commande fournisseur, le reçu client et le tableau des reliquats, selon les réponses de la direction.
- **Traitement par facture** dans un lot mixte, plutôt que par lot.
- **Tests complémentaires** pour les cas listés au paragraphe 4.
- **Rendu validé visuellement** par comparaison avec les documents EBP, avec des PDF réels générés sur une base de test.
- **Documents dans d'autres langues** : ajouter les fichiers de traduction nécessaires.
- **Catégorie « Bell Vision »** dans le manifeste, avec les autres modules BV.

## 6. État du dépôt

- Branche `20.0`, 8 commits locaux (dont le commit initial).
- Dernier passage de la suite : 28 tests du module, 0 échec, 0 erreur.
- Revue finale par un relecteur indépendant : aucun constat critique ; un constat important (traduction) corrigé.
- Pas encore poussé sur le serveur au moment de la rédaction.
