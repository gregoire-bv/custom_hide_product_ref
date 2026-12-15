from types import SimpleNamespace

from lxml import html

from odoo import Command
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


class ReferenceReportCommon(AccountTestInvoicingCommon):
    # Keep assertion failures readable when the rendered HTML contains the code.
    longMessage = False

    @classmethod
    def get_default_groups(cls):
        return super().get_default_groups() | cls.quick_ref("sales_team.group_sale_manager")

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product = cls.env["product.product"].create({
            "name": "Test",
            "default_code": "this_is_a_ref",
            "type": "consu",
            "is_storable": True,
            "list_price": 100,
        })
        cls.order = cls.env["sale.order"].create({
            "partner_id": cls.partner_a.id,
            "order_line": [Command.create({
                "product_id": cls.product.id,
                "product_uom_qty": 1,
            })],
        })
        cls.reports = cls.env["ir.actions.report"]

    def _render_html(self, report_name, docs):
        html, _format = self.reports._render_qweb_html(report_name, docs.ids)
        return html.decode("utf-8")


@tagged("post_install", "-at_install")
class TestHiddenReference(ReferenceReportCommon):
    def _assert_hidden_reference(self, report_name, docs):
        html = self._render_html(report_name, docs)
        self.assertIn("Test", html, f"{report_name} did not render the product name")
        self.assertNotIn("this_is_a_ref", html, f"{report_name} rendered this_is_a_ref")

    def test_quote_has_no_reference_prefix(self):
        self._assert_hidden_reference("sale.report_saleorder", self.order)

    def test_invoice_has_no_reference_prefix(self):
        invoice = self._create_invoice_one_line(product_id=self.product, post=True)
        rendered_html = self._render_html("account.report_invoice", invoice)
        self.assertNotIn("[this_is_a_ref]", rendered_html)
        report = html.fromstring(rendered_html)
        descriptions = report.xpath('//td[@name="account_invoice_line_name"]')
        self.assertEqual(len(descriptions), 1)
        description = descriptions[0].text_content()
        self.assertIn("Test", description)
        self.assertNotIn("this_is_a_ref", description)

    def test_delivery_slip_has_no_reference_prefix(self):
        self.order.action_confirm()
        picking = self.order.picking_ids
        self.assertEqual(len(picking), 1)

        rendered_html = self._render_html("stock.report_deliveryslip", picking)
        self.assertNotIn("[this_is_a_ref]", rendered_html)
        report = html.fromstring(rendered_html)
        descriptions = report.xpath(
            '//table[@name="stock_move_table"]/tbody/tr/td[span[normalize-space(.)="Test"]]'
        )
        self.assertEqual(len(descriptions), 1)
        self.assertNotIn("this_is_a_ref", descriptions[0].text_content())

    def test_vendor_bill_keeps_reference(self):
        bill = self._create_invoice_one_line(
            move_type="in_invoice", product_id=self.product, post=True,
        )
        html = self._render_html("account.report_invoice", bill)
        self.assertIn("[this_is_a_ref]", html, "The vendor bill lost its reference prefix")

    def test_unlisted_report_keeps_reference(self):
        report = SimpleNamespace(report_name="example.unlisted_report", model="sale.order")
        values = self.reports._get_rendering_context(report, self.order.ids, {})
        self.assertTrue(values["docs"].env.context.get("display_default_code", True))
