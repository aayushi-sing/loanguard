# Phase 1 cleaning decisions

Counts below were measured from the original 30,000-row workbook. A row can appear in more than one rule. The processed CSV has 30,000 rows and 24 columns. [UCI dataset documentation](https://doi.org/10.24432/C55S3H)

| Rule | Raw values found | Rows affected | Decision and reason |
| --- | --- | ---: | --- |
| Education | 0 (14), 1 (10,585), 2 (14,030), 3 (4,917), 4 (123), 5 (280), 6 (51) | 345 recoded | Map 0, 5, and 6 to 4, the documented other category. The source does not define those three codes, so keep the clients without inventing an education level. |
| Marriage | 0 (54), 1 (13,659), 2 (15,964), 3 (323) | 54 recoded | Map 0 to 3, the documented other category, for the same reason. |
| Repayment status | Observed codes across the six status columns range from -2 to 8. In at least one month, -2 appears for 6,561 rows, -1 for 10,228, and 0 for 21,173. | 28,659 rows contain at least one of these codes, with zero rows recoded | Keep -2, -1, and 0 as numeric ordinal inputs. The published description covers -1 and positive delays but does not fully describe the observed -2 and 0 codes. Preserving the observed order avoids assigning undocumented meanings. |
| Demographic columns | SEX 1 and 2, AGE 21–79, and the education and marriage values above | All 30,000 rows retain these fields | Keep SEX, EDUCATION, MARRIAGE, and AGE for the Phase 2 with/without comparison. Only the two specified recodes change their values. |
| ID | IDs 1–30,000, with one unique ID per row | ID removed from all 30,000 rows | The identifier is only a row key. Keep every observation. |
| Missing values and repeated records | Zero missing cells and zero exact raw duplicates. There are 35 duplicate rows after excluding ID, using pandas' count of occurrences after the first. There are still 35 after cleaning. | Zero rows dropped | Equal observed fields can belong to distinct clients. Record the count without assuming which rows to discard. |
| Column names | `PAY_0` and `default payment next month` | Zero names changed | Keep the workbook names to preserve traceability and the existing model and API input contract. |

## Repayment codes by month column

| Column | -2 | -1 | 0 |
| --- | ---: | ---: | ---: |
| PAY_0 | 2,759 | 5,686 | 14,737 |
| PAY_2 | 3,782 | 6,050 | 15,730 |
| PAY_3 | 4,085 | 5,938 | 15,764 |
| PAY_4 | 4,348 | 5,687 | 16,455 |
| PAY_5 | 4,546 | 5,539 | 16,947 |
| PAY_6 | 4,895 | 5,740 | 16,286 |

The month columns contain 154,974 instances of these three codes. A client with several such months counts once in the 28,659-row figure.
