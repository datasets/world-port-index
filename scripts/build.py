"""Build data/ports.csv and the resource schema from NGA's World Port Index (Pub 150).

Input: archive/UpdatedPub150.csv.gz (the file as served, gzip). Output: data/ports.csv and the
`resources` entry of datapackage.json. Python 3.9+, standard library only:

    python3 scripts/build.py
"""
import csv, gzip, io, json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "archive" / "UpdatedPub150.csv.gz"

# Dimensions where 0 is physically impossible: NGA writes 0 where it has no value, so 0 becomes blank.
# Tidal range is not in this list: 0 is a real value in the Baltic or the Mediterranean.
ZERO_IS_MISSING = [
    "Entrance Width (m)", "Channel Depth (m)", "Anchorage Depth (m)", "Cargo Pier Depth (m)",
    "Oil Terminal Depth (m)", "Liquified Natural Gas Terminal Depth (m)",
    "Maximum Vessel Length (m)", "Maximum Vessel Beam (m)", "Maximum Vessel Draft (m)",
    "Offshore Maximum Vessel Length (m)", "Offshore Maximum Vessel Beam (m)", "Offshore Maximum Vessel Draft (m)",
]
NUMBERS = ZERO_IS_MISSING + ["Tidal Range (m)"]
RENAME = {
    "World Port Index Number": "wpi_number", "Region Name": "region", "Main Port Name": "port_name",
    "Alternate Port Name": "alternate_name", "UN/LOCODE": "unlocode", "Country Code": "country",
    "IHO S-130 Sea Area": "iho_s130_sea_area", "Sailing Direction or Publication": "sailing_directions",
    "IHO S-57 Electronic Navigational Chart": "enc_s57", "IHO S-101 Electronic Navigational Chart": "enc_s101",
    "Liquified Natural Gas Terminal Depth (m)": "lng_terminal_depth_m",
    "Quarantine - Pratique": "quarantine_pratique", "Cranes Container": "cranes_container",
    "Lifts - 100+ Tons": "lifts_100_plus_tons", "Lifts - 50-100 Tons": "lifts_50_100_tons",
    "Lifts - 25-49 Tons": "lifts_25_49_tons", "Lifts - 0-24 Tons": "lifts_0_24_tons",
    "Latitude": "latitude", "Longitude": "longitude",
}
DESCRIBE = {
    "wpi_number": "World Port Index number, NGA's identifier for the port. Two numbers appear twice in the source (400 for two spellings of Seydisfjordur, Iceland; 46135 for Escravos Oil Terminal and Lekki, Nigeria); both rows are kept.",
    "region": "NGA's geographic region and its region number, as published (for example 'Japan -- 61100').",
    "port_name": "Main port name as NGA lists it (often a transliteration, for example 'Piraievs' for Piraeus).",
    "alternate_name": "Alternate port name, where NGA gives one.",
    "unlocode": "UN/LOCODE for the port as NGA gives it, usually the country code, a space and three characters. Blank for 459 ports; six values are incomplete or malformed in the source (for example 'LB' for Selaata) and are kept as published.",
    "country": "Country or territory name (the source calls this column 'Country Code' but it holds names).",
    "world_water_body": "Ocean or sea the port lies on; several are separated by '; '.",
    "iho_s130_sea_area": "Sea area under IHO standard S-130, where given.",
    "sailing_directions": "Sailing Directions or Coast Pilot volume that describes the port.",
    "publication_link": "Link to that publication.",
        "enc_s57": "IHO S-57 electronic navigational chart cell names.",
    "enc_s101": "IHO S-101 electronic navigational chart cell names.",
    "digital_nautical_chart": "Digital Nautical Chart cells covering the port.",
    "entrance_width_m": "Maximum width of the entrance in metres, which NGA gives where the entrance is restricted. Blank where the source has 0; a blank does not establish that the entrance is unrestricted.",
    "tidal_range_m": "Mean tidal range in metres (NGA substitutes the mean rise where the range is not available). 0 is kept as published and can mean no tide or no value.",
    "railway": "Marine railway (slipway) for hauling vessels out of the water, by size, as NGA reports it; not a land rail link (see communications_rail).",
    "communications_rail": "Rail connection at the port or nearby: Yes, No or Unknown, as NGA reports it.",
    "standard_nautical_chart": "Number of NGA's best-scale nautical chart for the port (trailing '.0' removed).",
    "harbor_size": "NGA's harbour size class: Large, Medium, Small or Very Small, based on area, facilities and wharf space together. Blank where not classed.",
    "harbor_type": "Harbour type, for example Coastal (Natural) or River (Basins).",
    "harbor_use": "Main use where known: Cargo, Fishing, Ferry or Military; mostly Unknown.",
    "navarea": "NAVAREA (IMO/IHO worldwide navigational warning area) as a Roman numeral.",
    "latitude": "Latitude in decimal degrees, rounded to 6 decimals (under 0.1 m from the published value).",
    "longitude": "Longitude in decimal degrees, rounded to 6 decimals (under 0.1 m from the published value).",
}


