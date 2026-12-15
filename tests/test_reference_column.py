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

    def _render_invoice(self, invoice):
        return html.fromstring(self._render_html("account.report_invoice", invoice))

    def _assert_invoice_reference_column(self, report):
        headers = report.xpath('//thead/tr/th[@name="th_reference"]')
        self.assertEqual(len(headers), 1)
        self.assertIn(headers[0].text_content().strip(), ("Reference", "Référence"))

        cells = report.xpath('//tbody/tr/td[@name="td_product_reference"]')
        self.assertEqual(len(cells), 1)
        self.assertEqual(cells[0].text_content().strip(), "this_is_a_ref")

    def test_customer_invoice_has_reference_column(self):
        invoice = self._create_invoice_one_line(product_id=self.product, post=True)
        self._assert_invoice_reference_column(self._render_invoice(invoice))

    def test_credit_note_has_reference_column(self):
        invoice = self._create_invoice_one_line(product_id=self.product, post=True)
        credit_note = invoice._reverse_moves([{"invoice_date": invoice.invoice_date}])
        credit_note.action_post()
        self.assertEqual(credit_note.move_type, "out_refund")

        self._assert_invoice_reference_column(self._render_invoice(credit_note))

    def test_vendor_bill_has_no_reference_column(self):
        bill = self._create_invoice_one_line(
            move_type="in_invoice", product_id=self.product, post=True,
        )
        report = self._render_invoice(bill)

        self.assertFalse(report.xpath('//th[@name="th_reference"]'))
        self.assertFalse(report.xpath('//td[@name="td_product_reference"]'))

    def test_invoice_without_reference_renders_empty_cell(self):
        self.product.default_code = False
        invoice = self._create_invoice_one_line(product_id=self.product, post=True)
        report = self._render_invoice(invoice)

        cells = report.xpath('//tbody/tr/td[@name="td_product_reference"]')
        self.assertEqual(len(cells), 1)
        self.assertEqual(cells[0].text_content().strip(), "")

    def test_invoice_section_note_rows_render(self):
        invoice = self._create_invoice(
            invoice_line_ids=[
                Command.create({"display_type": "line_section", "name": "Section", "sequence": 1}),
                self._prepare_invoice_line(product_id=self.product, sequence=2),
                Command.create({"display_type": "line_note", "name": "Invoice note", "sequence": 3}),
            ],
            post=True,
        )
        report = self._render_invoice(invoice)

        headers = report.xpath('//thead/tr/th[@name="th_reference"]')
        self.assertEqual(len(headers), 1)
        table = headers[0].xpath("ancestor::table[1]")[0]
        header_width = sum(int(cell.get("colspan", "1")) for cell in table.xpath("./thead/tr/th"))
        rows = table.xpath("./tbody/tr")
        self.assertEqual(len(rows), 3)
        for row, expected_text in zip(rows, ("Section", "this_is_a_ref", "Invoice note")):
            with self.subTest(line=expected_text):
                self.assertIn(expected_text, row.text_content())
                # The mobile section cell duplicates the desktop section cell.
                cells = [cell for cell in row.xpath("./td") if "d-md-none" not in cell.classes]
                self.assertEqual(sum(int(cell.get("colspan", "1")) for cell in cells), header_width)
