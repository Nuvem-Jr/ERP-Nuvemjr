/** @odoo-module **/

import { onMounted, onPatched } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { hierarchyView } from "@web_hierarchy/hierarchy_view";
import { HierarchyCard } from "@web_hierarchy/hierarchy_card";
import { HierarchyRenderer } from "@web_hierarchy/hierarchy_renderer";
import { HorizonteDashboard } from "../components/horizonte_dashboard";

export class HorizonteHierarchyCard extends HierarchyCard {
    setup() {
        super.setup();
        const scheduleFit = () => {
            window.requestAnimationFrame(() => this._fitDepartmentTags());
        };
        onMounted(scheduleFit);
        onPatched(scheduleFit);
    }

    _fitDepartmentTags() {
        const cardEl = document.querySelector(
            `.o_hierarchy_node_container[data-node-id="${this.props.node.id}"]`
        );
        if (!cardEl) {
            return;
        }
        const tagsContainer = cardEl.querySelector(".hz_hierarchy_tags");
        const tagsWrap = tagsContainer?.querySelector(".o_field_tags");
        if (!tagsContainer || !tagsWrap) {
            return;
        }

        const existingPill = tagsWrap.querySelector(".hz_tags_overflow_pill");
        if (existingPill) {
            existingPill.remove();
        }

        const tags = Array.from(tagsWrap.querySelectorAll(".o_tag"));
        if (tags.length === 0) {
            return;
        }

        for (const tag of tags) {
            tag.classList.remove("d-none");
        }

        const containerWidth = tagsContainer.clientWidth || tagsWrap.clientWidth;
        if (!containerWidth || tags.length === 1) {
            return;
        }

        const gap = 4;
        const overflowPillReserve = 28;
        let usedWidth = 0;
        const hiddenNames = [];

        tags.forEach((tag, idx) => {
            const tagWidth = Math.ceil(tag.getBoundingClientRect().width);
            if (idx === 0) {
                usedWidth = tagWidth;
                return;
            }
            const hasMoreAfter = idx < tags.length - 1;
            const reserve = hasMoreAfter ? overflowPillReserve + gap : 0;
            if (hiddenNames.length === 0 && usedWidth + gap + tagWidth + reserve <= containerWidth) {
                usedWidth += gap + tagWidth;
            } else {
                tag.classList.add("d-none");
                const label = (tag.textContent || "").trim();
                if (label) {
                    hiddenNames.push(label);
                }
            }
        });

        if (hiddenNames.length > 0) {
            const pill = document.createElement("span");
            pill.className = "badge rounded-pill hz_tags_overflow_pill";
            pill.textContent = "...";
            pill.setAttribute("data-tooltip", hiddenNames.join(", "));
            pill.setAttribute("aria-label", hiddenNames.join(", "));
            tagsWrap.appendChild(pill);
        }
    }
}

export class HorizonteHierarchyRenderer extends HierarchyRenderer {
    static template = "nuvemjr_horizonte.DashboardHierarchyRenderer";
    static components = {
        ...HierarchyRenderer.components,
        HierarchyCard: HorizonteHierarchyCard,
        HorizonteDashboard,
    };
}

registry.category("views").add("horizonte_dashboard_hierarchy", {
    ...hierarchyView,
    Renderer: HorizonteHierarchyRenderer,
});
