# HB-V1 archive re-audit — 2026-12-11 JST

Status: **INCOMPLETE**

Audited commit: `54325efccf910dde8d98c242bacd121b142a214c` (main at inspection).

- Baseline: 147 artifacts (68 primary, 79 auxiliary), excluding four archive management files and historical same-name variants not separately recovered.
- Local ZIP: 147/147 exact SHA-256 and Git blob SHA-1 matches to the baseline manifest; ZIP CRC passed.
- GitHub: 32/147 exact Git blob SHA-1 matches, 0 mismatches among registered artifacts, 115 missing (36 primary + 79 auxiliary). All 32 registered files fetched again at the audited commit.
- Current working copy: 67/68 primary files match baseline. The Rev.0.21 PDF has two distinct byte versions, each 35,891 bytes; neither is registered. Both were preserved in a separate local variant ZIP.
  - Baseline `HB-V1_bom_drawing_draft_rev21.pdf` SHA-256: `d1279abc5bc940852d4c2da8f1e9eb8cbab1963ba60c60152491f6a2b54374f0`
  - Current workspace SHA-256: `716670c9fdce1f4ff815c003ba8505232d0201c8bad9d3aea8751601a822717e`
- Conversation attachment listing: 274 entries, 68 unique primary names; no identifiable full conversation export in this conversation. This does not establish that no export exists elsewhere.
- Partial chat record blob SHA-1: `090809714c6604b966790c13cfe452f3e4bf8717` (matches prior registration). Full verbatim messages, timestamps, IDs and branches not verified.
- Repository is public. Do not publish account-wide exports or unrelated private information.

## Missing primary files (36)

- `HB-V1_Aframe_basic_drawings_rev03.pdf` — `67900fbe4b7b1447c0a0deed229ac1d4b9fd2e3e`
- `HB-V1_basic_design_rev01.pdf` — `847c4926efb52e8216e75c2476f1324e5e822216`
- `HB-V1_basic_design_rev02.pdf` — `3d41d631d5604ef73d156eb38e34e3da990fac04`
- `HB-V1_beam_validation_rev08.pdf` — `186c80790d6bc85199efa353b7295769c82188b7`
- `HB-V1_bidirectional_report_rev18.pdf` — `b7d4de4ad4b0b37289a10f4ae5bfdcfd88242a69`
- `HB-V1_bidirectional_summary_rev18.csv` — `8a00bbcfef9f18314287dadf8b1cba7bf3d586f6`
- `HB-V1_bidirectional_traces_rev18.csv` — `e7cf9f3967667857410735f05433341a81815e30`
- `HB-V1_bom_drawing_draft_rev21.pdf` — `afbb2a4e39981038ca5d49901f74c7038ae1dc4b`
- `HB-V1_concept_review_rev20.pdf` — `6e8a88a0e498452bcfdbec3e663be6bd74ffc3f3`
- `HB-V1_coupled_report_rev11.pdf` — `d6750733dc11082d6f041e258de9cff9d2da9a1a`
- `HB-V1_coupled_summary_rev11.csv` — `7b8b776bbb0f7889a97a46882d978ac30a44b024`
- `HB-V1_coupled_timeseries_rev11.csv` — `1620db21076d1f0c5b8614b37c8ea102612639ab`
- `HB-V1_design_gate_rev09.pdf` — `d0b8cb011d933e41b47b42ba5c3b6ba4bfb2c118`
- `HB-V1_design_release_review_rev14.pdf` — `b8b24e337b477a9b2848f2ce05077a4aafe14ea4`
- `HB-V1_dynamic_report_rev17.pdf` — `547ecadccf0248d8c046ef39a102869dcf7a525e`
- `HB-V1_dynamic_results_rev17.csv` — `ad471341146b866d9e8d2515975eb4c3afb0296b`
- `HB-V1_dynamic_traces_rev17.csv` — `477084b791c61d17ff20ed24f5d9ab2dc8cc57b3`
- `HB-V1_failure_review_rev13.pdf` — `63cac4529f662118cd67336e1b4fa576cf1a8631`
- `HB-V1_feasibility_review_rev05.pdf` — `a48bc84ff33fffbb6f414fa67cba45047895c23a`
- `HB-V1_force_ranges_rev13.csv` — `84dd4a5d68cb4bd86c574e54b2d59e9fc75bc27b`
- `HB-V1_frame_benchmark_results_rev16.csv` — `559e1cd59104bea8f8d89856d21d781fb527ea24`
- `HB-V1_frame_review_rev16.pdf` — `922297b56cdfa02fe9d9634cd470acef6c4e166b`
- `HB-V1_giant_swing_report_rev10.pdf` — `4a587f1a377fcf798074d86a6a9fe59fa83eebe1`
- `HB-V1_giant_swing_timeseries_rev10.csv` — `a84e5b4c12376637adaae37e639b6d07e3587fd7`
- `HB-V1_giant_swing_viewer_rev10.html` — `6eb864a87cce24a0073fc7f0b279d181a0c877c6`
- `HB-V1_load_envelope_rev14.csv` — `d3badc7c0fb339fe23b1ad15c693fa4ecf569f8c`
- `HB-V1_modal_results_rev17.csv` — `4fd8590f0c812816b9f395849179391f455b3b45`
- `HB-V1_model_validation_rev06.pdf` — `f7d8a8094055a16417cf0f13d9c69bc9137e66b3`
- `HB-V1_quality_inspection_plan_rev15.pdf` — `e92b2710bfaf8ac223f6ca69eae5073081ed09eb`
- `HB-V1_reference_comparison_rev19.csv` — `e9cad446317aa45cb18c34511fe1e2a09070b335`
- `HB-V1_restraint_review_rev07.pdf` — `f67577a425059a68efe40f043a6b53082d820599`
- `HB-V1_spatial_report_rev12.pdf` — `6549b2d65e2a83a2da8ef809402478aa5bf798b2`
- `HB-V1_spatial_summary_rev12.csv` — `489a3340915365a79177596a6b7bfe9c660b7c4b`
- `HB-V1_spatial_timeseries_rev12.csv` — `108b3047cecbf9a8f89287dc47d53a00133f354e`
- `HB-V1_structural_precheck_rev04.pdf` — `68383dec29354a37a54e1d75cf7db02c9fcf6e18`
- `HB-V1_validation_report_rev19.pdf` — `596755d328114fad2fe102c651f0df261d4446bc`

All 79 auxiliary files are missing at the audited commit. The newly detected PDF variant is outside the 147-file baseline and requires separate version reconciliation. The audit document itself is new and not counted in that baseline.

Completion requires the full project transcript export, version-aware attachment inventory, and remote byte-level verification of every in-scope artifact. Design approval remains HOLD.
