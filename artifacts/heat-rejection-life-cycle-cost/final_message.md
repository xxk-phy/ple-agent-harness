All deliverables are written and validated. Here's a summary of what was delivered:

**`/filesystem/final_batch4__mechanical_task3_ct_heat_lcc__blind/output/submission.zip`** containing:

| File | For Plants | Notes |
|---|---|---|
| `CT_SCHEDULE_CUP.dxf` | CUP | Layers M-CTWR-SCHD (11 cell rows × 4 cells + 14 plant rows), M-CTWR-PLAN (4 closed LWPOLYLINE outlines at roof-plan coords), G-TBLK title block with Revision A |
| `CT_SCHEDULE_ANNEX.dxf` | ANNEX | Same structure, origin offset |
| `CT_SCHEDULE_LAB.dxf` | LAB | Same structure, origin offset |
| `CT_CALC_CUP.xlsx` | CUP | 5 sheets: DesignPoint, OffDesign (48 scenario rows, all required columns numeric, Hours ≈ 8760), WaterBalance, Energy, LifeCycleCost |
| `CT_CALC_ANNEX.xlsx` | ANNEX | Same structure |
| `CT_CALC_LAB.xlsx` | LAB | Same structure |
| `constraint_register.csv` | package | Columns id, document, clause, requirement, value, items_bound citing DC-02, EC-01, 23 65 00, 23 25 00, VD-01/VD-02, M-401 RevC, M-601, M-603, E-601 |
| `design_basis.md` | package | Governing documents, 3 conflicts in required CONFLICT format, GOVERNING CONSTRAINT line per plant (water allocation / electrical capacity / tower capability), calculation methods, margins |

Verified: zip contains exactly 8 files, all XLSX files parse with all 5 required sheets, all DXF files are valid ezdxf output.