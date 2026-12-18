The World Port Index lists 3,807 ports and terminals in 195 countries and territories. Only 174 of them are large, and more than half are very small. About one in six is in the United States. For each port it gives the location, size and harbour type and, where known, the depth of the channel, anchorage and piers, the largest ship it can take, and which facilities, services and supplies it offers. The US National Geospatial-Intelligence Agency (NGA) compiles it as Publication 150 for ships' navigators.

## What stands out

- **Most ports are small.** NGA classes 174 ports as large (under 5%), 376 as medium, 1,021 as small and 2,109 as very small (55%); 127 have no class. The class weighs area, facilities and wharf space together.
- **About one in six listed ports is in the United States.** The US has 666, more than Canada (285) and the United Kingdom (186) together, followed by Japan (163) and Norway (141). It also has the most large ports (21), ahead of Italy (12) and Japan (11).
- **The index is a navigator's guide, not a census.** NGA chooses which ports to include by its own criteria. China has 66 entries, a tenth as many as the US, so do not read the counts as a ranking of shipping capacity.
- **Deep water is rarer.** Of the 3,169 ports that give a channel depth, 573 report at least 15 metres.

## Data

- `data/ports.csv`: one row per port (3,807 rows, 108 columns), with all the fields NGA publishes. It has identifiers (World Port Index number, UN/LOCODE for 3,348 ports, six of them incomplete or malformed as published), names, country, region and water body, the charts and Sailing Directions volume that cover the port, depths and maximum ship dimensions in metres, harbour size, type and use, entrance restrictions, pilotage, tugs, communications, facilities, cranes and lifts, services, supplies, repairs, and latitude and longitude. Yes/No/Unknown fields mean: present, known to be absent, no information.
- `data/ports-by-country.csv`: number of ports by country, split by size class.
- `data/ports-by-size.csv`: number and share of ports in each size class.

## Caveats

- **Blank depths and ship sizes mean no value.** NGA's file has 0 where it gives no figure (2,944 of 3,807 maximum ship lengths, for example); we read those zeros as missing and leave them blank. NGA gives entrance width where the entrance is restricted, so a blank does not prove it is unrestricted. Tidal range keeps NGA's 0, which can mean no tide or no value; where the range is not available NGA gives the mean rise.
- **Many facility fields are mostly Unknown.** For example, 379 ports say they handle containers, 195 say they do not and 3,233 give no information, so counts of "Yes" are a floor.
- **Two index numbers appear twice** in NGA's file (400: two spellings of Seydisfjordur, Iceland; 46135: Escravos Oil Terminal and Lekki, Nigeria). Both rows are kept; the key is the number plus the port name.
- **Names are NGA's**, often transliterations (Piraievs for Piraeus). The source column called "Country Code" holds country names; it is `country` here.

## Source and licence

National Geospatial-Intelligence Agency, Maritime Safety Office, [World Port Index (Pub 150)](https://msi.nga.mil/Publications/WPI), file `UpdatedPub150.csv`. NGA's site refused our requests (HTTP 503 on every attempt from 12 to 18 December 2026), so this is the same file as captured by the Internet Archive on [29 September 2026](https://web.archive.org/web/20260929232408/https://msi.nga.mil/api/publications/download?type=view&key=16920959%2FSFH00000%2FUpdatedPub150.csv), retrieved 18 December 2026 and archived unchanged in `archive/` (SHA-256 of the file as served, gzip: `b913769eea4be47ed99c880c7bcbe10ce7fae7ef6117e17393230b2cddc15db1`). NGA's field guide, [Explanation of Data Fields](https://msi.nga.mil/api/publications/download?key=16920959/SFH00000/WPI_Explanation_of_Data_Fields.pdf&type=view), is archived alongside.

Public domain in the United States. The World Port Index is a work of the US federal government, which has no copyright under [17 U.S.C. 105](https://www.law.cornell.edu/uscode/text/17/105). Please credit "National Geospatial-Intelligence Agency, World Port Index (Pub 150)".

Changes made here: column names shortened to lower case (NGA's names are kept as field titles in `datapackage.json`), zeros in depth, entrance-width and ship-size fields made blank, coordinates rounded to 6 decimals, the trailing ".0" removed from chart numbers, the internal row number dropped, and the two summary tables counted from the ports. NGA has not reviewed these changes.

## Upkeep

Frozen snapshot of NGA's file as of 29 September 2026. NGA reviews changes weekly and updates the file in place, so later versions will differ. `scripts/build.py` rebuilds `data/` from the archived file and `scripts/package.py` writes `datapackage.json`.
