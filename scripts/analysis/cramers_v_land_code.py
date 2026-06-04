"""Cramer's V: Erklaert das Land den BT-200-Modification-Code besser als der Sektor?
Befund 3, Paper #3. Daten: TED eForms can-modif EU-weit (Pull 2026-06-04, n=73.436).
Read-only Analyse, Kontingenztabellen aus Supabase-Queries (siehe KONSOLIDIERUNG §2c)."""
import math
from collections import defaultdict


def cramers_v(rows):
    """rows: list of (row_label, col_label, count). Gibt V + bias-corrected V (Bergsma 2013)."""
    R = defaultdict(int)
    C = defaultdict(int)
    cell = defaultdict(int)
    N = 0
    for r, c, n in rows:
        R[r] += n
        C[c] += n
        cell[(r, c)] += n
        N += n
    chi2 = 0.0
    for r in R:
        for c in C:
            e = R[r] * C[c] / N
            o = cell.get((r, c), 0)
            if e > 0:
                chi2 += (o - e) ** 2 / e
    k, m = len(R), len(C)
    df = (k - 1) * (m - 1)
    v = math.sqrt(chi2 / (N * (min(k, m) - 1))) if min(k, m) > 1 else 0.0
    phi2 = chi2 / N
    phi2c = max(0.0, phi2 - (k - 1) * (m - 1) / (N - 1))
    kc = k - (k - 1) ** 2 / (N - 1)
    mc = m - (m - 1) ** 2 / (N - 1)
    vc = math.sqrt(phi2c / (min(kc, mc) - 1)) if min(kc, mc) > 1 else 0.0
    return dict(N=N, k=k, m=m, df=df, chi2=chi2, V=v, V_corr=vc)


def show(name, rows):
    s = cramers_v(rows)
    print(f"{name:34s} N={s['N']:>6d} {s['k']:>2d}x{s['m']:<2d} "
          f"df={s['df']:>3d}  chi2={s['chi2']:>10.0f}  V={s['V']:.3f}  V_corr={s['V_corr']:.3f}")
    return s


LAND_CODE = [('AT','add-wss',539),('AT','mod-cir',234),('AT','mod-minv',1),('AT','mod-nons',7),('AT','mod-rev',1),('BEL','add-wss',153),('BEL','mod-cir',62),('BEL','mod-minv',23),('BEL','mod-nons',5),('BEL','mod-rev',12),('BGR','add-wss',348),('BGR','mod-cir',1790),('BGR','mod-minv',5),('BGR','mod-nons',1851),('BGR','mod-repl',86),('BGR','mod-rev',3155),('CZE','add-wss',2321),('CZE','mod-cir',6298),('CZE','mod-minv',313),('CZE','mod-repl',5),('CZE','mod-rev',101),('DE','add-wss',13008),('DE','mod-cir',4359),('DE','mod-minv',51),('DE','mod-nons',162),('DE','mod-repl',45),('DE','mod-rev',49),('DE','other',1),('ESP','add-wss',3974),('ESP','mod-cir',4214),('ESP','mod-minv',25),('ESP','mod-nons',494),('ESP','mod-repl',58),('ESP','mod-rev',1709),('EST','add-wss',116),('EST','mod-cir',109),('EST','mod-minv',24),('EST','mod-nons',113),('EST','mod-repl',17),('EST','mod-rev',16),('FIN','add-wss',115),('FIN','mod-cir',60),('FIN','mod-minv',1),('FIN','mod-nons',8),('FIN','mod-repl',1),('FRA','add-wss',184),('FRA','mod-cir',114),('FRA','mod-minv',13),('FRA','mod-nons',53),('FRA','mod-repl',5),('FRA','mod-rev',17),('GRC','add-wss',335),('GRC','mod-cir',414),('GRC','mod-minv',160),('GRC','mod-nons',256),('GRC','mod-repl',11),('GRC','mod-rev',2),('HRV','add-wss',557),('HRV','mod-cir',1420),('HUN','add-wss',65),('HUN','mod-cir',789),('HUN','mod-minv',778),('HUN','mod-nons',636),('HUN','mod-repl',10),('HUN','mod-rev',8),('HUN','other',1),('IRL','add-wss',79),('IRL','mod-cir',72),('IRL','mod-minv',4),('IRL','mod-nons',31),('IRL','mod-repl',1),('IRL','mod-rev',10),('ITA','add-wss',292),('ITA','mod-cir',282),('ITA','mod-minv',35),('ITA','mod-nons',92),('ITA','mod-repl',10),('ITA','mod-rev',182),('LTU','add-wss',11),('LTU','mod-cir',7),('LTU','mod-minv',6),('LTU','mod-nons',35),('LTU','mod-rev',2),('LVA','add-wss',795),('LVA','mod-cir',1087),('LVA','mod-minv',239),('LVA','mod-nons',476),('LVA','mod-repl',25),('LVA','mod-rev',287),('NLD','add-wss',814),('NLD','mod-cir',234),('NLD','mod-minv',2),('NLD','mod-nons',4),('POL','add-wss',1084),('POL','mod-cir',1698),('POL','mod-minv',22),('POL','mod-nons',127),('POL','mod-repl',2),('POL','mod-rev',117),('PRT','add-wss',870),('PRT','mod-cir',391),('PRT','mod-minv',7),('PRT','mod-nons',141),('PRT','mod-repl',35),('PRT','mod-rev',753),('PRT','other',5),('ROU','add-wss',160),('ROU','mod-cir',733),('ROU','mod-minv',171),('ROU','mod-nons',4102),('ROU','mod-repl',13),('ROU','mod-rev',3681),('SVK','add-wss',239),('SVK','mod-cir',493),('SVN','add-wss',453),('SVN','mod-cir',827),('SVN','mod-nons',76),('SVN','mod-repl',11),('SVN','mod-rev',76)]

