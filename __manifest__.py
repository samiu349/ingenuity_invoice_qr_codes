# -*- coding: utf-8 -*-
#############################################################################
#
#    Ingenuity Info
#
#    Copyright (C) 2023-TODAY Ingenuity Info(<https://ingenuityinfo.in>)
#    Author: Ingenuity Info(<https://ingenuityinfo.in>)
#
#############################################################################
{
    'name': "QR Code on Invoice",
    'author': "Ingenuity Info",
    'category': 'Accounting',
    'summary': "Generate QR Code on Invoices (visible in form and PDF report).",
    'website': "https://ingenuityinfo.in",
    'company': 'Ingenuity Info',
    'maintainer': 'Ingenuity Info',
    'version': '1.0',
    'license': "AGPL-3",
    'depends': ['account'],
    'data': [
        'views/qr_code_invoice_view.xml',
        'report/account_invoice_report_template.xml',
    ],
    'images': ['static/description/Banner.gif'],
    'installable': True,
    'application': False,
}
