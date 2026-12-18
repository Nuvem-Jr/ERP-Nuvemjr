/** @odoo-module **/

import { onMounted, onWillUnmount } from "@odoo/owl";
import { patch } from "@web/core/utils/patch";
import { AppsMenu } from "@muk_web_theme/webclient/appsmenu/appsmenu";

let pendingAutoOpen = false;
let initialized = false;

/**
 * Detecta `?open_apps=1` uma única vez no carregamento inicial e remove o
 * parâmetro da URL via `history.replaceState` sem recarregar a página.
 */
function consumeOpenAppsParam() {
    if (initialized) {
        return;
    }
    initialized = true;
    const url = new URL(window.location.href);
    if (url.searchParams.get("open_apps") === "1") {
        pendingAutoOpen = true;
        url.searchParams.delete("open_apps");
        window.history.replaceState(window.history.state, "", url.toString());
    }
}

patch(AppsMenu.prototype, {
    setup() {
        consumeOpenAppsParam();
        super.setup();

        if (!pendingAutoOpen) {
            return;
        }

        let fallbackTimer = null;
        const openAppsMenu = () => {
            if (!pendingAutoOpen) {
                return;
            }
            pendingAutoOpen = false;
            if (fallbackTimer) {
                clearTimeout(fallbackTimer);
                fallbackTimer = null;
            }
            this.globalBus.bus.removeEventListener(
                "ACTION_MANAGER:UI-UPDATED",
                onFirstUiUpdate
            );
            // Abre após a fila atual para não ser fechado pelo próprio evento UI-UPDATED.
            window.requestAnimationFrame(() => {
                if (!this.state.isOpen) {
                    this.state.open();
                }
            });
        };

        const onFirstUiUpdate = () => {
            openAppsMenu();
        };

        onMounted(() => {
            if (!pendingAutoOpen) {
                return;
            }
            // Aguarda o primeiro UI-UPDATED do ActionManager; fallback caso não ocorra.
            this.globalBus.bus.addEventListener(
                "ACTION_MANAGER:UI-UPDATED",
                onFirstUiUpdate
            );
            fallbackTimer = window.setTimeout(openAppsMenu, 400);
        });

        onWillUnmount(() => {
            if (fallbackTimer) {
                clearTimeout(fallbackTimer);
                fallbackTimer = null;
            }
            this.globalBus.bus.removeEventListener(
                "ACTION_MANAGER:UI-UPDATED",
                onFirstUiUpdate
            );
        });
    },
});
