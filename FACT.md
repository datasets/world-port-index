# Fact check: world-port-index

Claims to check: the README lede, "What stands out" and caveats, the `description` and the two `views` (titles, descriptions, the filter `ports >= 57` that gives the top 15 countries).

Rebuild from the archive and confirm `data/` is unchanged: `python3 scripts/build.py && git diff --stat data/`.

Independent checks from the archived source (`archive/UpdatedPub150.csv.gz`, gzip of NGA's CSV): 3,807 data rows, 109 columns; `Harbor Size` counts Large 174, Medium 376, Small 1,021, Very Small 2,109, blank 127; `Country Code` (holds names) counts United States 666, Canada 285, United Kingdom 186, Japan 163, Norway 141, China 66; 195 distinct countries; `Channel Depth (m)` non-zero in 3,169 rows, at least 15 in 573; `Facilities - Container` Yes 379, No 195, Unknown 3,233; `UN/LOCODE` non-blank in 3,348 rows.

Claims not in the data: the licence (17 U.S.C. 105; NGA is a US federal agency); field meanings (archive/WPI_Explanation_of_Data_Fields.pdf: "Yes/No/Unknown" meanings p.1, entrance width "where restrictions exist", harbour size "based on several applicable factors, including area, facilities, and wharf space"); NGA reviews submissions weekly (archive/WPIFAQ.pdf).
