"""Recompute the reel's "Hispanic bloc" and the financial-planner gap.

Part 1: add up IMF 2026 GDP for Spanish-speaking Latin America, optionally add
U.S. Latino GDP (LDC estimate), and rank the bloc against the biggest economies.
Part 2: households per advisor under four different definitions of "planner".

Standard library only. Run: python3 bloc_model.py
"""

# IMF DataMapper, NGDPD (GDP, current US$ billions) and LP (population, millions), year 2026.
# Pulled 2026-10-14. Cuba isn't in the IMF series, so it's left out (noted in the README).
IMF_2026 = {
    # Spanish-speaking Latin America (+ Puerto Rico)
    "Mexico": (2176.2, 134.4), "Argentina": (768.2, 47.9), "Colombia": (572.7, 53.4),
    "Chile": (402.2, 20.2), "Peru": (399.6, 34.8), "Dominican Rep.": (145.4, 11.0),
    "Ecuador": (138.2, 18.2), "Puerto Rico": (133.2, 3.2), "Guatemala": (132.3, 19.0),
    "Venezuela": (124.2, 28.5), "Costa Rica": (115.3, 5.4), "Panama": (96.5, 4.6),
    "Uruguay": (95.2, 3.5), "Paraguay": (64.0, 6.5), "Bolivia": (53.8, 12.7),
    "Honduras": (41.0, 11.2), "El Salvador": (39.4, 6.4), "Nicaragua": (25.4, 6.8),
}
COMPARE = {
    "United States": 32642.4, "China": 21546.4, "Germany": 5471.3, "Japan": 4342.0,
    "United Kingdom": 4268.4, "India": 4060.2, "Brazil": 2654.8, "Spain": 2085.3,
}
SPAIN_POP = 49.9

US_LATINO_GDP = 4000.0   # LDC 2025 report, about $4T (2023 data)
US_LATINO_POP = 68.0     # Census, July 1 2024

# Part 2 inputs
HOUSEHOLD_SIZE = 3.3     # illustrative guess for the region
ADVISORS = [             # (definition, count, where it comes from)
    ("CFP holders in Spanish-speaking LatAm", 10, "Colombia only (Noticias RCN, Jul 2026)"),
    ("Mexico: CNBV-registered investment advisers", 154, "El CEO, April 2023"),
    ("U.S. Hispanic/Latino CFP holders", 3132, "CFP Board, June 2024"),
    ("Mexico: AMIB-certified advisers", 7500, "GBM via Expansion, Aug 2025"),
]


def bn(x):
    return f"${x / 1000:,.2f}T"


def rank(name, gdp, us_adjust=0.0):
    table = dict(COMPARE)
    table["United States"] -= us_adjust  # avoid counting U.S. Latino GDP twice
    table[name] = gdp
    ordered = sorted(table.items(), key=lambda kv: -kv[1])
    pos = [n for n, _ in ordered].index(name) + 1
    return pos, ordered


def main():
    latam_gdp = sum(g for g, _ in IMF_2026.values())
    latam_pop = sum(p for _, p in IMF_2026.values())

    scenarios = [
        ("A. Spanish-speaking LatAm only", latam_gdp, latam_pop, 0.0),
        ("B. A + U.S. Latinos (the reel's math)", latam_gdp + US_LATINO_GDP,
         latam_pop + US_LATINO_POP, 0.0),
        ("C. B, with U.S. Latino GDP taken out of the U.S.", latam_gdp + US_LATINO_GDP,
         latam_pop + US_LATINO_POP, US_LATINO_GDP),
        ("D. B + Spain", latam_gdp + US_LATINO_GDP + COMPARE["Spain"],
         latam_pop + US_LATINO_POP + SPAIN_POP, 0.0),
    ]
    print("PART 1: how big is the bloc? (IMF 2026, nominal US$)\n")
    print(f"{'Scenario':48} {'GDP':>9} {'People':>8}  Rank  Next one down")
    for label, gdp, pop, adj in scenarios:
        pos, ordered = rank("Bloc", gdp, adj)
        below = ordered[pos][0] if pos < len(ordered) else "-"
        print(f"{label:48} {bn(gdp):>9} {pop:>6.0f}M   #{pos}   {below} ({bn(ordered[pos][1])})")
    print(f"\nReel claimed: $9.73T, 500M+ people, #3. Germany 2026: {bn(COMPARE['Germany'])}.")
    print(f"Margin over Germany, LatAm only: {bn(latam_gdp - COMPARE['Germany'])}")

    households = latam_pop * 1e6 / HOUSEHOLD_SIZE
    print(f"\nPART 2: households per advisor ({latam_pop:.0f}M people / {HOUSEHOLD_SIZE} "
          f"= {households / 1e6:.0f}M households in Spanish-speaking LatAm)\n")
    print(f"{'Definition of advisor':46} {'Count':>6} {'Households each':>16}  Source")
    for label, n, src in ADVISORS:
        print(f"{label:46} {n:>6,} {households / n:>16,.0f}  {src}")
    us_cfp, us_households = 107529, 342.8e6 / 2.5
    print(f"{'(U.S., all CFP holders, for scale)':46} {us_cfp:>6,} "
          f"{us_households / us_cfp:>16,.0f}  CFP Board, end of 2025")


if __name__ == "__main__":
    main()
