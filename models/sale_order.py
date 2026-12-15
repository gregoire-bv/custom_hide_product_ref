from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _get_order_lines_to_report(self):
        return super()._get_order_lines_to_report().with_context(display_default_code=False)


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    label = fields.Text(depends_context=("display_default_code",))
