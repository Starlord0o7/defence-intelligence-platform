# UCDP Dataset Documentation

## Dataset

This project uses the Uppsala Conflict Data Program (UCDP) Georeferenced Event Dataset (GED), version 26.1.

The dataset contains georeferenced records of organised violence and conflict events. This project processes the global dataset to create an India-specific historical dataset for academic analysis.

## Official Source

UCDP Download Centre:

https://ucdp.uu.se/downloads/

Dataset version: GED v26.1

## Attribution and Licence

The UCDP GED dataset is distributed under the Creative Commons Attribution 4.0 International (CC BY 4.0) licence.

Please retain the original UCDP attribution when redistributing or using the processed data.

Suggested attribution:

Uppsala Conflict Data Program (UCDP), Georeferenced Event Dataset, version 26.1.

## Research References

1. Davies, Shawn, Therése Pettersson, and Magnus Öberg (2026). "Organized violence 1989–2025, and violent political protests." Journal of Peace Research. https://doi.org/10.1093/jopres/xjag046

2. Sundberg, Ralph, and Erik Melander (2013). "Introducing the UCDP Georeferenced Event Dataset." Journal of Peace Research, 50(4).

3. Höglbladh (2026). UCDP GED Codebook, version 26.1.

## Project Processing

The project processor is:

`backend/data_processing/ucdp_processor.py`

It filters the source dataset for India, processes relevant fields, and generates:

- `processed/ucdp_india_events.csv`
- `processed/ucdp_india_summary.json`

To rebuild the processed files, first download and extract the official UCDP GED v26.1 source dataset into the `raw/` directory using the expected source filename.

Then, from the backend directory, run:

    python data_processing/ucdp_processor.py

The raw global dataset is intentionally excluded from Git because of its large file size. The processed India-specific files are included in the project repository.

## Interpretation and Limitations

- The dataset represents recorded historical conflict events, not live intelligence or real-time military deployments.
- Event and fatality figures should be interpreted according to the UCDP codebook and methodology.
- Best-estimate fatality values are estimates, not exact verified counts.
- Missing values must not automatically be interpreted as zero.
- Geographic and administrative classifications reflect the source dataset.
- The dataset should be used for academic research and historical analysis, not operational decision-making.
