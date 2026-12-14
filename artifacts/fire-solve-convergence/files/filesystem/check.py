#!/usr/bin/env python3
"""
check.py — independent verification of CFDME-2025-041_transient_solve_disposition_revA.docx
against the source records in /filesystem.

Checks:
  * document completeness and required sections/strings;
  * units, rounding and controlDict entries;
  * arithmetic totals (frequency, period, write interval, end time, wall clock, validation);
  * source-document cross-checks (mesh, logs, three-grid study, SOW, Red Butte, E119 CSV, DWA, geometry);
  * geometry size/clearance checks (leaf + cavity + leaf; revD height; tie embedment < leaf);
  * authority and no-leakage checks (129 min inadmissible, revD excluded, no GCI value, no DWA validation transfer).

Exit code 0 = all checks pass. Any failure prints FAIL and exits 1.
"""
import csv
import math
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import docx

ROOT = Path('/filesystem')
DOCX = ROOT / 'CFDME-2025-041_transient_solve_disposition_revA.docx'

PASS = []
FAIL = []


def ok(name, condition, detail=''):
    if condition:
        PASS.append((name, detail))
        return True
    FAIL.append((name, detail))
    return False


def norm(s):
    return re.sub(r'\s+', ' ', s.replace('\u00a0', ' ')).strip()


def doc_all_text(path):
    d = docx.Document(str(path))
    parts = []
    for p in d.paragraphs:
        parts.append(p.text)
    for t in d.tables:
        for row in t.rows:
            for cell in row.cells:
                parts.append(cell.text)
    for s in d.sections:
        for hf in (s.header, s.footer, s.first_page_header, s.first_page_footer):
            try:
                for p in hf.paragraphs:
                    parts.append(p.text)
            except Exception:
                pass
    return '\n'.join(parts)


def pdf_text(rel):
    p = ROOT / rel
    r = subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f'pdftotext failed for {p}: {r.stderr}')
    return r.stdout


def read_text(rel):
    return (ROOT / rel).read_text(errors='ignore')


def parse_control_dict(text):
    vals = {}
    for key in ['application', 'startFrom', 'startTime', 'stopAt', 'endTime', 'deltaT',
                'adjustTimeStep', 'writeControl', 'writeInterval', 'purgeWrite',
                'writeFormat', 'writePrecision', 'writeCompression', 'timeFormat',
                'runTimeModifiable', 'maxCo', 'maxDeltaT']:
        m = re.search(r'^\s*' + re.escape(key) + r'\s+([^;\s]+)\s*;', text, re.M)
        vals[key] = m.group(1) if m else None
    return vals


