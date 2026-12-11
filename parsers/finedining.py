import re

from parsers.base import InvoiceParserStrategy


class FineDiningInvoiceParser(InvoiceParserStrategy):
    keywords = ["finediningandliving", "finedl.eu", "fine dining & living"]
    vendor_name = "Fine Dining & Living"
    currency = "EUR"

    # 604112 F2D: Cup 20cl straight blue Nova 8,50 188 PCS 4,57 7 4,25 799,02
    _product_re = re.compile(
        r"^(\d{6})\s+(.+?)\s+(\d{1,3}(?:\.\d{3})*,\d{2})\s+(\d+)\s+(?:PCS|SET)\s+"
        r"(\d{1,3}(?:\.\d{3})*,\d{2})\s+(\d+(?:,\d+)?)\s+"
        r"(\d{1,3}(?:\.\d{3})*,\d{2})\s+(\d{1,3}(?:\.\d{3})*,\d{2})$"
    )
    _invoice_re = re.compile(r"Invoice:\s*(VFA\d+)", re.IGNORECASE)
    _date_re = re.compile(r"^Date\s+(\d{2})/(\d{2})/(\d{2})\b", re.IGNORECASE)
    _payment_re = re.compile(r"Payment Terms\s+(\d+)\s+DAYS", re.IGNORECASE)
    _total_re = re.compile(
        r"^([\d.]+,\d{2})\s+[\d.]+,\d{2}\s+(?:[A-Z]\d+\s+-\s+\d+\s+)?[\d.]+,\d{2}\s+([\d.]+,\d{2})$"
    )
    _stop_re = re.compile(
        r"^(?:DEL\.|Order No|Ref\.|Item No|Fine Dining|Page\b|Invoice:|Date\b|Due Date|"
        r"Payment |Delivery |Amount |VAT |Please |General |If the |If payment|Backorder|"
        r"Herentalseweg|Customer:|MAGAZYN|MARMAT|UL[ .]|Poland|Belgi)",
        re.IGNORECASE,
    )

    def __init__(self):
        self.extracted_transport_cost = 0.0
        self.invoice_number = ""
        self.invoice_date = ""
        self.payment_days = 30

    def parse(self, page_text_list: list[str]) -> tuple[list[list], float]:
        products: list[list] = []
        pdf_total_amount = 0.0
        self.extracted_transport_cost = 0.0
        self.invoice_number = ""
        self.invoice_date = ""
        self.payment_days = 30
        open_row: list | None = None

        for line in page_text_list:
            clean_line = line.strip()
            if not clean_line:
                continue

            number = self._invoice_re.search(clean_line)
            if number and not self.invoice_number:
                self.invoice_number = number.group(1)
            if not self.invoice_date:
                dated = self._date_re.match(clean_line)
                if dated:
                    day, month, year = dated.groups()
                    self.invoice_date = f"20{year}-{month}-{day}"
            terms = self._payment_re.search(clean_line)
            if terms:
                self.payment_days = int(terms.group(1))

            total = self._total_re.match(clean_line)
            if total:
                pdf_total_amount = self._amount(total.group(2))
                open_row = None
                continue

            match = self._product_re.match(clean_line)
            if match:
                qty = int(match.group(4))
                value = self._amount(match.group(8))
                open_row = None
                if qty <= 0 or value <= 0:
                    continue
                open_row = [
                    "0000000000000",
                    f"F2-{match.group(1)}",
                    qty,
                    re.sub(r"\s+", " ", match.group(2)).strip(),
                    self._amount(match.group(7)),
                    self._amount(match.group(6)),
                    value,
                ]
                products.append(open_row)
                continue

            if open_row is not None and self._is_description_tail(clean_line):
                open_row[3] = re.sub(r"\s+", " ", f"{open_row[3]} {clean_line}").strip()
                continue
            open_row = None

        if pdf_total_amount == 0.0 and products:
            pdf_total_amount = round(sum(row[6] for row in products), 2)
        return products, pdf_total_amount

    def _is_description_tail(self, clean_line: str) -> bool:
        if self._stop_re.match(clean_line):
            return False
        if re.match(r"^\d{6}\b", clean_line):
            return False
        return True

    @staticmethod
    def _amount(text: str) -> float:
        return float(text.replace(".", "").replace(",", "."))
