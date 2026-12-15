from odoo import Command
from odoo.tests import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestPortalReference(HttpCase):
    longMessage = False

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        product = cls.env["product.product"].create({
            "name": "Test",
            "default_code": "this_is_a_ref",
            "type": "service",
            "list_price": 100,
        })
        partner = cls.env["res.partner"].create({"name": "Portal Customer"})
        cls.order = cls.env["sale.order"].create({
            "partner_id": partner.id,
            "order_line": [Command.create({
                "product_id": product.id,
                "product_uom_qty": 1,
            })],
        })

    def _assert_portal_hides_reference(self):
        token = self.order._portal_ensure_token()
        response = self.url_open(
            f"/my/orders/{self.order.id}?access_token={token}",
            allow_redirects=False,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Test", response.text, "The portal did not render the product name")
        self.assertNotIn("this_is_a_ref", response.text, "The portal rendered the product reference")

    def test_quotation_hides_reference(self):
        self.assertEqual(self.order.state, "draft")
        self._assert_portal_hides_reference()

    def test_confirmed_order_hides_reference(self):
        self.order.action_confirm()
        self.assertEqual(self.order.state, "sale")
        self._assert_portal_hides_reference()

    def test_order_line_label_has_no_reference_prefix(self):
        labels = self.order._get_order_lines_to_report().mapped("label")
        self.assertEqual(len(labels), 1)
        self.assertNotIn("[this_is_a_ref]", labels[0])
