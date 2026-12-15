{
    "name": "Hide Product Reference",
    "version": "20.0.1.0.0",
    "category": "Sales/Sales",
    "summary": "Hide product reference prefixes on customer reports",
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
