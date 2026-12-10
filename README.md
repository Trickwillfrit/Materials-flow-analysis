# ENV-501 | Austria and Croatia: solar PV and wind
## Open first
The audit and results PDF explains the corrections, numerical findings, sensitivity results and figures. The Excel workbook contains the change log, master source register, references, QA and export crosswalk. Both document the baseline release that preceded section 8.1 and the additions of 7 December 2026. For those, the notebook and its exported tables are the current record.

## New notebook section 8.1 | Intensity-weighted external criticality
The 20 November extension compares the original and intensity-weighted external matrices for 2025 and 2050. The two charts are env501_results/figures/08_intensity_matrix_2025.png and 08_intensity_matrix_2050.png. Five CSVs with the prefix intensity_matrix_ document the design contributions, the family indicators, the before/after scores, the class counts and the equal-intensity control. The consolidated qa_report.csv contains the current checks. All original scientific result tables and figures were reproduced.

## Additions of 7 December 2026
- **System definition.** New section 0 and Figure 0 show the processes, in-use stock, flows and system boundary in the course notation.
- **Energy flow.** Electricity generation is derived from Eurostat gross production for 2019–2024 (nrg_bal_peh) and mean national capacity factors. See the new subsection in section 1 and Figure 9.
- **Distributed lifetime.** `run_mfa` has an optional Weibull retirement profile with a 20-year mean, shape 5.38 for PV and 10 for wind. It runs as a new sensitivity scenario. See Figure 13.
- **Bulk-material climate screen.** Section 7b adds steel, concrete, glass, plastics, polymers and glass/carbon composites with sourced low, central and high factors, plus a full-scope total. See Figure 12.
- **Result overviews.** Figure 10 shows cumulative inflow and end-of-life for every material. Figure 11 shows end-of-life flows and the same-year secondary-supply ceiling. Section 8.2 collects Figures 9–13.
- **Housekeeping.** The release adds ten references, 59 source-register rows, three report findings and seven QA checks. The notebook no longer displays the stray "92", which was the character count returned when runtime.json is written.

The baseline is unchanged. In the same software environment, all 46 result tables that the additions do not touch are byte-identical to those written by the 20 November notebook, including the five intensity_matrix_ tables. The ten extended tables keep every original row and gain rows. The exceptions are four QA rows whose counts grow with the extra scenario and outputs, and the seven scenario rows of the source register, which now also record the lifetime switch.

## Reproduce the results
1. Extract the ZIP and open ENV501_Austria_Croatia_MFA_Final.ipynb with a Python Jupyter kernel in a writable directory.
2. Install the packages listed in env501_results/runtime.json if needed. The scientific inputs are embedded in the notebook. Execution does not require a network connection.
3. Restart the kernel and run all cells in order. The notebook regenerates env501_results/ in the working directory. To preserve the supplied output for comparison, run the notebook from a separate empty directory.
4. Open the QA table in the output folder. The current run passed all 60 checks. A separate clean-kernel rerun reproduced all 79 files listed in manifest.csv byte for byte. Runtime and rendering differences can affect hashes across software environments.

## Data and supporting files
- inputs/: model input tables, including assumptions, source keys and production-route coefficients.
- data/raw/: the two archived project capacity extracts and matching OWID provider metadata. See the capacity discussion and dated references in the notebook for scope.
- env501_results/tables/: machine-readable results, QA, source register and sensitivity comparisons (63 tables).
- env501_results/figures/: fifteen figures. They comprise 00_system_definition, the seven baseline figures, the two paired criticality matrices and Figures 9–13.
- annex/: original cell inventory, change log, crosswalk for the 31 former CSV names, and the BibTeX bibliography.

Capacity units are identified by column (GW in the deployment and cohort tables). Electricity generation is in TWh per year. Material flows and climate burdens use separate units in the tables. Primary-route and published supply-mix climate results use different production boundaries. The bulk-material screen is reported separately and in a full-scope total. Use the named case consistently in the report.
