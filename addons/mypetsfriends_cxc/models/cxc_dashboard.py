from odoo import models, fields, api
from odoo.exceptions import AccessError

class CxcDashboard(models.AbstractModel):
    _name = 'mypetsfriends.cxc.dashboard'
    _description = 'Indicadores de Cuentas por Cobrar'

    def _verificar_acceso_cxc(self):
        usuario = self.env.user

        es_administrador = usuario.has_group('base.group_system')
        es_gerente = usuario.has_group(
            'mypetsfriends_cxc.group_cxc_manager'
        )
        es_vendedor = usuario.has_group(
            'mypetsfriends_cxc.group_cxc_seller'
        )
        es_facturacion = usuario.has_group(
            'mypetsfriends_cxc.group_cxc_billing'
        )

        if not (
            es_administrador
            or es_gerente
            or es_vendedor
            or es_facturacion
        ):
            raise AccessError(
                'No tienes permiso para acceder al módulo de '
                'Cuentas por Cobrar.'
            )

        return es_administrador, es_gerente, es_facturacion

    @api.model
    def obtener_vendedores(self):
        self._verificar_acceso_cxc()

        grupos_ids = [
            self.env.ref(
                'mypetsfriends_cxc.group_cxc_seller'
            ).id,
            self.env.ref(
                'mypetsfriends_cxc.group_cxc_manager'
            ).id,
            self.env.ref(
                'base.group_system'
            ).id,
        ]

        usuarios = self.env['res.users'].sudo().search([
            ('active', '=', True),
            ('share', '=', False),
            ('group_ids', 'in', grupos_ids),
        ], order='name')

        return [
            {
                'id': usuario.id,
                'name': usuario.name,
            }
            for usuario in usuarios
        ]

    @api.model
    def obtener_monedas(self):
        self._verificar_acceso_cxc()

        monedas = self.env['res.currency'].sudo().search(
            [('active', '=', True)],
            order='name'
        )

        return [
            {
                'id': moneda.id,
                'name': moneda.name,
                'symbol': moneda.symbol,
            }
            for moneda in monedas
        ]

    def _obtener_facturas_filtradas(self, filtros=None):
        filtros = filtros or {}
        es_administrador, es_gerente, es_facturacion = (
            self._verificar_acceso_cxc()
        )
        hoy = fields.Date.context_today(self)

        dominio = [
            ('move_type', '=', 'out_invoice'),
            ('state', '=', 'posted'),
        ]

        # Buscar por cliente o número de factura
        busqueda = filtros.get('busqueda')
        if busqueda:
            dominio += [
                '|',
                ('partner_id.name', 'ilike', busqueda),
                ('name', 'ilike', busqueda),
            ]

        # Filtrar por vendedor
        vendedor_id = filtros.get('vendedor_id')
        if vendedor_id:
            dominio.append(
                ('invoice_user_id', '=', int(vendedor_id))
            )

        # Filtrar por fecha de emisión
        if filtros.get('fecha_desde'):
            dominio.append(
                ('invoice_date', '>=', filtros['fecha_desde'])
            )

        if filtros.get('fecha_hasta'):
            dominio.append(
                ('invoice_date', '<=', filtros['fecha_hasta'])
            )

        # Filtrar por fecha de vencimiento
        if filtros.get('vencimiento_desde'):
            dominio.append(
                ('invoice_date_due', '>=', filtros['vencimiento_desde'])
            )

        if filtros.get('vencimiento_hasta'):
            dominio.append(
                ('invoice_date_due', '<=', filtros['vencimiento_hasta'])
            )

        # Filtrar por moneda
        moneda_id = filtros.get('moneda_id')
        if moneda_id:
            dominio.append(
                ('currency_id', '=', int(moneda_id))
            )

        # El vendedor solamente puede consultar sus propias facturas.
        if not (
            es_administrador or es_gerente or es_facturacion
        ):
            dominio.append(
                ('invoice_user_id', '=', self.env.uid)
            )

        facturas = self.env['account.move'].search(
            dominio,
            order='invoice_date desc, name desc'
        )

        # Clasificar las facturas por estado de cobranza
        estado = filtros.get('estado', 'todos')
        facturas_filtradas = self.env['account.move']

        for factura in facturas:
            saldo = factura.amount_residual
            vencimiento = factura.invoice_date_due

            if saldo <= 0:
                estado_factura = 'pagada'
            elif not vencimiento:
                estado_factura = 'sin_vencimiento'
            elif vencimiento < hoy:
                estado_factura = 'vencida'
            else:
                estado_factura = 'por_vencer'

            if estado == 'todos' or estado == estado_factura:
                facturas_filtradas |= factura

        return facturas_filtradas

    @staticmethod
    def _nombre_estado(factura, hoy):
        if factura.amount_residual <= 0:
            return 'Pagada'

        if not factura.invoice_date_due:
            return 'Sin vencimiento'

        if factura.invoice_date_due < hoy:
            return 'Vencida'

        return 'Por vencer'

    @staticmethod
    def _nombre_vendedor(factura):
        return (
            factura.invoice_user_id.name
            if factura.invoice_user_id
            else 'Sin vendedor'
        )

    @staticmethod
    def _nombre_fecha(fecha):
        return str(fecha) if fecha else ''

    @staticmethod
    def _datos_moneda(factura):
        return factura.currency_id.name or ''

    @staticmethod
    def _agregar_grupo(grupos, clave, nombre, moneda):
        if clave not in grupos:
            grupos[clave] = {
                'nombre': nombre,
                'moneda': moneda,
                'facturas': 0,
                'saldo_pendiente': 0.0,
            }

        return grupos[clave]

    @staticmethod
    def _acumular_grupo(grupo, factura):
        grupo['facturas'] += 1
        grupo['saldo_pendiente'] += factura.amount_residual

    @api.model
    def obtener_indicadores(self, filtros=None):
        filtros = filtros or {}
        hoy = fields.Date.context_today(self)

        facturas = self._obtener_facturas_filtradas(filtros)

        pendientes = facturas.filtered(
            lambda factura: factura.amount_residual > 0
        )

        total_por_cobrar = sum(
            pendientes.mapped('amount_residual')
        )

        total_vencido = 0.0
        total_por_vencer = 0.0
        dias_mora = []
        clientes_con_saldo = set()

        for factura in pendientes:
            clientes_con_saldo.add(factura.partner_id.id)

            if factura.invoice_date_due:
                diferencia = (
                    factura.invoice_date_due - hoy
                ).days

                if diferencia < 0:
                    total_vencido += factura.amount_residual
                    dias_mora.append(abs(diferencia))
                else:
                    total_por_vencer += factura.amount_residual

        promedio_mora = (
            sum(dias_mora) / len(dias_mora)
            if dias_mora else 0
        )

        return {
            'total_por_cobrar': total_por_cobrar,
            'total_vencido': total_vencido,
            'total_por_vencer': total_por_vencer,
            'facturas_pendientes': len(pendientes),
            'clientes_con_saldo': len(clientes_con_saldo),
            'dias_promedio_mora': round(promedio_mora, 2),
        }

    @api.model
    def obtener_reporte(self, filtros=None, vista='detalle'):
        filtros = filtros or {}
        hoy = fields.Date.context_today(self)

        facturas = self._obtener_facturas_filtradas(filtros)
        registros = []

        # Vista 1: detalle de facturas
        if vista == 'detalle':
            for factura in facturas:
                registros.append({
                    'factura_id': factura.id,
                    'factura': factura.name or '',
                    'cliente': factura.partner_id.name or '',
                    'vendedor': self._nombre_vendedor(factura),
                    'fecha_emision': self._nombre_fecha(
                        factura.invoice_date
                    ),
                    'fecha_vencimiento': self._nombre_fecha(
                        factura.invoice_date_due
                    ),
                    'moneda': self._datos_moneda(factura),
                    'total': factura.amount_total,
                    'saldo_pendiente': factura.amount_residual,
                    'estado': self._nombre_estado(factura, hoy),
                })

        # Las vistas agrupadas consideran solamente saldos pendientes
        elif vista in ('cliente', 'vendedor'):
            pendientes = facturas.filtered(
                lambda factura: factura.amount_residual > 0
            )

            grupos = {}

            for factura in pendientes:
                moneda = self._datos_moneda(factura)

                if vista == 'cliente':
                    identificador = factura.partner_id.id
                    nombre = factura.partner_id.name or 'Sin cliente'
                else:
                    identificador = (
                        factura.invoice_user_id.id
                        if factura.invoice_user_id else 0
                    )
                    nombre = self._nombre_vendedor(factura)

                # Separar monedas para no sumar importes diferentes
                clave = (identificador, moneda)

                grupo = self._agregar_grupo(
                    grupos,
                    clave,
                    nombre,
                    moneda
                )

                self._acumular_grupo(grupo, factura)

            for (identificador, moneda), grupo in grupos.items():
                registros.append({
                    'grupo_id': identificador,
                    'nombre': grupo['nombre'],
                    'moneda': moneda,
                    'facturas': grupo['facturas'],
                    'saldo_pendiente': grupo['saldo_pendiente'],
                })

            registros.sort(
                key=lambda registro: registro['saldo_pendiente'],
                reverse=True
            )

        return {
            'vista': vista,
            'registros': registros,
            'cantidad': len(registros),
        }