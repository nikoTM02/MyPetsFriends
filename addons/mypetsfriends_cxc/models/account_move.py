from odoo import models, fields, api


class AccountMove(models.Model):
    _inherit = 'account.move'

    cxc_pending_amount = fields.Monetary(
        string='Saldo pendiente',
        compute='_compute_cxc_fields',
        currency_field='currency_id',
    )

    cxc_overdue_days = fields.Integer(
        string='Días de mora',
        compute='_compute_cxc_fields',
    )

    cxc_days_until_due = fields.Integer(
        string='Días para vencer',
        compute='_compute_cxc_fields',
    )

    cxc_collection_status = fields.Selection(
        [
            ('paid', 'Pagada'),
            ('overdue', 'Vencida'),
            ('pending', 'Por vencer'),
            ('no_due_date', 'Sin vencimiento'),
        ],
        string='Estado de cobranza',
        compute='_compute_cxc_fields',
    )

    @api.depends(
        'amount_residual',
        'invoice_date_due',
        'move_type',
        'state',
    )
    def _compute_cxc_fields(self):
        hoy = fields.Date.context_today(self)

        for factura in self:
            factura.cxc_pending_amount = (
                factura.amount_residual
                if factura.move_type == 'out_invoice'
                else 0.0
            )

            factura.cxc_overdue_days = 0
            factura.cxc_days_until_due = 0

            if factura.amount_residual <= 0:
                factura.cxc_collection_status = 'paid'

            elif not factura.invoice_date_due:
                factura.cxc_collection_status = 'no_due_date'

            else:
                diferencia = (
                    factura.invoice_date_due - hoy
                ).days

                if diferencia < 0:
                    factura.cxc_overdue_days = abs(diferencia)
                    factura.cxc_collection_status = 'overdue'
                else:
                    factura.cxc_days_until_due = diferencia
                    factura.cxc_collection_status = 'pending'