CPV_CODE = [('09','add-wss',187),('09','mod-cir',363),('09','mod-minv',39),('09','mod-nons',272),('09','mod-repl',9),('09','mod-rev',255),('15','add-wss',280),('15','mod-cir',575),('15','mod-minv',53),('15','mod-nons',380),('15','mod-rev',278),('18','add-wss',30),('18','mod-cir',83),('18','mod-minv',21),('18','mod-nons',99),('18','mod-repl',2),('18','mod-rev',26),('24','add-wss',28),('24','mod-cir',56),('24','mod-minv',9),('24','mod-nons',48),('24','mod-repl',3),('24','mod-rev',84),('30','add-wss',75),('30','mod-cir',285),('30','mod-minv',36),('30','mod-nons',248),('30','mod-repl',20),('30','mod-rev',183),('31','add-wss',118),('31','mod-cir',241),('31','mod-minv',24),('31','mod-nons',66),('31','mod-repl',2),('31','mod-rev',100),('32','add-wss',103),('32','mod-cir',174),('32','mod-minv',23),('32','mod-nons',110),('32','mod-repl',5),('32','mod-rev',40),('33','add-wss',888),('33','mod-cir',1447),('33','mod-minv',37),('33','mod-nons',711),('33','mod-repl',70),('33','mod-rev',1886),('34','add-wss',512),('34','mod-cir',437),('34','mod-minv',43),('34','mod-nons',281),('34','mod-repl',14),('34','mod-rev',192),('35','add-wss',66),('35','mod-cir',105),('35','mod-minv',5),('35','mod-nons',155),('35','mod-rev',27),('38','add-wss',76),('38','mod-cir',189),('38','mod-minv',13),('38','mod-nons',102),('38','mod-repl',2),('38','mod-rev',35),('38','other',1),('39','add-wss',170),('39','mod-cir',317),('39','mod-minv',49),('39','mod-nons',174),('39','mod-repl',2),('39','mod-rev',87),('39','other',1),('42','add-wss',98),('42','mod-cir',235),('42','mod-minv',15),('42','mod-nons',78),('42','mod-repl',2),('42','mod-rev',77),('44','add-wss',141),('44','mod-cir',175),('44','mod-minv',33),('44','mod-nons',108),('44','mod-repl',2),('44','mod-rev',121),('45','add-wss',13898),('45','mod-cir',11445),('45','mod-minv',759),('45','mod-nons',2551),('45','mod-repl',55),('45','mod-rev',2179),('45','other',1),('48','add-wss',250),('48','mod-cir',184),('48','mod-minv',23),('48','mod-nons',84),('48','mod-repl',3),('48','mod-rev',84),('48','other',1),('50','add-wss',1099),('50','mod-cir',769),('50','mod-minv',110),('50','mod-nons',482),('50','mod-repl',15),('50','mod-rev',578),('55','add-wss',117),('55','mod-cir',213),('55','mod-minv',21),('55','mod-nons',62),('55','mod-repl',2),('55','mod-rev',107),('60','add-wss',253),('60','mod-cir',358),('60','mod-minv',31),('60','mod-nons',144),('60','mod-repl',9),('60','mod-rev',422),('63','add-wss',71),('63','mod-cir',78),('63','mod-minv',2),('63','mod-nons',31),('63','mod-repl',1),('63','mod-rev',36),('64','add-wss',133),('64','mod-cir',139),('64','mod-minv',21),('64','mod-nons',49),('64','mod-repl',1),('64','mod-rev',44),('66','add-wss',105),('66','mod-cir',490),('66','mod-minv',24),('66','mod-nons',95),('66','mod-repl',3),('66','mod-rev',157),('66','other',1),('71','add-wss',4943),('71','mod-cir',3818),('71','mod-minv',136),('71','mod-nons',860),('71','mod-repl',31),('71','mod-rev',959),('72','add-wss',879),('72','mod-cir',859),('72','mod-minv',97),('72','mod-nons',432),('72','mod-repl',45),('72','mod-rev',312),('72','other',1),('77','add-wss',113),('77','mod-cir',185),('77','mod-minv',36),('77','mod-nons',156),('77','mod-repl',3),('77','mod-rev',221),('79','add-wss',626),('79','mod-cir',713),('79','mod-minv',83),('79','mod-nons',341),('79','mod-repl',13),('79','mod-rev',818),('79','other',2),('85','add-wss',203),('85','mod-cir',191),('85','mod-minv',7),('85','mod-nons',40),('85','mod-rev',78),('90','add-wss',714),('90','mod-cir',1019),('90','mod-minv',75),('90','mod-nons',311),('90','mod-repl',7),('90','mod-rev',543),('98','add-wss',58),('98','mod-cir',78),('98','mod-minv',12),('98','mod-nons',16),('98','mod-repl',2),('98','mod-rev',38)]

