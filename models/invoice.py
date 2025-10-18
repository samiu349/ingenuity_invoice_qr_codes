from odoo import models, fields, api
import qrcode
import base64
from io import BytesIO


def encode_tlv(tag, value):
    """Encode a single TLV field according to ZATCA spec"""
    value_bytes = value.encode('utf-8')
    return bytes([tag, len(value_bytes)]) + value_bytes


def generate_tlv_base64(seller_name, vat_number, timestamp, total, vat_total):
    """Generate Base64 encoded TLV string for ZATCA Phase 1"""
    tlv_bytes = b''.join([
        encode_tlv(1, seller_name or ''),
        encode_tlv(2, vat_number or ''),
        encode_tlv(3, timestamp or ''),
        encode_tlv(4, str(total or 0.0)),
        encode_tlv(5, str(vat_total or 0.0)),
    ])
    return base64.b64encode(tlv_bytes).decode('utf-8')


def generate_qr_code(value):
    """Generate QR code PNG and return as base64"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=8,
        border=4
    )
    qr.add_data(value)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")

    stream = BytesIO()
    img.save(stream, format="PNG")
    qr_img = base64.b64encode(stream.getvalue())
    return qr_img


class AccountMove(models.Model):
    _inherit = 'account.move'

    qr_image = fields.Binary("QR Code", compute='_generate_qr_code', store=True)
    qr_in_report = fields.Boolean('Display QRCode in Report?', default=True)

    @api.depends('partner_id', 'invoice_date', 'amount_total', 'amount_tax')
    def _generate_qr_code(self, silent_errors=False):
        """Generate ZATCA Phase 1 compliant QR code"""
        for move in self:
            move.qr_image = False  # Reset by default
            try:
                company = move.company_id
                supplier_name = company.name or ''
                vat_number = company.vat or ''
                vat_total = move.amount_tax or 0.0
                total = move.amount_total or 0.0

                # ZATCA requires ISO8601 format: YYYY-MM-DDTHH:MM:SSZ
                date_str = ''
                if move.invoice_date:
                    date_str = move.invoice_date.strftime('%Y-%m-%dT%H:%M:%SZ')

                # Generate TLV base64 string
                qr_value = generate_tlv_base64(
                    seller_name=supplier_name,
                    vat_number=vat_number,
                    timestamp=date_str,
                    total=total,
                    vat_total=vat_total
                )

                # Generate QR image from Base64 TLV
                qr_img = generate_qr_code(qr_value)
                move.qr_image = qr_img

            except Exception as e:
                if not silent_errors:
                    raise e

    def _get_report_base_filename(self):
        """Ensure QR code exists before printing"""
        for move in self:
            if not move.qr_image:
                move._generate_qr_code(silent_errors=True)
        return super()._get_report_base_filename()
