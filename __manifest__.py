{
    "name": "Hide Product Reference",
    "version": "20.0.1.0.0",
    "category": "Bell Vision",
    "summary": "Hide product reference prefixes on customer reports",
    "description": """Retire la référence produit de la désignation sur les PDF clients
et sur le portail client. Ajoute une colonne Référence aux bons de commande
clients, aux bons de livraison, aux factures clients et aux avoirs clients.""",
    "author": "Ghoussais",
    "license": "LGPL-3",
    "depends": ["sale", "account", "stock"],
    "data": [
        "views/report_saleorder.xml",
        "views/report_invoice.xml",
        "views/report_deliveryslip.xml",
    ],
    "installable": True,
    "application": False,
}
