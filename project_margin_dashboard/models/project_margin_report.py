# -*- coding: utf-8 -*-

from odoo import fields, models, tools


class ProjectMarginReport(models.Model):
    _name = "project.margin.report"
    _description = "Marge Projet"
    _auto = False
    _order = "margin_rate desc, balance desc"

    analytic_account_id = fields.Many2one(
        "account.analytic.account",
        string="Compte analytique",
        readonly=True,
    )
    name = fields.Char(string="Nom", readonly=True)
    project_id = fields.Many2one("project.project", string="Projet principal", readonly=True)
    project_names = fields.Char(string="Projets liés", readonly=True)
    company_id = fields.Many2one("res.company", string="Société", readonly=True)
    plan_id = fields.Many2one("account.analytic.plan", string="Plan", readonly=True)
    currency_id = fields.Many2one("res.currency", string="Devise", readonly=True)
    debit = fields.Monetary(string="Débit", currency_field="currency_id", readonly=True)
    credit = fields.Monetary(string="Crédit", currency_field="currency_id", readonly=True)
    balance = fields.Monetary(string="Solde", currency_field="currency_id", readonly=True)
    margin_rate = fields.Float(string="Taux de marque (%)", readonly=True, digits=(16, 2))
    line_count = fields.Integer(string="Lignes analytiques", readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(
            """
            CREATE OR REPLACE VIEW project_margin_report AS (
                WITH analytic_amounts AS (
                    SELECT
                        aal.account_id AS analytic_account_id,
                        COUNT(aal.id) AS line_count,
                        SUM(CASE WHEN aal.amount < 0 THEN -aal.amount ELSE 0 END) AS debit,
                        SUM(CASE WHEN aal.amount > 0 THEN aal.amount ELSE 0 END) AS credit
                    FROM account_analytic_line aal
                    WHERE aal.account_id IS NOT NULL
                    GROUP BY aal.account_id
                ),
                project_links AS (
                    SELECT
                        pp.account_id AS analytic_account_id,
                        MIN(pp.id) AS project_id,
                        STRING_AGG(
                            COALESCE(pp.name->>'fr_FR', pp.name->>'en_US'),
                            ', '
                            ORDER BY COALESCE(pp.name->>'fr_FR', pp.name->>'en_US')
                        ) AS project_names
                    FROM project_project pp
                    WHERE pp.account_id IS NOT NULL
                    GROUP BY pp.account_id
                )
                SELECT
                    aaa.id AS id,
                    aaa.id AS analytic_account_id,
                    COALESCE(aaa.name->>'fr_FR', aaa.name->>'en_US') AS name,
                    pl.project_id AS project_id,
                    pl.project_names AS project_names,
                    COALESCE(aaa.company_id, rc.id) AS company_id,
                    aaa.plan_id AS plan_id,
                    rc.currency_id AS currency_id,
                    COALESCE(aa.debit, 0.0) AS debit,
                    COALESCE(aa.credit, 0.0) AS credit,
                    COALESCE(aa.credit, 0.0) - COALESCE(aa.debit, 0.0) AS balance,
                    CASE
                        WHEN COALESCE(aa.credit, 0.0) = 0.0 THEN 0.0
                        ELSE ROUND(((COALESCE(aa.credit, 0.0) - COALESCE(aa.debit, 0.0)) / COALESCE(aa.credit, 0.0) * 100.0)::numeric, 2)
                    END AS margin_rate,
                    COALESCE(aa.line_count, 0) AS line_count
                FROM account_analytic_account aaa
                LEFT JOIN analytic_amounts aa ON aa.analytic_account_id = aaa.id
                LEFT JOIN project_links pl ON pl.analytic_account_id = aaa.id
                LEFT JOIN res_company rc ON rc.id = COALESCE(aaa.company_id, (SELECT id FROM res_company ORDER BY id LIMIT 1))
                WHERE aaa.active IS TRUE
            )
            """
        )
