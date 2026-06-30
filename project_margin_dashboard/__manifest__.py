# -*- coding: utf-8 -*-
{
    "name": "Marge Projet",
    "summary": "Dashboard de marge par compte analytique et projet",
    "version": "18.0.1.0.0",
    "category": "Services/Project",
    "author": "MMLY",
    "license": "OPL-1",
    "depends": [
        "account",
        "project",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/project_margin_report_views.xml",
    ],
    "installable": True,
    "application": False,
}