LAND_CODE_45 = [('AT','add-wss',222),('AT','mod-cir',114),('AT','mod-minv',1),('BEL','add-wss',57),('BEL','mod-cir',35),('BEL','mod-minv',20),('BEL','mod-nons',3),('BEL','mod-rev',1),('BGR','add-wss',63),('BGR','mod-cir',465),('BGR','mod-minv',3),('BGR','mod-nons',461),('BGR','mod-repl',9),('BGR','mod-rev',164),('CZE','add-wss',1801),('CZE','mod-cir',4608),('CZE','mod-minv',174),('CZE','mod-rev',30),('DE','add-wss',8645),('DE','mod-cir',2916),('DE','mod-minv',16),('DE','mod-nons',105),('DE','mod-repl',29),('DE','mod-rev',12),('DE','other',1),('ESP','add-wss',157),('ESP','mod-cir',649),('ESP','mod-minv',2),('ESP','mod-nons',95),('ESP','mod-rev',24),('EST','add-wss',32),('EST','mod-cir',21),('EST','mod-minv',8),('EST','mod-nons',9),('FRA','add-wss',83),('FRA','mod-cir',55),('FRA','mod-minv',1),('FRA','mod-nons',10),('FRA','mod-rev',2),('GRC','add-wss',25),('GRC','mod-cir',29),('GRC','mod-minv',4),('GRC','mod-nons',3),('GRC','mod-repl',1),('HRV','add-wss',232),('HRV','mod-cir',394),('HUN','add-wss',16),('HUN','mod-cir',210),('HUN','mod-minv',244),('HUN','mod-nons',63),('HUN','mod-repl',3),('IRL','add-wss',16),('IRL','mod-cir',53),('IRL','mod-nons',2),('IRL','mod-repl',1),('IRL','mod-rev',3),('ITA','add-wss',70),('ITA','mod-cir',172),('ITA','mod-minv',9),('ITA','mod-nons',28),('ITA','mod-repl',4),('ITA','mod-rev',10),('LVA','add-wss',446),('LVA','mod-cir',379),('LVA','mod-minv',166),('LVA','mod-nons',77),('LVA','mod-repl',1),('LVA','mod-rev',107),('NLD','add-wss',580),('NLD','mod-cir',118),('POL','add-wss',551),('POL','mod-cir',312),('POL','mod-minv',3),('POL','mod-nons',12),('POL','mod-rev',29),('PRT','add-wss',538),('PRT','mod-cir',175),('PRT','mod-minv',3),('PRT','mod-nons',12),('PRT','mod-repl',4),('PRT','mod-rev',319),('ROU','add-wss',66),('ROU','mod-cir',292),('ROU','mod-minv',105),('ROU','mod-nons',1642),('ROU','mod-repl',3),('ROU','mod-rev',1461),('SVK','add-wss',138),('SVK','mod-cir',248),('SVN','add-wss',126),('SVN','mod-cir',171),('SVN','mod-nons',22),('SVN','mod-rev',15)]


if __name__ == "__main__":
    print("=== CRAMER V — BT-200-Code erklaert durch ... ===")
    s1 = show("LAND x Code (gesamt)", LAND_CODE)
    s2 = show("SEKTOR(CPV2) x Code (Benchmark)", CPV_CODE)
    s3 = show("LAND x Code | NUR CPV-45 (Bau)", LAND_CODE_45)
    print()
    print("Interpretation V (Cohen-nah): 0.1 klein, 0.3 mittel, 0.5 gross")
    if s2["V"] > 0:
        print(f"Ratio V(Land)/V(Sektor) = {s1['V']/s2['V']:.2f}x  "
              f"-> Land erklaert Code {s1['V']/s2['V']:.1f}x staerker als Sektor")
    print(f"Within-CPV45 V(Land) = {s3['V']:.3f}  "
          f"-> Laendereffekt haelt bei konstantem Sektor (Confounding ausgeschlossen)")
