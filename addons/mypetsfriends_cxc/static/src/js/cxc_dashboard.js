/** @odoo-module **/

import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { Component, onWillStart, proxy } from "@odoo/owl";

class CxcDashboard extends Component {
    static template = "mypetsfriends_cxc.CxcDashboard";

    setup() {
        this.orm = useService("orm");
        this.action = useService("action");

        this.state = proxy({
            indicadores: {},
            registros: [],
            vendedores: [],
            monedas: [],
            cantidad: 0,
            vista: "detalle",
            cargando: true,

            filtros: {
                busqueda: "",
                vendedor_id: "",
                estado: "todos",
                fecha_desde: "",
                fecha_hasta: "",
                vencimiento_desde: "",
                vencimiento_hasta: "",
                moneda_id: "",
            },
        });

        onWillStart(async () => {
            await this.cargarVendedores();
            await this.cargarMonedas();
            await this.cargarDatos();
        });
    }

    cambiarFiltro(campo, valor) {
        this.state.filtros[campo] = valor;
    }

    async cargarVendedores() {
    try {
        this.state.vendedores = await this.orm.call(
            "mypetsfriends.cxc.dashboard",
            "obtener_vendedores",
            []
        );

        console.log(
            "VENDEDORES RECIBIDOS:",
            this.state.vendedores
        );

    } catch (error) {
        console.error("Error al cargar los vendedores:", error);
        this.state.vendedores = [];
    }
}

   async cargarMonedas() {
    try {
        this.state.monedas = await this.orm.call(
            "mypetsfriends.cxc.dashboard",
            "obtener_monedas",
            []
        );

        console.log(
            "MONEDAS RECIBIDAS:",
            this.state.monedas
        );

    } catch (error) {
        console.error("Error al cargar las monedas:", error);
        this.state.monedas = [];
    }
}

    async cargarDatos() {
        this.state.cargando = true;

        try {
            this.state.indicadores = await this.orm.call(
                "mypetsfriends.cxc.dashboard",
                "obtener_indicadores",
                [this.state.filtros]
            );

            const resultado = await this.orm.call(
                "mypetsfriends.cxc.dashboard",
                "obtener_reporte",
                [this.state.filtros, this.state.vista]
            );

            console.log("RESULTADO DEL REPORTE:", resultado);

            this.state.registros = resultado.registros;
            this.state.cantidad = resultado.cantidad;

        } catch (error) {
            console.error("Error al cargar el reporte de CxC:", error);
        } finally {
            this.state.cargando = false;
        }
    }

    async aplicarFiltros() {
        await this.cargarDatos();
    }

    async limpiarFiltros() {
        this.state.filtros = {
            busqueda: "",
            vendedor_id: "",
            estado: "todos",
            fecha_desde: "",
            fecha_hasta: "",
            vencimiento_desde: "",
            vencimiento_hasta: "",
            moneda_id: "",
        };

        await this.cargarDatos();
    }

    async cambiarVista(vista) {
        this.state.vista = vista;
        await this.cargarDatos();
    }
    // Exportar el reporte actual a Excel
    async exportarExcel() {
        try {
            console.log("Iniciando exportación...");

            const ids = await this.orm.create(
               "mypetsfriends.cxc.export.wizard",
               [{
                  filtros_json: JSON.stringify(this.state.filtros),
                 vista: this.state.vista,
              }]
         );

        console.log("Asistente creado:", ids);

        // Odoo devuelve una lista de IDs; necesitamos el primero.
        const wizardId = Array.isArray(ids) ? ids[0] : ids;

        console.log("ID del asistente:", wizardId);

        const accion = await this.orm.call(
            "mypetsfriends.cxc.export.wizard",
            "generar_excel",
            [[wizardId]]
        );

        console.log("Acción generada:", accion);

        await this.action.doAction(accion);

    } catch (error) {
        console.error("Error al exportar Excel:", error);
    }
}

}

registry.category("actions").add(
    "mypetsfriends_cxc.dashboard",
    CxcDashboard
);