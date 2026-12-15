# Références produit sur les documents

Le module `custom_hide_product_ref` répond à la demande ODOO-001 de Bell Vision pour Odoo 20.0 : un prospect ne doit pas retrouver une référence constructeur sur un devis, mais les références restent utilisables en interne et sur les documents de gestion. Il dépend de `sale`, `account` et `stock`.

## Besoin

Par défaut, Odoo affiche la référence interne devant la désignation, par exemple `[BE342ZE] Ordinateur portable professionnel`. Le module sépare les deux : la désignation est imprimée seule et la référence a sa propre colonne sur certains documents.

## Comportement

Le module n'a aucun réglage. Il est actif dès l'installation.

| Document | Désignation | Colonne « Reference » |
| --- | --- | --- |
| Devis client (brouillon, envoyé, annulé) | Sans référence | Non |
| Bon de commande client (confirmé) | Sans référence | Oui |
| Bon de livraison, avant et après validation | Sans référence | Oui |
| Facture client | Sans référence | Oui |
| Avoir client | Sans référence | Oui |
| Facture fournisseur | Inchangée | Non |
| Commande fournisseur | Inchangée | Non |
| Portail client (devis et commandes) | Sans référence | Non |
| Fiche produit, recherche, interface interne, e-mails | Inchangés | Non |

Le masquage s'applique au PDF et à l'aperçu HTML des rapports `sale.report_saleorder`, `sale.report_saleorder_pro_forma`, `account.report_invoice`, `account.report_invoice_with_payments` et `stock.report_deliveryslip`. La liste figure dans `HIDE_REFERENCE_REPORTS` (`models/ir_actions_report.py`). Une cellule de référence reste vide si le produit n'en a pas. La référence reste disponible pour la recherche, l'historique des ventes et les statistiques.

Le catalogue `i18n/fr.po` traduit l'en-tête « Reference » en « Référence ».

## Fonctionnement technique

- Une surcharge de `ir.actions.report._get_rendering_context` pose le contexte `display_default_code=False` sur les documents des rapports listés. Les rapports de vente et de facture impriment `line.label`, un champ calculé selon ce contexte. Aucun gabarit n'est copié pour le masquage.
- `sale.order._get_order_lines_to_report` applique ce contexte aux lignes affichées dans le portail et le rapport de vente. La dépendance de `sale.order.line.label` à `display_default_code` distingue les libellés avec et sans référence dans le cache Odoo.
- La description d'un mouvement de livraison est un texte enregistré qui commence par `[ref] Nom`. `stock.move._get_report_description_picking` et `_strip_report_description_product_prefix` en retirent le préfixe, que le rapport natif ne reconnaît plus quand le contexte est actif.
- Des héritages QWeb ajoutent la colonne dans `views/report_saleorder.xml`, `views/report_invoice.xml` et `views/report_deliveryslip.xml`, et ajustent les `colspan` des sections, notes et combos.

## Installation

Ajoutez `custom-addons` aux chemins d'extensions, actualisez la liste des applications en mode développeur, retirez le filtre « Applications » puis installez « Hide Product Reference ». Sur Odoo.sh, placez le module dans le dépôt de la branche 20.0.

## Limites

- Un lot de rapports de facture qui mélange factures clients et fournisseurs garde les références pour tout le lot. Imprimez-les séparément.
- Une description saisie à la main sur une ligne de livraison qui contient une référence n'est pas modifiée.
- L'avoir et le bon de commande suivent les hypothèses de la conception, à confirmer par la direction.
- Les masques de numérotation et la remise à zéro des compteurs relèvent de `custom_document_sequence`.

## Tests

Depuis la racine du dépôt Odoo, avec PostgreSQL sur le port 5433 et un rôle autorisé à créer une base :

```bash
(
  createdb -p 5433 odoo20_hpr_test || exit
  trap 'dropdb -p 5433 odoo20_hpr_test' EXIT
  PYTHONDONTWRITEBYTECODE=1 .venv-odoo20-py312/bin/python odoo-bin \
    --addons-path=addons,custom-addons --db_port=5433 --http-port=8079 \
    -d odoo20_hpr_test -i custom_hide_product_ref --without-demo \
    --stop-after-init --test-enable --test-tags /custom_hide_product_ref
)
```

Les tests couvrent le masquage sur le devis, la facture et la livraison, les cas où la référence reste visible, la présence et l'absence de la colonne selon le document et l'état, les cellules vides, la cohérence des largeurs de lignes et les livraisons terminées avec ou sans lots.

## Historique

- 20.0.1.0.0 : première version (ODOO-001).
