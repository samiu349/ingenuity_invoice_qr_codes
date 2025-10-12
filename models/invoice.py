# -*- coding: utf-8 -*-
#############################################################################
#
#    Ingenuity Info
#
#    Copyright (C) 2023-TODAY Ingenuity Info(<https://ingenuityinfo.in>)
#    Author: Ingenuity Info(<https://ingenuityinfo.in>)
#
#############################################################################

from odoo import models, fields, api
import qrcode
import base64
from io import BytesIO


def generate_qr_code(value):
    """Helper function to generate QR code and return base64 image"""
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
    qr_in_report = fields.Boolean('Display QRCode in Report?')

    @api.depends('partner_id', 'invoice_date', 'amount_total', 'amount_tax')
    def _generate_qr_code(self, silent_errors=False):
        """Generate QR code when invoice data changes."""
        for move in self:
            move.qr_image = False  # Reset by default

            try:
                supplier_name = move.company_id.name or ''
                vat = move.company_id.vat or ''
                vat_total = str(move.amount_tax or 0.0)
                date = str(move.invoice_date or '')
                total = f"{move.currency_id.name or ''} {move.amount_total or 0.0}"

                # Construct content for QR
                qr_content = (
                    f"Seller name: {supplier_name}\n"
                    f"VAT Registration Number: {vat}\n"
                    f"Date: {date}\n"
                    f"Total with VAT: {total}\n"
                    f"VAT total: {vat_total}"
                )

                qr_img = generate_qr_code(qr_content)
                move.qr_image = qr_img

            except Exception as e:
                # In Odoo 18, silent_errors=True is passed during HTML rendering
                if not silent_errors:
                    raise e

    def _get_report_base_filename(self):
        # Odoo calls this before rendering report
        for move in self:
            if not move.qr_image:
                move._generate_qr_code(silent_errors=True)
        return super()._get_report_base_filename()
