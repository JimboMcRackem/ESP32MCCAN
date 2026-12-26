"""BOM line -> JLCPCB/LCSC part mapping (phase B, plan Task 2).

Key: "<value>|<footprint>" exactly as the netlist holds them.  Each entry:
  {"lcsc": "C1234", "mpn": "...", "fallback": "C5678" or None, "note": "..."}
A fallback is pre-chosen for every line whose LCSC stock was under 200 when chosen.
fallback "GLOBAL" = JLCPCB global sourcing of the same part (still machine-placed).
Parts chosen 2026-11-13 against the JLCPCB parts API (see check_stock.py).
"""
from collections import defaultdict
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_netlist  # noqa: E402
from fpmap import in_bom  # noqa: E402

LCSC = {
    '1.2k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C22765', "mpn": '0603WAF1201T5E', "fallback": None, "note": 'basic'},
    '10R|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C22859', "mpn": '0603WAF100JT5E', "fallback": None, "note": 'basic'},
    '10k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C25804', "mpn": '0603WAF1002T5E', "fallback": None, "note": 'basic'},
    '100k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C25803', "mpn": '0603WAF1003T5E', "fallback": None, "note": 'basic'},
    '133k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C22870', "mpn": '0603WAF1333T5E', "fallback": None, "note": 'extended; fallback: same value from any 1 % 0603 maker'},
    '174k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C22890', "mpn": '0603WAF1743T5E', "fallback": None, "note": 'extended'},
    '20.5k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C22910', "mpn": '0603WAF2052T5E', "fallback": None, "note": 'extended'},
    '200k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C25811', "mpn": '0603WAF2003T5E', "fallback": None, "note": 'basic'},
    '31.6k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C25967', "mpn": '0603WAF3162T5E', "fallback": None, "note": 'extended'},
    '330|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C23138', "mpn": '0603WAF3300T5E', "fallback": None, "note": 'basic'},
    '33R|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C23140', "mpn": '0603WAF330JT5E', "fallback": None, "note": 'basic'},
    '348k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C23006', "mpn": '0603WAF3483T5E', "fallback": None, "note": 'extended'},
    '4.7k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C23162', "mpn": '0603WAF4701T5E', "fallback": None, "note": 'basic'},
    '43.2k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C23053', "mpn": '0603WAF4322T5E', "fallback": None, "note": 'quad ILIM 0.5 A, must stay inside 41.2-45.3 k (back from 56.2 k 2026-12-08: EL360 indicator 0.19 A peak at 14.4 V)'},
    '47k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C25819', "mpn": '0603WAF4702T5E', "fallback": None, "note": 'basic'},
    '5.11k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C23067', "mpn": '0603WAF5111T5E', "fallback": None, "note": 'extended; quad SNS scale'},
    '634k|Resistor_SMD:R_0603_1608Metric': {"lcsc": 'C65831', "mpn": '0603WAF6343T5E', "fallback": None, "note": 'extended'},
    '220|Resistor_SMD:R_1206_3216Metric': {"lcsc": 'C17957', "mpn": '1206W4F2200T5E', "fallback": None, "note": 'yellow series, 0.25 W'},
    '240k|Resistor_SMD:R_1206_3216Metric': {"lcsc": 'C18001', "mpn": '1206W4F2403T5E', "fallback": None, "note": '200 V 1206'},
    '30k|Resistor_SMD:R_1206_3216Metric': {"lcsc": 'C17999', "mpn": '1206W4F3002T5E', "fallback": None, "note": '200 V 1206'},
    '100nF 100V|Capacitor_SMD:C_0805_2012Metric': {"lcsc": 'C85866', "mpn": 'GCM21BR72A104KA37L', "fallback": 'C28233', "note": 'Automotive drop-in, owner 2026-12-20 (Murata GCM, AEC-Q200; was Samsung CL21B104KCFNNNE C28233); VBAT/VLOGIC_IN side, sees 50.6 V clamp'},
    '100nF 100V|Capacitor_SMD:C_0603_1608Metric': {"lcsc": 'C415406', "mpn": 'GCM188R72A104KA64D', "fallback": 'C15725', "note": 'Automotive drop-in, owner 2026-12-20 (Murata GCM, AEC-Q200; was Samsung CL10B104KC8NNNC C15725); C1 on VBAT_F, sees 50.6 V clamp'},
    '100nF|Capacitor_SMD:C_0603_1608Metric': {"lcsc": 'C14663', "mpn": 'CC0603KRX7R9BB104', "fallback": None, "note": 'basic, 50 V, logic rails'},
    '10nF 100V|Capacitor_SMD:C_0805_2012Metric': {"lcsc": 'C161265', "mpn": 'GCM21BR72A103KA37L', "fallback": 'C18741', "note": 'Automotive drop-in, owner 2026-12-20 (Murata GCM, AEC-Q200; was Samsung CL21B103KCANNNC C18741); pod outputs'},
    '10nF|Capacitor_SMD:C_0603_1608Metric': {"lcsc": 'C57112', "mpn": '0603B103K500NT', "fallback": None, "note": 'basic'},
    '10uF|Capacitor_SMD:C_0603_1608Metric': {"lcsc": 'C19702', "mpn": 'CL10A106KP8NNNC', "fallback": None, "note": 'basic, 10 V, +3V3_ALW'},
    '1uF|Capacitor_SMD:C_0603_1608Metric': {"lcsc": 'C15849', "mpn": 'CL10A105KB8NNNC', "fallback": None, "note": 'basic, 50 V'},
    '1uF|Capacitor_SMD:C_1206_3216Metric': {"lcsc": 'C13832', "mpn": 'CL31B105KCHNNNE', "fallback": None, "note": '100 V, VBAT'},
    '2.2nF|Capacitor_SMD:C_0603_1608Metric': {"lcsc": 'C1604', "mpn": '0603B222K500NT', "fallback": None, "note": 'basic, 50 V'},
    '2.2uF|Capacitor_SMD:C_1206_3216Metric': {"lcsc": 'C170101', "mpn": 'CL31B225KCHSNNE', "fallback": None, "note": '100 V, VBAT/VLOGIC_IN'},
    '220nF|Capacitor_SMD:C_0603_1608Metric': {"lcsc": 'C107083', "mpn": 'CC0603KRX7R9BB224', "fallback": None, "note": '50 V; C63 on VCC10 (22 V zener, 23.3 V max)'},
    '220uF 63V|Capacitor_SMD:CP_Elec_10x10.5': {"lcsc": 'C56151978', "mpn": 'RVT1J221M1010', "fallback": 'C42393541', "note": 'Lelon V-chip 105 C; C68 pod ripple to be checked in the dissipation tally'},
    '22uF|Capacitor_SMD:C_0603_1608Metric': {"lcsc": 'C86295', "mpn": 'CL10A226MP8NUNE', "fallback": None, "note": '10 V X5R, buck outputs'},
    '39pF|Capacitor_SMD:C_0603_1608Metric': {"lcsc": 'C1666', "mpn": '0603CG390J500NT', "fallback": 'C107049', "note": 'C0G'},
    '68pF|Capacitor_SMD:C_0603_1608Metric': {"lcsc": 'C28262', "mpn": 'CL10C680JB8NNNC', "fallback": None, "note": 'C0G'},
    '1N4148|Diode_SMD:D_SOD-323': {"lcsc": 'C2128', "mpn": '1N4148WS', "fallback": None, "note": 'basic'},
    '22V|Diode_SMD:D_SOD-123': {"lcsc": 'C2108', "mpn": 'BZT52C22', "fallback": 'C131843', "note": 'D21 VCC10 clamp'},
    'BAT54|Diode_SMD:D_SOD-123': {"lcsc": 'C152458', "mpn": 'BAT54T1G', "fallback": 'C131469', "note": 'Automotive drop-in, owner 2026-12-20: genuine onsemi BAT54T1G SOD-123 (not AEC-Q101; SBAT54T1G C894272 had 0 stock) replaces C699107, delisted by JLCPCB; SNS clamps, cathode pad 1'},
    'BZT52C5V6|Diode_SMD:D_SOD-123': {"lcsc": 'C260922', "mpn": 'BZT52C5V6Q-7-F', "fallback": 'C2119', "note": 'Automotive drop-in, owner 2026-12-20 (Diodes, AEC-Q101; was CJ BZT52C5V6 C2119); pod PWM clamps'},
    'MMSZ5245B|Diode_SMD:D_SOD-123': {"lcsc": 'C513074', "mpn": 'SZMMSZ5245BT1G', "fallback": 'C2126', "note": 'Automotive drop-in, owner 2026-12-20 (onsemi SZ = AEC-Q101; was CJ MMSZ5245B C2126); 15 V, Q13/Q14 gate clamp'},
    'SMBJ18A|Diode_SMD:D_SMB': {"lcsc": 'C1979859', "mpn": 'SMBJ18A-Q', "fallback": 'GLOBAL', "note": 'OWNER 2026-12-20: automotive drop-in Bourns SMBJ18A-Q (AEC-Q101; was MDD SMBJ18A C168805), OWNER approved global sourcing 2026-12-20 (JLCPCB stock 3 vs 7). Unidirectional 600 W; D25, the only clamp on VBAT_PROT'},
    'Schottky 40V|Diode_SMD:D_SMA': {"lcsc": 'C467991', "mpn": 'SS14HE3_B/I', "fallback": 'C2480', "note": 'Automotive drop-in, owner 2026-12-20 (Vishay HE3 = AEC-Q101; was MDD SS14 C2480); 40 V 1 A, VBAT -> VLOGIC_IN'},
    'PESD2CANFD24LT-Q|Package_TO_SOT_SMD:SOT-23': {"lcsc": 'C6952426', "mpn": 'PESD2CANFD24LT-QR', "fallback": 'C14486', "note": 'fallback SZ... NUP2105LT1G-family pinning must be re-checked before use'},
    '1.5uH|Inductor_SMD:L_Vishay_IHLP-4040': {"lcsc": 'C845071', "mpn": 'IHLP4040DZER1R5M01', "fallback": 'GLOBAL', "note": 'stock 320 at selection; fallback = JLCPCB global sourcing of the same part'},
    '7448030509|mccan:Wurth_WE-CMBNC_7448031002': {"lcsc": 'C5525308', "mpn": '7448030509', "fallback": None, "note": 'THROUGH-HOLE: JLCPCB THT assembly. Owner 2026-12-11: replaces 7448031002 C1519839 (0 stock). Same WE-CMBNC size M, same 10.7 x 7.5 mm pattern and pin layout, so the 7448031002 footprint (1.3 mm holes) stays; 9 mH, 5 A @ 70 C, 32 mOhm, 26.0 mm max tall. Stock 18 at selection against 10 needed'},
    '0452003.MRL|Fuse:Fuse_Littelfuse-NANO2-451_453': {"lcsc": 'C99550', "mpn": '0452003.MRL', "fallback": None, "note": 'F1, logic-branch fuse: Littelfuse Nano2 452 Slo-Blo 3 A, 125 V, 50 A @ 125 V / 300 A @ 32 V DC interrupting (owner 2026-12-25: 3 A, was 0452004.MRL 4 A C99551 from 2026-12-11)'},
    'ACT45B-510-2P-TL003|mccan:TDK_ACT45B': {"lcsc": 'C76584', "mpn": 'ACT45B-510-2P-TL003', "fallback": None, "note": 'CAN choke'},
    'MDA7030-220M|Inductor_SMD:L_KOHERelec_MDA7030': {"lcsc": 'C2847487', "mpn": 'MDA7030-220M', "fallback": 'C2847545', "note": 'replaces XAL7070-223ME (no stock); fallback MDA7050-220M needs a footprint change'},
    '74AHCT1G126GV|Package_TO_SOT_SMD:SOT-23-5': {"lcsc": 'C554572', "mpn": '74AHCT1G126GV,125', "fallback": 'C52140416', "note": 'Automotive drop-in, owner 2026-12-20: genuine Nexperia (SOT753, same 1 OE / 2 A / 3 GND / 4 Y / 5 VCC pinout; not AEC-Q100, the -Q100 had 0 stock) replaces the MDD clone C52140416'},
    'BTS7008-2EPA|Package_SO:Infineon_PG-TSDSO-14-22': {"lcsc": 'C534830', "mpn": 'BTS7008-2EPA', "fallback": None, "note": 'pod switch'},
    'ESP32-WROOM-32E-N8|RF_Module:ESP32-WROOM-32E': {"lcsc": 'C701342', "mpn": 'ESP32-WROOM-32E-N8', "fallback": None, "note": ''},
    'LM5164QDDARQ1|Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.62x3.51mm': {"lcsc": 'C2072225', "mpn": 'LM5164QDDARQ1', "fallback": 'GLOBAL', "note": 'OWNER 2026-12-20: automotive grade preferred for reliability -- back to the AEC-Q100 LM5164QDDARQ1 from LM5164DDAR C477928 (PR #22, 2026-12-11), OWNER approved global sourcing 2026-12-08, re-confirmed 2026-12-20. Same die, DDA pinout, VIN, VREF, FSW equation, IQ, ILIM (SNVSB51C)'},
    'MMBT3904|Package_TO_SOT_SMD:SOT-23': {"lcsc": 'C84555', "mpn": 'SMMBT3904LT1G', "fallback": 'C20526', "note": 'Automotive drop-in, owner 2026-12-20 (onsemi S = AEC-Q101, SOT-23 1 B / 2 E / 3 C; was CJ MMBT3904 C20526)'},
    'SQJ461EP|Package_SO:PowerPAK_SO-8L_Single': {"lcsc": 'C3279500', "mpn": 'SQJ461EP-T1_GE3', "fallback": None, "note": 'feed B FET'},
    'TJA1042T/3|Package_SO:SOIC-8_3.9x4.9mm_P1.27mm': {"lcsc": 'C132227', "mpn": 'TJA1042T/3/1J', "fallback": 'C2874888', "note": ''},
    'TPS4HC120AQDGQRQ1|mccan:TI_DGQ0028C': {"lcsc": 'C44545560', "mpn": 'TPS4HC120AQDGQRQ1', "fallback": None, "note": 'replaces TPS4H160BQPWPRQ1 (no stock), owner 2026-11-13'},
    'BOOT|Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A': {"lcsc": 'C318884', "mpn": 'TS-1187A-B-A-B', "fallback": None, "note": 'basic'},
    'EN/RESET|Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A': {"lcsc": 'C318884', "mpn": 'TS-1187A-B-A-B', "fallback": None, "note": 'basic'},
    'Prog/UART|Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical': {"lcsc": 'C492405', "mpn": 'PZ254V-11-06P', "fallback": None, "note": 'THROUGH-HOLE: assembled by JLCPCB (J2 decision: fitted, not DNP)'},
}


def bom_lines(netlist_path):
    """Non-DNP, in_bom() parts grouped by value + footprint, sorted by key."""
    nl = check_netlist.load(netlist_path)
    groups = defaultdict(list)
    for ref, p in nl.parts.items():
        if p.dnp or not in_bom(ref):
            continue
        groups["%s|%s" % (p.value, p.footprint)].append(ref)
    return sorted((k, sorted(v, key=lambda r: (r.rstrip("0123456789"), int("0" + r.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ_")))))
                  for k, v in groups.items())
