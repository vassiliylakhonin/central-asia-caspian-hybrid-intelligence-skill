# Rail handoff: three-field source crosswalk and reproducible QA demonstration

Source-mapping notes, 8 December 2026. All test data are synthetic. The script compares manually normalized extracts of a single synthetic goods line from each of two records. It does not parse live IFTMIN, validate an XSD, recalculate the cargo total, or certify TRACECA/KTZ interoperability.

| Business check | CIM/SMGS field and UN annex | IFTMIN reference in the published UN report (D.97A S3 profile) | Scope and trap |
| --- | --- | --- | --- |
| Document/consignment identification | Box 69; Annex 2, General data row 3 | BGM/C106/1004, report row 007 | Compare the document ID as text. The separately mapped carrier-assigned reference in RFF/C506/1154 (row 020) is not a substitute. Keep sender-assigned references separate. |
| Consignee name | Box 4; Annex 2, Consignee row 3 | Consignee NAD/C080/3036, row 046 | Check the consignee role. The optional separately mapped ID/code (box 5; NAD/C082/3039, row 045) is not a name and is not checked here. |
| Goods-line gross mass | Box 24; Annex 2, Goods row 7 | Goods-item MEA/C174/6314, row 104 | Compare at the same item level and units. Do not use the consignment-level CNT/C270 (rows 021–022) or equipment weight in its place. Unit conversion is only a demonstration rule on normalized data, not a statement that D25A or KTZ accepts TNE. |

**Sources**
- [UN/UNECE reconciling dataset and Annex 2 (CIM/SMGS crosswalk)](https://unttc.org/documents/reconciling-standardized-dataset-international-standards-and-data-models-development)
- [UN/UNECE IFTMIN mapping report, rows 007, 020–022, 045–046, 104](https://unttc.org/sites/unttc/files/2022-10/SMGS%20Consignment%20Note--IFTMIN%20Mapping%20Report.pdf)
- [UNECE catalogue, §5.5.1, public CIM/SMGS D25A separate from the historical IFTMIN mapping](https://unece.org/trade/uncefact/mainstandards)
- [TRACECA update on the five virtual tests and draft memorandum](https://traceca-org.org/en/countries/tuerkiye/news-detail/n/traceca_online_consultations_work_on_the_new_memorandum_for_the_electronic_cimsmgs_consignment_not/)

