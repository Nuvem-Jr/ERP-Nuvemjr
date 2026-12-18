from odoo import fields, models


class ResGroups(models.Model):
    _inherit = "res.groups"

    home_action_id = fields.Many2one(
        comodel_name="ir.actions.actions",
        string="Ação Inicial do Grupo",
        help=(
            "Ação aberta automaticamente como página inicial para usuários internos "
            "deste grupo que não possuam Ação Inicial individual definida."
        ),
    )
    home_action_priority = fields.Integer(
        string="Prioridade da Ação Inicial",
        default=10,
        help=(
            "Ordem de precedência quando o usuário pertence a múltiplos grupos com "
            "ação inicial definida. Menor número = maior prioridade. "
            "Em caso de empate, usa-se a sequência e depois o ID do grupo."
        ),
    )
