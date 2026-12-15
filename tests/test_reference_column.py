from lxml import html

from odoo import Command
from odoo.tests import tagged

from .test_hidden_reference import ReferenceReportCommon


@tagged("post_install", "-at_install")
class TestReferenceColumn(ReferenceReportCommon):
    def _render_order(self):
        return html.fromstring(self._render_html("sale.report_saleorder", self.order))

    def test_confirmed_order_has_reference_column(self):
        self.order.action_confirm()
        report = self._render_order()

        headers = report.xpath('//thead/tr/th[@name="th_reference"]')
        self.assertEqual(len(headers), 1)
        self.assertIn(headers[0].text_content().strip(), ("Reference", "Référence"))

        cells = report.xpath('//tr[@name="tr_product"]/td[@name="td_product_reference"]')
        self.assertEqual(len(cells), 1)
        self.assertEqual(cells[0].text_content().strip(), "this_is_a_ref")

    def test_quote_has_no_reference_column(self):
        for state in ("draft", "sent", "cancel"):
            with self.subTest(state=state):
                if state == "sent":
                    self.order.action_quotation_sent()
                elif state == "cancel":
                    self.order.action_cancel()
                self.assertEqual(self.order.state, state)

                report = self._render_order()
                self.assertFalse(report.xpath('//th[@name="th_reference"]'))
                self.assertFalse(report.xpath('//td[@name="td_product_reference"]'))
                self.assertNotIn("this_is_a_ref", report.text_content())

    def test_product_without_reference_renders_empty_cell(self):
        self.product.default_code = False
        self.order.action_confirm()
        report = self._render_order()

        cells = report.xpath('//tr[@name="tr_product"]/td[@name="td_product_reference"]')
        self.assertEqual(len(cells), 1)
        self.assertEqual(cells[0].text_content().strip(), "")

    def test_section_row_spans_reference_column(self):
        self.order.order_line = [Command.create({
            "display_type": "line_section",
            "name": "Section",
            "sequence": 1,
        })]
        self.order.action_confirm()
        report = self._render_order()

        headers = report.xpath('//thead/tr/th[@name="th_reference"]')
        self.assertEqual(len(headers), 1)
        table = headers[0].xpath("ancestor::table[1]")[0]
        columns = table.xpath("./thead/tr/th")
        sections = table.xpath('./tbody/tr[@name="tr_section"]')
        self.assertEqual(len(sections), 1)
        section = sections[0]
        section_names = section.xpath('./td[@name="td_section_name"]')
        self.assertEqual(len(section_names), 1)

        # The section total and optional line number occupy their own cells.
        self.assertEqual(
            int(section_names[0].get("colspan")),
            len(columns) - (len(section.xpath("./td")) - 1),
        )
