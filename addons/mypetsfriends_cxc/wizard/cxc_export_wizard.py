
import io
import json

import xlsxwriter

from odoo import models, fields
from odoo.exceptions import AccessError


class CxcExportWizard(models.TransientModel):
    _name = 'mypetsfriends.cxc.export.wizard'
    _description = 'Exportar reporte de Cuentas por Cobrar'

    archivo = fields.Binary(
        string='Archivo Excel',
        readonly=True
    )

    nombre_archivo = fields.Char(
        string='Nombre del archivo',
        readonly=True
    )

    filtros_json = fields.Text(
        string='Filtros',
        default='{}'
    )

    vista = fields.Selection(
        [
            ('detalle', 'Detalle por factura'),
            ('cliente', 'Agrupar por cliente'),
            ('vendedor', 'Agrupar por vendedor'),
        ],
        string='Vista del reporte',
        default='detalle',
        required=True
    )

    def generar_excel(self):
        self.ensure_one()

        usuario = self.env.user

        tiene_acceso = (
            usuario.has_group('base.group_system')
            or usuario.has_group(
                'mypetsfriends_cxc.group_cxc_manager'
            )
            or usuario.has_group(
                'mypetsfriends_cxc.group_cxc_seller'
            )
            or usuario.has_group(
                'mypetsfriends_cxc.group_cxc_billing'
            )
        )

        if not tiene_acceso:
            raise AccessError(
                'No tienes permiso para exportar reportes '
                'de Cuentas por Cobrar.'
            )

        filtros = json.loads(self.filtros_json or '{}')

        dashboard = self.env[
            'mypetsfriends.cxc.dashboard'
        ]

        resultado = dashboard.obtener_reporte(
            filtros,
            self.vista
        )

        registros = resultado['registros']

        salida = io.BytesIO()

        libro = xlsxwriter.Workbook(
            salida,
            {'in_memory': True}
        )

        hoja = libro.add_worksheet('Cuentas por Cobrar')

        encabezado = libro.add_format({
            'bold': True,
            'bg_color': '#D9EAF7',
            'border': 1,
            'align': 'center',
        })

        texto = libro.add_format({
            'border': 1,
        })

        numero = libro.add_format({
            'border': 1,
            'num_format': '#,##0.00',
        })

        if self.vista == 'detalle':
            columnas = [
                'Factura',
                'Cliente',
                'Vendedor',
                'Fecha de emisión',
                'Fecha de vencimiento',
                'Moneda',
                'Total',
                'Saldo pendiente',
                'Estado',
            ]

            for columna, titulo in enumerate(columnas):
                hoja.write(0, columna, titulo, encabezado)

            for fila, registro in enumerate(registros, start=1):
                valores = [
                    registro['factura'],
                    registro['cliente'],
                    registro['vendedor'],
                    registro['fecha_emision'],
                    registro['fecha_vencimiento'],
                    registro['moneda'],
                    registro['total'],
                    registro['saldo_pendiente'],
                    registro['estado'],
                ]

                for columna, valor in enumerate(valores):
                    formato = (
                        numero
                        if columna in (6, 7)
                        else texto
                    )

                    hoja.write(fila, columna, valor, formato)

        else:
            columnas = [
                'Nombre',
                'Moneda',
                'Cantidad de facturas',
                'Saldo pendiente',
            ]

            for columna, titulo in enumerate(columnas):
                hoja.write(0, columna, titulo, encabezado)

            for fila, registro in enumerate(registros, start=1):
                valores = [
                    registro['nombre'],
                    registro['moneda'],
                    registro['facturas'],
                    registro['saldo_pendiente'],
                ]

                for columna, valor in enumerate(valores):
                    formato = (
                        numero
                        if columna == 3
                        else texto
                    )

                    hoja.write(fila, columna, valor, formato)

        hoja.freeze_panes(1, 0)

        hoja.autofilter(
            0,
            0,
            max(len(registros), 1),
            len(columnas) - 1
        )

        for columna in range(len(columnas)):
            hoja.set_column(columna, columna, 20)

        libro.close()

        salida.seek(0)

        nombre = f'reporte_cxc_{self.vista}.xlsx'

        contenido_excel = salida.read()

        # Crear el archivo adjunto
        adjunto = self.env['ir.attachment'].with_context(
            image_no_postprocess=True
        ).create({
            'name': nombre,
            'type': 'binary',
            'raw': contenido_excel,
            'res_model': self._name,
            'res_id': self.id,
            'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        })

        salida.close()

        print("DEBUG EXCEL - Adjunto creado:", adjunto.id)

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{adjunto.id}?download=true',
            'target': 'self',
        }
