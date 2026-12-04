
{
    'name': 'MyPetsFriends - Cuentas por Cobrar',
    'version': '1.0',
    'summary': 'Reporte personalizado de cuentas por cobrar',

    'description': '''
        Módulo personalizado para consultar:
        - Cuentas por cobrar.
        - Facturas vencidas y pendientes.
        - Deudas agrupadas por cliente.
        - Deudas agrupadas por vendedor.
    ''',

    'author': 'Equipo MyPetsFriends',
    'category': 'Accounting',
    'license': 'LGPL-3',

    'depends': [
        'account',
        'sale',
    ],

    'data': [
    'security/cxc_security.xml',
    'security/ir.access.csv',
    'views/cxc_views.xml',
    'views/cxc_export_views.xml',
],

'assets': {
    'web.assets_backend': [
        'mypetsfriends_cxc/static/src/js/cxc_dashboard.js',
        'mypetsfriends_cxc/static/src/xml/cxc_dashboard.xml',
    ],
},

    'installable': True,
    'application': True,
}