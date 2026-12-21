# Data description

The operating data come from a Siemens SGT-400 compressor-drive gas turbine and are the property of the plant operator.
**Files are not included in this repository unless the operator has given permission.** The `.gitignore` excludes `data/*.csv` for that reason; remove that line only if publication is permitted.

The scripts expect the following files in this folder.

## `1_final.csv` - principal dataset

* 4043 records; 2831 complete records remain after duplicate removal, MAD outlier filtering and removal of incomplete rows (manuscript Section 3).
* Only the hour of the day is recorded (`TIME HOUR`, two-hour resolution); there is no calendar date.
* Used for all models of the manuscript (Sections 5, 6, 7.2-7.4, 7.6) and for the day/night test (Table 10).

| Column | Description | Unit |
|---|---|---|
| TIME HOUR | hour of day | h |
| GG SPEED | gas-generator speed | rpm |
| PT SPEED | power-turbine speed | rpm |
| INTERDUCT TEMP AVR | average interduct temperature (output 1) | degC |
| INLET TEMP | gas-turbine compressor inlet-air temperature (perturbed variable) | degC |
| EXIT TEMP | compressor discharge air temperature (output 2) | degC |
| T LIMIT | operating thermal-limit indicator, reconstructed in the models | degC |
| FLOW | process-gas flow of the driven compressor | 10^6 Sm3/day |
| PT 132, PT 131 | suction / discharge pressure of the driven compressor | bar (gauge, assumed) |
| TT29, TT34 | suction / discharge temperature of the driven compressor | degC |

## `2.csv` - Dataset 2 (time-stamped)

* 2051 records, 16 February to 2 April 2026, median sampling interval 21.6 min; 2018 records remain after the same MAD rule.
* Same variables as above plus calendar date/time and the fuel signals `ZC12`, `ZC13` (not used in the models). The headers of the first two columns contain a `$` sign (`$Date`, `$Time`), which the script removes.
* The 11th column has no header (values about 5.7-7.2) and is `FLOW`; it is not used in the Dataset 2 tests.
* No record is shared with the principal dataset. Used only for the chronological tests (manuscript Sections 7.1 and 7.5).
* Operating region is narrower than that of the principal dataset (inlet temperature 12-24 degC against 1.5-44.5 degC).

## Not shared

Procurement records, the OEM life-management document and the plant cost estimate used in Section 8 are proprietary and are not part of this repository.
