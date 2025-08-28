
def iter_fhir_resources(bundle):
    if not bundle or "entry" not in bundle:
        return
    for entry in bundle.get("entry", []):
        res = entry.get("resource")
        if res:
            yield res