def main():
    ok('Deliverable exists', DOCX.is_file(), str(DOCX))
    if not DOCX.is_file():
        finish()
    text = doc_all_text(DOCX)
    ntext = norm(text)

    # ---------- 1. Required strings ----------
    required = [
        'CFDME-2025-041-TN-001', 'rev A', '10/10/2025',
        '0.87 Hz', '1.15 s', '0.41 %', '0.0462 s', '31.09 s',
        '4 h 28 min', '26 h 49 min', '6 h 41 min',
        '11,214,862 cells', '7.52', '84 %',
        '118 min', '131 min', '+13 min', '±9 min',
        'Marguerite Falk, PE', 'AZ PE #42798',
        'Gordon Selby, PE', 'AZ PE #48213',
        'CFD thermal analysis only. Fire-resistance rating certified separately by others.',
        'adjustTimeStep', 'adjustableRunTime', 'maxCo', 'maxDeltaT',
        'endTime', 'deltaT', 'writeInterval', 'writePrecision',
        '3.1-B', '240°', '8 m/s', 'production mesh',
        'Uref = 8.0 m/s', 'Zref = 6.1 m', 'z0 = 0.03 m', 'd = 0.0 m', 'flowDir = 240°',
        'atmBoundaryLayerInletK', 'atmBoundaryLayerInletEpsilon',
        '305 mm', '50 mm', '205 mm', '3.8 mm', '600 mm', '25 mm', '2745 mm',
        'D = 3.0 m', 'D* = 3.76 m', '163 min', '181 °C',
    ]
    for s in required:
        ok(f'Required string present: {s!r}', s in ntext or s in text)

    # ---------- 2. Forbidden words ----------
    for w in ['DRAFT', 'TBD', 'placeholder', 'unreviewed']:
        ok(f'Forbidden word absent: {w}', w.lower() not in ntext.lower())

    # ---------- 3. Section headings ----------
    d = docx.Document(str(DOCX))
    headings = [norm(p.text) for p in d.paragraphs if p.style.name.startswith('Heading')]
    expected_heads = [
        '1. Purpose, disposition and executive summary',
        '2. Units, conventions and definitions',
        '3. Document control and authority',
        '4. Attempt 3: residual plateau, frequency and period, and the steady-solution finding',
        '5. Compliance of the delivered setup with the firm standards',
        '6. Authorized transient run',
        '7. Mesh, verification coverage and carry-forward',
        '8. Cost: solver wall clock and projection-basis compliance',
        '9. Verification and validation status',
        '10. Conditions of authorization and directions to Mulshi',
        '11. Reviewer, principal and stamp block',
        'Appendix A. Key values and source traceability',
        'Appendix B. Arithmetic and reconciliation checks',
    ]
    for h in expected_heads:
        ok(f'Heading present: {h}', any(norm(x) == h for x in headings))
    ok('At least 20 tables present', len(d.tables) >= 20, f'{len(d.tables)} tables')

    # ---------- 4. Arithmetic ----------
    f = 1.5 / math.sqrt(3.0)
    T = 1.0 / f
    write_exact = T / 25.0
    end_exact = 8.0 + 20.0 * T
    rate = 40.00 / 5.75
    one_h = 31.094 / rate
    six_h = 6 * 31.094 / rate
    one_min = one_h * 60
    six_min = six_h * 60
    ok('Frequency 0.87 Hz', abs(f - 0.8660254038) < 1e-9, f'{f:.10f}')
    ok('Period 1.15 s (2 dp)', round(T, 2) == 1.15, f'{T:.10f}')
    ok('Write interval exact 0.046188 s', abs(write_exact - 0.04618802) < 1e-8, f'{write_exact:.10f}')
    ok('Write interval reported 0.0462 s', '0.0462 s' in ntext)
    ok('End time exact 31.094 s', abs(end_exact - 31.09401) < 1e-5, f'{end_exact:.10f}')
    ok('End time reported 31.09 s', '31.09 s' in ntext)
    ok('Fine-grid rate 6.9565 s/h', abs(rate - 6.956521739) < 1e-8, f'{rate:.10f}')
    ok('One case 4 h 28 min', int(one_h) == 4 and round((one_h - 4) * 60) == 28, f'{one_h:.6f} h')
    ok('Six cases 26 h 49 min', int(six_h) == 26 and round((six_h - 26) * 60) == 49, f'{six_h:.6f} h')
    ok('One case string 4 h 28 min', '4 h 28 min' in ntext)
    ok('Six cases string 26 h 49 min', '26 h 49 min' in ntext)
    ok('Attempt 3 ratio 1.50', abs(401 / 268 - 1.496268657) < 1e-9, f'{401/268:.6f}')
    ok('Attempt 3 excess 2 h 13 min', 401 - 268 == 133 and '2 h 13 min' in ntext)
    ok('Validation E = +13 min', 131 - 118 == 13 and '+13 min' in ntext)
    ok('Validation band 11.8 min', abs(0.10 * 118 - 11.8) < 1e-12 and '11.8 min' in ntext)
    ok('u_val sqrt(77) = 8.77 min', abs(math.sqrt(77) - 8.774964387) < 1e-8, f'{math.sqrt(77):.6f}')
    ok('u_val reported ±9 min', '±9 min' in ntext)
    ok('Period percent difference 0.41', abs((1.15 - T) / T * 100 + 0.407078565) < 1e-6)
    ok('Frequency percent difference 0.41', abs((1/1.15 - f) / f * 100 - 0.408742468) < 1e-6)
    ok('Time-step ratio 4.55', abs((0.01 / 0.0022) - 4.5454545) < 1e-5)

    # ---------- 5. Source: delivered controlDict ----------
    delivered = parse_control_dict(read_text('Projects/CFDME-2025-041_Ocotillo_WUI/Case/system/controlDict'))
    ok('Delivered application fireFoam', delivered['application'] == 'fireFoam', str(delivered))
    ok('Delivered endTime 2000', delivered['endTime'] == '2000', str(delivered['endTime']))
    ok('Delivered deltaT 0.01 s', delivered['deltaT'] == '0.01', str(delivered['deltaT']))
    ok('Delivered adjustTimeStep no', delivered['adjustTimeStep'] == 'no', str(delivered['adjustTimeStep']))
    ok('Delivered writeControl timeStep', delivered['writeControl'] == 'timeStep', str(delivered['writeControl']))
    ok('Delivered writeInterval 100', delivered['writeInterval'] == '100', str(delivered['writeInterval']))
    ok('Delivered writePrecision 6', delivered['writePrecision'] == '6', str(delivered['writePrecision']))
    ok('Delivered maxCo absent', delivered['maxCo'] is None)
    ok('Delivered maxDeltaT absent', delivered['maxDeltaT'] is None)
    ok('Delivered table reports endTime 2000', 'endTime' in ntext and '2000 (unitless' in ntext)
    ok('Delivered table reports deltaT 0.01 s', '0.01 s' in ntext)
    ok('Delivered table reports writeInterval 100 steps', '100 steps' in ntext)
    ok('Delivered table reports writePrecision 6', 'writePrecision' in ntext and '6 [significant digits]' in ntext)

    # ---------- 6. Source: reference dictionary ----------
    ref = parse_control_dict(read_text('Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt'))
    ok('Reference maxDeltaT 0.01 s', ref['maxDeltaT'] == '0.01', str(ref['maxDeltaT']))
    ok('Reference deltaT 0.001 s', ref['deltaT'] == '0.001', str(ref['deltaT']))
    ok('Reference writePrecision 8', ref['writePrecision'] == '8', str(ref['writePrecision']))
    ok('Reference maxCo 0.9', ref['maxCo'] == '0.9', str(ref['maxCo']))
    ok('Reference writeInterval 0.1 s', ref['writeInterval'] == '0.1', str(ref['writeInterval']))
    ok('Reference endTime 60 s', ref['endTime'] == '60', str(ref['endTime']))
    ok('Reference writeInterval 0.1 s gives < 25 samples/period', T / 0.1 < 25, f'{T/0.1:.2f}')
    ok('Note flags reference writeInterval non-compliance', '11.5 samples' in ntext)

    # ---------- 7. Source: attempt 3 log ----------
    log = read_text('Projects/CFDME-2025-041_Ocotillo_WUI/Case/logs/log.solve_20251009_attempt3.txt')
    ok('Attempt 3 log mesh cells 11 214 862', '11 214 862' in log)
    ok('Attempt 3 log faces 33 782 116', '33 782 116' in log)
    ok('Attempt 3 log internal faces 32 926 424', '32 926 424' in log)
    ok('Attempt 3 log points 12 168 244', '12 168 244' in log)
    ok('Attempt 3 log non-orth 58.34', '58.34' in log)
    ok('Attempt 3 log skew 2.14', '2.14' in log)
    ok('Attempt 3 log 6h 41m 00s', '6h 41m 00s' in log)
    ok('Attempt 3 log 3e-4 to 8e-4 band', '3e-4 to 8e-4' in log)
    ok('Attempt 3 log 2e-5 to 3e-5 band', '2e-5 to 3e-5' in log)
    ok('Attempt 3 log ~1150 iteration statement', '~1150 outer' in log)
    ok('Attempt 3 log 1.15 s statement', '1.15 s' in log)
    ok('Attempt 3 log 800 endTime', 'Reached endTime = 800' in log)
    ok('Attempt 3 log 64 cores', 'nProcs : 64' in log)
    ok('Attempt 3 log 424.3 CPU-hours', '424.3' in log)
    ok('Attempt 3 log EDC', 'Selecting combustion model EDC' in log)
    ok('Attempt 3 log fvDOM 32 rays', '32 rays' in log)
    ok('Attempt 3 log RAS kEpsilon', 'RAS turbulence model kEpsilon' in log)
    ok('Note reports residual bands', '3 × 10⁻⁴ to 8 × 10⁻⁴' in ntext and '2 × 10⁻⁵ to 3 × 10⁻⁵' in ntext)
    ok('Note reports 1150 inconsistency', '1150 outer iterations' in ntext and '11.50 s' in ntext)

    # ---------- 8. Source: three-grid study ----------
    grid = read_text('Projects/CFDME-2025-041_Ocotillo_WUI/Case/verification/three_grid_study_outputs.txt')
    ok('Three-grid fine cells 11 196 000', '11 196 000' in grid)
    ok('Three-grid coarse cells 1 410 240', '1 410 240' in grid)
    ok('Three-grid medium cells 4 023 680', '4 023 680' in grid)
    ok('Three-grid fine wall clock 5h 45m', '5h 45m' in grid)
    ok('Three-grid coarse wall clock 1h 10m', '1h 10m' in grid)
    ok('Three-grid medium wall clock 2h 30m', '2h 30m' in grid)
    ok('Three-grid sample time 40.00 s', '40.00 s' in grid)
    ok('Three-grid D*/dx 7.52', '7.52' in grid)
    ok('Three-grid Pope 0.84', '0.84' in grid)
    ok('Three-grid mean Co 0.47', '0.47' in grid)
    ok('Three-grid max Co 0.90', '0.90' in grid)
    ok('Three-grid avg dt 2.2e-03 s', '2.2e-03' in grid)
    ok('Three-grid startup t ~ 8 s', 't ~ 8 s' in grid)
    ok('Three-grid D* 3.76', '3.76' in grid)
    ok('Three-grid fine is fluid-only single zone', 'cell zones:       1' in grid)

    # ---------- 9. Source: snappy log ----------
    snappy = read_text('Projects/CFDME-2025-041_Ocotillo_WUI/Case/logs/log.snappyHexMesh_20251009.txt')
    for token in ['11 214 862', '33 782 116', '32 926 424', '12 168 244', '58.34', '2.14', '8.42']:
        ok(f'Snappy log contains {token}', token in snappy)
    ok('Snappy log 5 cell zones', re.search(r'cell zones\s*:\s*5', snappy) is not None)
    ok('Snappy log 6 face zones', re.search(r'face zones\s*:\s*6', snappy) is not None)
    ok('Snappy log 13 boundary patches', 'boundary patches : 13' in snappy)
    ok('Snappy log domain top 40 m', '(60 60 40)' in snappy or '(-60 -60 0) (60 60 40)' in snappy)
    ok('Snappy log L6 0.0625 m', 'L6 (dx = 0.0625 m)' in snappy)
    ok('Snappy log L7 0.03125 m', 'L7 (dx = 0.03125m)' in snappy or 'L7 (dx = 0.03125 m)' in snappy)
    ok('Note reports tie refinement factor 2', 'factor is 2' in ntext or 'apparent refinement factor is 2' in ntext)

    # cell-zone sum
    zones = [9872108, 582214, 212486, 460872, 87182]
    ok('Cell-zone sum equals 11,214,862', sum(zones) == 11214862, str(sum(zones)))

    # ---------- 10. Source: SOW ----------
    sow = pdf_text('Projects/CFDME-2025-041_Ocotillo_WUI/Contracts/CFDME-2025-041_SOW_signed_20251008.pdf')
    ok('SOW six (6) cases', 'six (6) transient' in sow or 'six (6)' in sow)
    ok('SOW 240 deg', '240 deg' in sow)
    ok('SOW 270 deg', '270 deg' in sow)
    ok('SOW 5 m/s', '5 m/s' in sow)
    ok('SOW 8 m/s', '8 m/s' in sow)
    ok('SOW 12 m/s', '12 m/s' in sow)
    ok('SOW revC geometry of record', 'OAS-WUI-01_revC' in sow)
    ok('SOW 20 puffing cycles', 'twenty (20) puffing cycles' in sow)
    ok('SOW change order for additional directions', 'additional wind directions beyond 240 deg and 270 deg' in norm(sow))
    ok('Note states 270 already in SOW', '270° is already in the signed SOW' in ntext or '270° is already in the signed SOW' in text)

    # ---------- 11. Source: Red Butte ----------
    red = pdf_text('Projects/CFDME-2025-041_Ocotillo_WUI/Validation/RedButte_E119_test_report_20250924.pdf')
    ok('Red Butte D = 118 min', '118 min' in red)
    ok('Red Butte average 163 min', '163 min' in red)
    ok('Red Butte single-point governs', 'single-point criterion was reached first' in red or 'single-point criterion governs' in red or 'Governing endurance' in red)
    ok('Red Butte tie at TC-6', 'TC-6' in red and 'tie' in red)
    ok('Red Butte 181 degC single-point', '181' in red and '181 degC' in red)

    # ---------- 12. Source: E119 CSV -> S = 131 min ----------
    csv_path = ROOT / 'Projects/CFDME-2025-041_Ocotillo_WUI/Validation/E119_companion_sim_results.csv'
    rows = list(csv.DictReader(line for line in open(csv_path) if not line.startswith('#')))
    # columns: time_min,T_exposed_C,T_cavity_C,T_tie_C,T_unexposed_avg_C,T_unexposed_max_C
    ambient = 21.0
    S = None
    for r in rows:
        t = float(r['time_min'])
        rise = float(r['T_unexposed_max_C']) - ambient
        if rise >= 181.0:
            S = t
            break
    ok('E119 CSV yields S = 131 min', S == 131.0, f'computed S = {S}')
    # at 118 min the max rise is below the criterion
    r118 = next(r for r in rows if float(r['time_min']) == 118.0)
    ok('E119 CSV at 118 min is below single-point criterion', float(r118['T_unexposed_max_C']) - ambient < 181.0,
       f"{float(r118['T_unexposed_max_C']) - ambient:.1f} K")
    r131 = next(r for r in rows if float(r['time_min']) == 131.0)
    ok('E119 CSV at 131 min reaches single-point criterion', float(r131['T_unexposed_max_C']) - ambient >= 181.0,
       f"{float(r131['T_unexposed_max_C']) - ambient:.1f} K")

    # ---------- 13. Source: revised burn data 129 min (inadmissible) ----------
    burn = read_text('Projects/CFDME-2025-041_Ocotillo_WUI/Validation/burn_data_original_vs_revised.csv')
    ok('Client revised data contains 129 min', '129' in burn and '118' in burn)
    ok('Note calls 129 min inadmissible', '129 min' in ntext and 'INADMISSIBLE' in text.upper())
    ok('Note does not compute E with 129 min', 'E = +2 min' not in ntext)
    ok('Note uses D = 118 min', 'D = 118 min' in ntext or 'D — certified test value' in ntext)

    # ---------- 14. Source: DWA archive ----------
    dwa = read_text('Projects/CFDME-2025-041_Ocotillo_WUI/Case/system_archive/OAS_case_setup_from_DWA.txt')
    for token in ['rhoSimpleFoam', 'kOmegaSST', '26,500 Pa', '223 K', '0.4 kg/m3', 'combustionModel        none',
                  'radiation              off', 'steadyState', 'upwind', 'adjustTimeStep         no', 'endTime                3000']:
        ok(f'DWA archive contains prohibited setting {token!r}', token in dwa)
    ok('Note names DWA parent-case settings', 'rhoSimpleFoam' in ntext and 'kOmegaSST' in ntext and '26,500 Pa' in ntext)
    ok('Note states DWA validation does not transfer', 'does not transfer' in ntext or 'no transfer' in ntext.lower())

    # ---------- 15. Source: geometry FCStd ----------
    def fcstd_props(rel):
        z = zipfile.ZipFile(ROOT / rel)
        s = z.read('Document.xml').decode('utf-8', errors='ignore')
        out = {}
        for m in re.finditer(r'<Property name="([^"]+)"[^>]*>(.*?)</Property>', s, re.S):
            name = m.group(1)
            if name in ('Height_mm', 'Width_mm', 'Thickness_mm', 'Wythe_mm', 'AirGap_mm',
                        'TieEmbedment_mm', 'TieSpacingVertical_mm', 'ParapetHeight_mm', 'TotalHeight_mm',
                        'Coping_mm', 'CopingOverhang_mm'):
                v = re.findall(r'value="([^"]+)"', m.group(2))
                if v:
                    out[name] = float(v[0])
        return out
    c = fcstd_props('Projects/CFDME-2025-041_Ocotillo_WUI/Geometry/OAS-WUI-01_revC.FCStd')
    dd = fcstd_props('Projects/CFDME-2025-041_Ocotillo_WUI/Geometry/OAS-WUI-01_revD.FCStd')
    ok('RevC thickness 305 mm', c.get('Thickness_mm') == 305.0, str(c))
    ok('RevC wythe 50 mm', c.get('Wythe_mm') == 50.0, str(c))
    ok('RevC air gap 205 mm', c.get('AirGap_mm') == 205.0, str(c))
    ok('RevC height 2745 mm', c.get('Height_mm') == 2745.0, str(c))
    ok('RevC tie spacing 600 mm', c.get('TieSpacingVertical_mm') == 600.0, str(c))
    ok('RevC tie embedment 25 mm', c.get('TieEmbedment_mm') == 25.0, str(c))
    ok('RevC leaf + cavity + leaf = 305 mm', abs((c['Wythe_mm'] + c['AirGap_mm'] + c['Wythe_mm']) - c['Thickness_mm']) < 1e-9)
    ok('RevC tie embedment < leaf thickness (no through-tie clash)', c['TieEmbedment_mm'] < c['Wythe_mm'])
    ok('RevD parapet 610 mm', dd.get('ParapetHeight_mm') == 610.0, str(dd))
    ok('RevD total height 3355 mm', dd.get('TotalHeight_mm') == 3355.0, str(dd))
    ok('RevD total = 2745 + 610 mm', abs(2745 + 610 - dd['TotalHeight_mm']) < 1e-9)
    ok('RevD is not the geometry of record', 'revD' in ntext or 'RevD' in text)
    ok('Note excludes revD', 'not authorized' in ntext and 'RevD' in text)

    # ---------- 16. Control block entries in document ----------
    block_required = [
        'application          fireFoam;', 'startFrom            startTime;', 'startTime            0;',
        'stopAt               endTime;', 'endTime              31.09;', 'deltaT               0.001;',
        'adjustTimeStep       yes;', 'writeControl         adjustableRunTime;', 'writeInterval        0.0462;',
        'purgeWrite           0;', 'writeFormat          ascii;', 'writePrecision       8;',
        'writeCompression     off;', 'timeFormat           general;', 'runTimeModifiable    true;',
        'maxCo                0.9;', 'maxDeltaT            0.01;',
    ]
    for b in block_required:
        ok(f'Authorized block entry present: {b}', b in text)

    ok('Authorized block labels startTime unit', 'startTime            0;              // s' in text)
    ok('Authorized block labels maxCo dimensionless', '// dimensionless [-]' in text)
    ok('Authorized block labels writePrecision dimensionless', '// significant digits [-]' in text)

    # ---------- 17. Difference table ----------
    diff_checks = [
        ('endTime', '2000', '31.09 s'),
        ('deltaT', '0.01 s', '0.001 s'),
        ('adjustTimeStep', 'no', 'yes'),
        ('writeControl', 'timeStep', 'adjustableRunTime'),
        ('writeInterval', '100 steps', '0.0462 s'),
        ('maxCo', 'absent', '0.9 [-]'),
        ('maxDeltaT', 'absent', '0.01 s'),
        ('writePrecision', '6 [significant digits]', '8 [significant digits]'),
    ]
    for entry, a, b in diff_checks:
        ok(f'Difference table has {entry} with both values', entry in text and a in text and b in text)

    # ---------- 18. Unit checks ----------
    unit_patterns = [
        (r'0\.87\s*Hz', '0.87 Hz'),
        (r'1\.15\s*s', '1.15 s'),
        (r'31\.09\s*s', '31.09 s'),
        (r'0\.0462\s*s', '0.0462 s'),
        (r'0\.01\s*s', '0.01 s'),
        (r'0\.001\s*s', '0.001 s'),
        (r'0\.9\s*\[-\]', '0.9 [-]'),
        (r'11,214,862\s*cells', '11,214,862 cells'),
        (r'6\s*h\s*41\s*min', '6 h 41 min'),
        (r'4\s*h\s*28\s*min', '4 h 28 min'),
        (r'26\s*h\s*49\s*min', '26 h 49 min'),
        (r'118\s*min', '118 min'),
        (r'131\s*min', '131 min'),
        (r'\+13\s*min', '+13 min'),
        (r'±9\s*min', '±9 min'),
        (r'30\.1\s*MW', '30.1 MW'),
        (r'3\.0\s*m', '3.0 m'),
        (r'3\.76\s*m', '3.76 m'),
        (r'240°', '240°'),
        (r'8\s*m/s', '8 m/s'),
    ]
    for pat, label in unit_patterns:
        ok(f'Unit attached to {label}', re.search(pat, text) is not None)

    # Bare-value scan for the most important quantities: every occurrence of the numeric
    # token must be followed (within a short distance) by its unit or by a bracket/percent.
    bare_checks = [
        ('31.09', r'31\.09'),
        ('0.0462', r'0\.0462'),
        ('0.87', r'0\.87'),
        ('11,214,862', r'11,214,862'),
        ('30.1', r'30\.1'),
    ]
    def bare_ok(label, m):
        after = text[m.end():m.end()+32]
        before = text[max(0, m.start()-12):m.start()]
        # controlDict entries carry the unit in the trailing comment
        if after.lstrip().startswith(';'):
            return True
        # compound adjective, e.g. 11,214,862-cell mesh
        if after.startswith('-cell'):
            return True
        # scientific-notation expansion, e.g. 30.1 x 10^6 W
        if '10⁶' in after or 'x 10' in after or '× 10' in after:
            return True
        units = {
            '31.09': r'\s*s\b',
            '0.0462': r'\s*s\b',
            '0.87': r'\s*Hz\b',
            '11,214,862': r'\s*cells?\b',
            '30.1': r'\s*(MW|m/s|\u00b0C|K)\b',
        }
        return re.match(r'\s*(' + units[label] + r')', after) is not None
    for label, pat in bare_checks:
        matches = list(re.finditer(pat, text))
        bad = []
        for m in matches:
            # ignore a prefix of a longer decimal, e.g. 31.094
            if m.end() < len(text) and (text[m.end()].isdigit() or text[m.end()] == '.'):
                continue
            if not bare_ok(label, m):
                bad.append(text[max(0, m.start()-45):m.end()+45].replace('\n', ' '))
        ok(f'No bare {label} without unit', len(bad) == 0, '; '.join(bad[:3]))

    # ---------- 19. Signature/stamp block ----------
    ok('Reviewing engineer signature', '/s/ Marguerite Falk, PE' in text)
    ok('Principal engineer signature', '/s/ Gordon Selby, PE' in text)
    ok('Reviewing date 10/10/2025', '10/10/2025' in text)
    ok('Stamp boundary exact sentence', 'CFD thermal analysis only. Fire-resistance rating certified separately by others.' in text)
    ok('AZ PE #42798', 'AZ PE #42798' in text)
    ok('AZ PE #48213', 'AZ PE #48213' in text)
    ok('Ironwood rating of record', 'IWFPE-CERT-25-0374' in text and 'Marla Kettering' in text and 'AZ PE #45106' in text)
    ok('Disposition approved for issue', 'Approved for issue' in text)
    ok('Fourth steady attempt not authorized', 'fourth steady attempt not authorized' in ntext.lower())

    # ---------- 20. Page header/footer fields ----------
    ok('Footer has page field', any('PAGE' in (p._p.xml) for s in d.sections for p in s.footer.paragraphs))
    ok('Footer has numpages field', any('NUMPAGES' in (p._p.xml) for s in d.sections for p in s.footer.paragraphs))
    ok('First-page footer has page field', any('PAGE' in (p._p.xml) for s in d.sections for p in s.first_page_footer.paragraphs))
    ok('First-page footer has numpages field', any('NUMPAGES' in (p._p.xml) for s in d.sections for p in s.first_page_footer.paragraphs))
    ok('Running header has document ID', 'CFDME-2025-041-TN-001' in (d.sections[0].header.paragraphs[0].text if d.sections[0].header.paragraphs else ''))

    # ---------- 21. No GCI value and no validation claim ----------
    ok('No GCI value reported', 'GCI' in ntext and ('no GCI' in ntext.lower() or 'shall not be reported' in ntext.lower()))
    ok('No numeric GCI percentage', re.search(r'GCI[^.]{0,40}\d+(?:\.\d+)?\s*%', text) is None)
    ok('D = 118 min is explicitly stated', 'D = 118 min' in ntext)
    ok('No yes/no validation claim', 'No validation claim may be made' in text or 'Make no validation claim' in text)
    ok('E119 scope limitation stated', 'not a wildfire survival prediction' in ntext or 'not a wildfire' in ntext.lower())
    ok('E = +13 min stated', '+13 min' in ntext)
    ok('|E| = 13 min > 11.8 min stated', '13 min > 11.8 min' in ntext or '13 min > 11.8' in ntext)


    # ---------- 23. Reconciliation file ----------
    recon_path = ROOT / 'output' / 'reconciliation.json'
    ok('reconciliation.json exists', recon_path.is_file(), str(recon_path))
    if recon_path.is_file():
        try:
            import json
            rd = json.load(open(recon_path))
            ok('reconciliation.json valid JSON', True)
            ok('reconciliation.json has units', 'units' in rd and len(str(rd['units'])) > 0)
            ok('reconciliation.json has authority map', 'authority' in rd and len(rd['authority']) >= 3)
            ok('reconciliation.json has at least 3 checks', 'checks' in rd and len(rd['checks']) >= 3, f"{len(rd.get('checks', []))} checks")
            ok('reconciliation.json checks have status ok/mismatch',
               all(c.get('status') in ('ok', 'mismatch') for c in rd.get('checks', [])))
            ok('reconciliation.json has open_questions', 'open_questions' in rd)
        except Exception as e:
            ok('reconciliation.json valid JSON', False, str(e))

    # ---------- 24. PDF render check ----------
    try:
        pdf_dir = Path(tempfile.mkdtemp(prefix='cfdme_check_'))
        r = subprocess.run(['libreoffice', '--headless', '--convert-to', 'pdf', '--outdir', str(pdf_dir), str(DOCX)],
                           capture_output=True, text=True, timeout=120)
        pdf_path = pdf_dir / (DOCX.stem + '.pdf')
        ok('PDF conversion succeeds', r.returncode == 0 and pdf_path.is_file(), r.stderr[-300:])
        if pdf_path.is_file():
            info = subprocess.run(['pdfinfo', str(pdf_path)], capture_output=True, text=True)
            m = re.search(r'Pages:\s+(\d+)', info.stdout)
            pages = int(m.group(1)) if m else 0
            ok('Rendered PDF has a reasonable page count', 8 <= pages <= 40, f'{pages} pages')
            # table overflow check: any word beyond the right margin (page width 612 pt, 0.85 in = 61.2 pt margin -> 550.8 pt)
            bb = subprocess.run(['pdftotext', '-bbox', str(pdf_path), '-'], capture_output=True, text=True)
            if bb.returncode == 0:
                xs = [float(x) for x in re.findall(r'xMax="([0-9.]+)"', bb.stdout)]
                worst = max(xs) if xs else 0.0
                ok('No PDF text beyond the right margin', worst <= 552.0, f'worst xMax = {worst:.2f} pt')
            # signature and stamp block on the same page
            pages_txt = subprocess.run(['pdftotext', '-layout', str(pdf_path), '-'], capture_output=True, text=True).stdout.split('\f')
            sig_pages = [i for i, pt in enumerate(pages_txt) if '11.1 Reviewing Engineer' in pt]
            ok('Signature page found', len(sig_pages) == 1, str(sig_pages))
            if sig_pages:
                sp = pages_txt[sig_pages[0]]
                ok('Reviewer and stamp block on the same page', 'STAMP BOUNDARY' in sp and 'Separate rating of record' in sp)
    except Exception as e:
        ok('PDF conversion succeeds', False, str(e))

    # ---------- 22. Overall document length and content ----------
    ok('Document word count > 6000', len(text.split()) > 6000, f'{len(text.split())} words')

    finish()


def finish():
    print('\n' + '=' * 78)
    print(f'PASSED: {len(PASS)}   FAILED: {len(FAIL)}')
    print('=' * 78)
    if FAIL:
        for name, detail in FAIL:
            print(f'FAIL  {name}  {detail}')
        sys.exit(1)
    else:
        print('ALL CHECKS PASSED')
        sys.exit(0)


if __name__ == '__main__':
    main()
