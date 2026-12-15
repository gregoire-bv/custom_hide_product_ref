from odoo import models


HIDE_REFERENCE_REPORTS: frozenset[str] = frozenset({
    "sale.report_saleorder",
    "sale.report_saleorder_pro_forma",
    "account.report_invoice",
    "account.report_invoice_with_payments",
    "stock.report_deliveryslip",
})


class IrActionsReport(models.Model):
    _inherit = "ir.actions.report"

    def _get_rendering_context(self, report, docids, data) -> dict:
        values = super()._get_rendering_context(report, docids, data)
        if report.report_name not in HIDE_REFERENCE_REPORTS:
            return values

        docs = values["docs"]
        if docs._name == "account.move" and any(
            move.move_type in ("in_invoice", "in_refund") for move in docs
        ):
            return values

        values["docs"] = docs.with_context(display_default_code=False)
        return values
