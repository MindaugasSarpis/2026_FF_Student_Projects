def flatten_facts(facts):
    rows = []
    cik = facts["cik"]
    for taxonomy, concepts in facts["facts"].items():
        for concept, details in concepts.items():
            for unit, values in details["units"].items():
                for v in values:
                    rows.append({
                        "cik": cik,
                        "taxonomy": taxonomy,
                        "concept": concept,
                        "unit": unit,
                        "period_start": v.get("start"),
                        "period_end": v.get("end"),
                        "value": v.get("val"),
                        "accession_number": v.get("accn"),
                        "form": v.get("form"),
                        "filed_date": v.get("filed"),
                    })
    return rows