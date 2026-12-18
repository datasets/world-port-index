"""Write datapackage.json from the metadata below and scripts/resource.json (made by build.py)."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ports = json.loads((ROOT / "scripts" / "resource.json").read_text())
pkg = {
    "name": "world-port-index",
    "title": "World Port Index: 3,800 Ports Worldwide",
    "description": "Of the 3,800 ports in the US government's World Port Index, only 174 are large and more than half are very small; about one in six is in the United States. Location, size and harbour type for every port in NGA's Pub 150, with depths, maximum ship size, facilities and services where known; a snapshot of September 2026.",
    "status": "enriched",
    "version": "2026.12.0",
    "keywords": [
        "world port index", "list of ports in the world", "seaports by country", "ports with coordinates",
        "port locations latitude longitude", "UN/LOCODE ports", "port channel depth", "harbour size",
        "NGA Pub 150", "maritime ports database", "container ports list", "oil terminals list",
    ],
    "licenses": [{
        "name": "US-PD",
        "title": "Public domain in the United States: a work of the US federal government (National Geospatial-Intelligence Agency), not subject to copyright under 17 U.S.C. 105",
        "path": "https://www.law.cornell.edu/uscode/text/17/105",
    }],
    "sources": [
        {"title": "NGA Maritime Safety Information, World Port Index (Pub 150): UpdatedPub150.csv",
         "path": "https://msi.nga.mil/api/publications/download?type=view&key=16920959%2FSFH00000%2FUpdatedPub150.csv"},
        {"title": "The same file as captured by the Internet Archive on 29 September 2026 (the copy used here)",
         "path": "https://web.archive.org/web/20260929232408/https://msi.nga.mil/api/publications/download?type=view&key=16920959%2FSFH00000%2FUpdatedPub150.csv"},
        {"title": "NGA, World Port Index: Explanation of Data Fields",
         "path": "https://msi.nga.mil/api/publications/download?key=16920959/SFH00000/WPI_Explanation_of_Data_Fields.pdf&type=view"},
        {"title": "NGA, World Port Index page", "path": "https://msi.nga.mil/Publications/WPI"},
    ],
    "upkeep": {"mode": "frozen", "snapshot": "2026-09-29"},
    "resources": [
        ports,
        {
            "path": "data/ports-by-country.csv", "name": "ports-by-country",
            "title": "Number of ports by country and NGA size class", "mediatype": "text/csv", "encoding": "utf-8",
            "schema": {"fields": [
                {"name": "country", "type": "string", "description": "Country or territory as named in the World Port Index."},
                {"name": "ports", "type": "integer", "description": "Ports listed for the country."},
                {"name": "large", "type": "integer", "description": "Of which classed Large."},
                {"name": "medium", "type": "integer", "description": "Of which classed Medium."},
                {"name": "small", "type": "integer", "description": "Of which classed Small."},
                {"name": "very_small", "type": "integer", "description": "Of which classed Very Small."},
                {"name": "size_not_given", "type": "integer", "description": "Of which with no size class."},
            ], "primaryKey": ["country"]},
        },
        {
            "path": "data/ports-by-size.csv", "name": "ports-by-size",
            "title": "Number of ports in each NGA size class", "mediatype": "text/csv", "encoding": "utf-8",
            "schema": {"fields": [
                {"name": "harbor_size", "type": "string", "description": "NGA size class (Large, Medium, Small, Very Small) or Not given.",
                 "constraints": {"enum": ["Large", "Medium", "Small", "Very Small", "Not given"]}},
                {"name": "ports", "type": "integer", "description": "Number of ports in the class."},
                {"name": "share_pct", "type": "number", "description": "Share of all 3,807 ports, percent, 1 decimal."},
            ], "primaryKey": ["harbor_size"]},
        },
    ],
    "views": [
        {
            "name": "ports-by-country",
            "title": "About one in six ports in the World Port Index is in the United States",
            "description": "Number of ports in the World Port Index for the 15 countries with the most. The United States has 666 of the 3,800, more than Canada and the UK together. The index includes ports by NGA's own selection criteria, so the counts are not a ranking of shipping capacity: China has 66.",
            "resourceName": "ports-by-country",
            "specType": "plot",
            "spec": {
                "height": 420, "marginLeft": 120,
                "x": {"grid": True, "label": "Ports in the World Port Index"},
                "y": {"label": None},
                "marks": [{"type": "barX", "x": "ports", "y": "country", "fill": "#111827", "sort": "-ports",
                           "filter": [{"field": "ports", "gte": 57}]}],
            },
        },
        {
            "name": "ports-by-size",
            "title": "More than half the ports in the World Port Index are very small; fewer than 1 in 20 is large",
            "description": "Ports in the World Port Index by NGA's size class, which weighs area, facilities and wharf space together. 174 of 3,807 ports are large and 2,109 very small.",
            "resourceName": "ports-by-size",
            "specType": "plot",
            "spec": {
                "height": 260, "marginLeft": 90,
                "x": {"grid": True, "label": "Number of ports"},
                "y": {"label": None, "domain": ["Large", "Medium", "Small", "Very Small", "Not given"]},
                "marks": [{"type": "barX", "x": "ports", "y": "harbor_size", "fill": "#111827"}],
            },
        },
    ],
}
(ROOT / "datapackage.json").write_text(json.dumps(pkg, indent=2, ensure_ascii=False) + "\n")
