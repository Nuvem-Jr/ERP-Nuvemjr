def migrate(cr, version):
    """Substitui os ciclos semestrais (S1/S2) pelos novos ciclos trimestrais (Q1-Q4)."""
    cr.execute(
        """
        SELECT id FROM horizonte_cycle
        WHERE code LIKE '%-S1' OR code LIKE '%-S2'
        """
    )
    old_ids = [row[0] for row in cr.fetchall()]
    if old_ids:
        cr.execute(
            "UPDATE horizonte_node SET cycle_id = NULL WHERE cycle_id = ANY(%s)",
            (old_ids,),
        )
        cr.execute(
            "UPDATE horizonte_node SET effective_cycle_id = NULL WHERE effective_cycle_id = ANY(%s)",
            (old_ids,),
        )
        cr.execute(
            "DELETE FROM horizonte_cycle WHERE id = ANY(%s)",
            (old_ids,),
        )

    cr.execute(
        """
        DELETE FROM ir_model_data
        WHERE module = 'nuvemjr_horizonte'
          AND model = 'horizonte.cycle'
          AND (name LIKE '%_s1' OR name LIKE '%_s2')
        """
    )
    cr.execute(
        "ALTER TABLE horizonte_cycle DROP CONSTRAINT IF EXISTS horizonte_cycle_year_semester_unique"
    )
