from odoo import models


class StockMove(models.Model):
    _inherit = "stock.move"

    def _get_report_description_picking(self):
        self.ensure_one()
        if self.env.context.get("display_default_code", True):
            return super()._get_report_description_picking()

        description = self.description_picking or ""
        full_name = self.product_id.with_context(display_default_code=True).display_name
        if description.startswith(full_name):
            return description.removeprefix(full_name).strip()

        return super()._get_report_description_picking()