def snake(h):
    if h in RENAME:
        return RENAME[h]
    s = h.replace("(m)", "m").replace("-", " ").replace("/", " ")
    s = re.sub(r"[^A-Za-z0-9 ]", "", s).strip().lower()
    return re.sub(r"\s+", "_", s)


def num(v):
    v = v.strip()
    if v == "":
        return None
    f = float(v)
    return int(f) if f == int(f) else round(f, 2)


def main():
    text = gzip.decompress(SRC.read_bytes()).decode("utf-8-sig")
    rows = list(csv.DictReader(io.StringIO(text)))
    headers = [h for h in rows[0].keys() if h != "OID_"]  # OID_ is an internal row number
    names = [snake(h) for h in headers]
    assert len(set(names)) == len(names), "duplicate column names"
    out = []
    enums = {}
    for r in rows:
        o = {}
        for h, n in zip(headers, names):
            v = r[h].strip()
            if h == "World Port Index Number":
                v = str(int(float(v)))
            elif h in NUMBERS:
                x = num(v)
                v = "" if x is None or (h in ZERO_IS_MISSING and x == 0) else str(x)
            elif h in ("Latitude", "Longitude"):
                v = str(round(float(v), 6))
            elif h == "Standard Nautical Chart":
                v = v[:-2] if v.endswith(".0") else v
            o[n] = v
            if h not in NUMBERS and h not in ("World Port Index Number", "Latitude", "Longitude"):
                enums.setdefault(n, set()).add(v)
        out.append(o)
    out.sort(key=lambda o: (int(o["wpi_number"]), o["port_name"]))
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / "ports.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=names, lineterminator="\n")
        w.writeheader()
        w.writerows(out)

    fields = []
    for h, n in zip(headers, names):
        title = {"Country Code": "Country", "OID_": ""}.get(h, h).replace(" -", " - ").replace("  ", " ")
        fd = {"name": n, "title": title}
        if n == "wpi_number":
            fd["type"] = "integer"
        elif h in NUMBERS or n in ("latitude", "longitude"):
            fd["type"] = "number"
        else:
            fd["type"] = "string"
        desc = DESCRIBE.get(n)
        vals = enums.get(n, set()) - {""}
        if not desc:
            if h in ZERO_IS_MISSING:
                desc = f"{h.replace(' (m)', '')} in metres. Blank where the source has 0, which we read as no value."
            elif vals and vals <= {"Yes", "No", "Unknown"}:
                desc = f"{h}: Yes, No or Unknown, as NGA reports it."
            else:
                desc = f"{h}, as NGA reports it."
        fd["description"] = desc
        if vals and len(vals) <= 12 and n not in ("navarea",):
            fd["constraints"] = {"enum": sorted(vals)}
        fields.append(fd)
    resource = {
        "path": "data/ports.csv",
        "name": "ports",
        "title": "World Port Index: one row per port",
        "mediatype": "text/csv",
        "encoding": "utf-8",
        "schema": {"fields": fields, "primaryKey": ["wpi_number", "port_name"]},
    }
    # Ports by country, with the count in each NGA size class.
    sizes = ["Large", "Medium", "Small", "Very Small", ""]
    by = {}
    for o in out:
        c = by.setdefault(o["country"], dict.fromkeys(sizes, 0))
        c[o["harbor_size"]] += 1
    agg = sorted(by.items(), key=lambda kv: (-sum(kv[1].values()), kv[0]))
    with open(ROOT / "data" / "ports-by-country.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["country", "ports", "large", "medium", "small", "very_small", "size_not_given"])
        for country, c in agg:
            w.writerow([country, sum(c.values())] + [c[s] for s in sizes])
    with open(ROOT / "data" / "ports-by-size.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["harbor_size", "ports", "share_pct"])
        for s in sizes:
            n = sum(1 for o in out if o["harbor_size"] == s)
            w.writerow([s or "Not given", n, round(100 * n / len(out), 1)])
    (ROOT / "scripts" / "resource.json").write_text(json.dumps(resource, indent=2) + "\n")
    print(len(out), "rows,", len(names), "columns")


if __name__ == "__main__":
    main()
