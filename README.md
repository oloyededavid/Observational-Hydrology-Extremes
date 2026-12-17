# Floods, drought and design rainfall where the gauges are missing (Nigeria)

**Author:** David Oloyede · **Website:** <https://oloyededavid.github.io/Observational-Hydrology-Extremes/> · **Licence:** MIT (code), CC BY 4.0 (derived data)

How far can open satellite records and climate models stand in for missing rain and river gauges in two Nigerian river systems? The study has three parts, each with its own question, data and check against a second source.

| Part | Question | Area | Main data | Check |
| :--- | :--- | :--- | :--- | :--- |
| A · Floods | When and how far does the reach flood? | Lower Niger–Benue reach (6.50–7.30 E, 5.80–8.00 N) | Sentinel-1 RTC radar, 2018–2023 | Sentinel-2 optical water, 2022 |
| B · Drought | How often and how badly has rainfall failed, and does vegetation follow? | Sokoto–Rima basin | CHIRPS rainfall 1981–2024; MODIS NDVI 2001–2024 | TerraClimate rainfall and soil moisture |
| C · Design rainfall | How much do climate models change the 25–100-year daily rainfall and the rainy-season dry spells by 2041–2070? | Both areas | NEX-GDDP-CMIP6 (23 models), CHIRPS | Two GHCN gauges, 1950–1980 |

Every number on the website is computed from the files in `docs/data/`, which [`tools/build_site_data.py`](tools/build_site_data.py) builds from the analysis outputs. No Earth Engine account is needed: all data are read from Microsoft Planetary Computer, the Climate Hazards Center, NASA's NEX-GDDP-CMIP6 bucket and NOAA's GHCN-Daily.

## Main results

**Part A.** Inside the floodplain, Sentinel-1 water rises from about 300 km² in the dry season to a September–October peak: 498 km² on average in October 2018–2023, at most 627 km² (October 2022), at a −18 dB VH threshold. A data-driven (Otsu) threshold has a median of −17.8 dB over the 72 months, so the choice of −18 dB is close to what the data support, but the same threshold also flags dry ground outside the floodplain as water in the dry season (901 km² on average in January–March 2018–2023, monthly values 283–1,602 km²), so areas are reported inside a floodplain mask only. In October–November 2022, Sentinel-2 optical imagery confirms 62 % of the radar water at −18 dB VH, and 71 % when water is required in both radar polarisations (VH and VV); radar finds 73–77 % of the Sentinel-2 water. Against JRC Global Surface Water, recall is 90–95 % and precision 37–51 %, but JRC also defines the floodplain mask, so that comparison is not independent.

**Part B.** SPI-3, -6 and -12 from gamma-fitted monthly CHIRPS (reference 1991–2020) place the longest drought in the early 1980s and show no drought of that length since. Growing-season NDVI follows rainfall: r = 0.71 raw, 0.77 after removing a linear trend from both series and 0.75 on year-to-year differences (2001–2024). Until November 2026 the NDVI was averaged to 1 km before cloud and fill were masked (0.70, 0.76 and 0.73); it is now screened at 250 m first. A re-implementation gave 0.66, 0.69 and 0.67 because it kept every 16-day composite, where this study drops composites with half or less of the basin clear and fills them (14 of 168); with this study's rule the re-implementation's data give the published values. The detrended and year-to-year values, which remove any shared trend, are as strong as the raw one. These are associations, not a demonstration that rainfall alone controls the vegetation.

**Part C.** Present-day design rainfall from CHIRPS (GEV by L-moments, 1985–2014) is 68.8 mm for the 50-year day in the Lower Niger–Benue and 52.7 mm in the Sokoto–Rima. Under SSP5-8.5 the models' median 50-year uplift factor is 1.58 (10th–90th percentile of models 1.30–2.04) for the Lower Niger–Benue and 1.21 (1.01–1.46) for the Sokoto–Rima; under SSP2-4.5 it is 1.42 and 1.16. In the Sokoto–Rima the combined uncertainty (models and 30-year sampling) includes no change: 5–95 % range 0.92–1.69 under SSP5-8.5. The uplift factors are the more robust output, provided each model's bias stays the same in the future: CHIRPS understates heavy days compared with the 2 gauges, and a 1995–2024 baseline instead of 1985–2014 raises the present-day 50-year value by 12 % in the Lower Niger–Benue.

## Limits that matter

- **No ground truth for floods.** There is no gauge, discharge or mapped flood record for the reach; flood areas are satellite estimates, checked against another satellite.
- **Threshold and mask.** Areas depend on the radar threshold (−16 to −22 dB changes the October area from 594 to 138 km²) and on how the 30 m JRC extent is aggregated to the 110 m grid (a re-implementation in November 2026 gave a floodplain mask 9 % smaller, from aggregation alone, and October 2022 water 6 % lower; both versions use the same 1/8 radar overview and 90 m DEM, so the cause of the remaining difference is not identified).
- **Drought reference period.** Which years count as droughts depends on the SPI reference: against 1991–2020, 1985 and 2017 are drought years; against 1981–2024 they are not. The 1980s event lasts 35–74 months at thresholds from −1.5 to −0.5.
- **Vegetation coupling is sensitive to cloud handling.** The correlation rises as more partly clouded 16-day composites are left out: 0.66–0.69 with every composite kept, 0.71–0.77 with this study's rule (more than half the basin clear), 0.79–0.84 with at least 80 % clear. The link is positive in every version and significant in all but one (year-to-year differences against July–October rainfall, p = 0.051 after allowing for autocorrelation); its exact size is not fixed to two decimals.
- **Design rainfall.** 30-year samples make 100-year values extrapolations; the models are bias-corrected to observations over the historical period, so their agreement with CHIRPS is consistency, not independent skill; daily rainfall says nothing about sub-daily intensity or river discharge.

The full register of weaknesses and how each was treated is in [`research/audit/D02_scientific_loophole_register.md`](research/audit/D02_scientific_loophole_register.md); the November 2026 audit and re-implementation are in [`research/audit-2026-11-16/`](research/audit-2026-11-16/).

## Repository

- `part_a/scripts/`, `part_b/scripts/`, `part_c/scripts/`: the current analysis, run in numbered order. Each script states its data source and output at the top.
- `part_*/data/`, `docs/data/`: analysis outputs and the website's data.
- `docs/`: the website (study page and explorer).
- `tests/`, `part_c/tests/`: checks on the outputs and the extreme-value code (`python3 -m pytest tests part_c/tests`).
- `research/audit/`: the November 2026 audit (D01–D03); `research/audit-2026-11-16/`: re-audit, re-implementation of the main results and progress log.
- Superseded material, kept for the record: the Earth Engine notebooks (`part_a/*.ipynb`, `part_b/*.ipynb`), their figures (`part_a/figures/`, `part_b/figures/`, including a map titled "vulnerability hotspots" and a flood-pulse curve whose values were typed in, not computed) and the October 2026 PDF in `documents/`. Their figures and numbers are replaced by the scripts above.

## Reproduce

```bash
python3 -m pytest tests part_c/tests                       # checks on the stored outputs
python3 part_c/scripts/c03_chirps.py                        # downloads, then c05 and c06 for Part C
python3 part_a/scripts/a01_flood_pc.py                      # then a02-a04 for Part A
python3 part_b/scripts/b01_rain_spi.py                      # then b02-b04 for Part B
python3 tools/build_site_data.py                            # rebuild the website data
```

The download scripts write to `part_*/cache/` (not committed) and are resumable.
