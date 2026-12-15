from odoo import models


class StockMove(models.Model):
    _inherit = "stock.move"

    def _get_report_description_picking(self):
        self.ensure_one()
        description = self.description_picking or ""
        stripped_description = self._strip_report_description_product_prefix(description)
        if stripped_description != description:
            return stripped_description
        return super()._get_report_description_picking()

    def _strip_report_description_product_prefix(self, description):
        self.ensure_one()
        if not description or self.env.context.get("display_default_code", True):
            return description

        full_name = self.product_id.with_context(display_default_code=True).display_name
        if full_name != self.product_id.display_name and description.startswith(full_name):
            return description.removeprefix(full_name).strip()
        return description
