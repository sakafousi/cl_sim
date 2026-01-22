import pandas as pd
import numpy as np
from collections import defaultdict
import matplotlib.pyplot as plt
import os

# ==========================
#  ΡΥΘΜΙΣΕΙΣ
# ==========================

N_SIMS = 500000         # αριθμός προσομοιώσεων
FIXTURES_FILE = "ucl_matches.xlsx"
CURRENT_FILE = "ucl_current_points.xlsx"
OUTPUT_EXCEL = "ucl_probabilities.xlsx"
HEATMAP_PNG = "ucl_position_heatmap.png"
QUAL_PNG = "ucl_qualification_odds.png"
HIST_DIR = "histograms"

os.makedirs(HIST_DIR, exist_ok=True)

# ==========================
#  ΦΟΡΤΩΣΗ ΔΕΔΟΜΕΝΩΝ
# ==========================

fixtures = pd.read_excel(FIXTURES_FILE)
current = pd.read_excel(CURRENT_FILE)

teams = current["Squad"].tolist()
n_teams = len(teams)

current_points = dict(zip(current["Squad"], current["current points"]))
current_gd = dict(zip(current["Squad"], current["goal diff"]))



# ==========================
#  ΔΗΜΙΟΥΡΓΙΑ ΛΙΣΤΑΣ ΑΓΩΝΩΝ
# ==========================

matches = []
for _, row in fixtures.iterrows():
    squad = row["Squad"]

    for g in [6, 7, 8]:
        opp = row.get(f"game {g}", None)
        win_col  = f"game {g} win %"
        draw_col = f"game {g} draw%"

        # αν δεν υπάρχει αντίπαλος, δεν υπάρχει αγώνας
        if pd.isna(opp) or opp == 0 or opp == "0":
            continue

        # αν λείπουν οι πιθανότητες (κενό για τον "φιλοξενούμενο"), αγνοούμε αυτή τη γραμμή
        if win_col not in row or draw_col not in row:
            continue
        if pd.isna(row[win_col]) or pd.isna(row[draw_col]):
            continue

        pH = float(row[win_col])
        pD = float(row[draw_col])
        pA = max(0.0, 1.0 - pH - pD)

        total = pH + pD + pA
        pH /= total
        pD /= total
        pA /= total

        key = tuple(sorted([squad, opp]))

        matches.append({
            "home": squad,
            "away": opp,
            "pH": pH,
            "pD": pD,
            "pA": pA,
            "key": key
        })

match_df = pd.DataFrame(matches).drop_duplicates(subset=["key"]).reset_index(drop=True)

#random generator για διαφορα γκολ
def sample_gd_margin(rng: np.random.Generator) -> int:
    # επιστρέφει 1 ή 2 ή 3 με βάρη 0.48 / 0.30 / 0.22
    return int(rng.choice([1, 2, 3], p=[0.48, 0.30, 0.22]))


# ==========================
#  MONTE CARLO SIMULATION
# ==========================

# καταμέτρηση θέσεων
pos_counts = {team: np.zeros(n_teams, dtype=np.int64) for team in teams}
# αποθήκευση τελικών πόντων για histogram
final_points_per_team = {team: [] for team in teams}
#rng seed
rng = np.random.default_rng(42)


for _ in range(N_SIMS):
    pts = current_points.copy()
    gd = current_gd.copy()

    for _, m in match_df.iterrows():
        outcome = np.random.choice(
            ["H", "D", "A"],
            p=[m["pH"], m["pD"], m["pA"]]
        )

        home = m["home"]
        away = m["away"]

        if outcome == "H":
            pts[home] += 3
            margin = sample_gd_margin(rng)
            gd[home] += margin
            gd[away] -= margin

        elif outcome == "A":
            pts[away] += 3
            margin = sample_gd_margin(rng)
            gd[away] += margin
            gd[home] -= margin

        else:  # draw
            pts[home] += 1
            pts[away] += 1
        # για ισοπαλία δεν αλλάζουμε goal diff


    # ranking με κριτήριο: 1) βαθμοί, 2) goal diff
    teams_in_run = list(pts.keys())
    ranking = sorted(
        teams_in_run,
        key=lambda t: (pts[t], gd[t]),
        reverse=True
    )

    for pos, team in enumerate(ranking):
        pos_counts[team][pos] += 1
        final_points_per_team[team].append(pts[team])



# ==========================
#  ΥΠΟΛΟΓΙΣΜΟΣ ΠΙΘΑΝΟΤΗΤΩΝ
# ==========================

# matrix θέσεων με σειρά teams
pos_matrix = np.vstack([pos_counts[team] for team in teams])
pos_probs = pos_matrix / N_SIMS   # σε [0,1]

# πιθανοτητες Top-8, 9–24, 25–36
top8_probs = pos_probs[:, :8].sum(axis=1)
p9_24_probs = pos_probs[:, 8:24].sum(axis=1)
p25_36_probs = pos_probs[:, 24:].sum(axis=1)



# DataFrame με πιθανότητες θέσεων
pos_df = pd.DataFrame(
    pos_probs,
    index=teams,
    columns=[f"{i+1}η θέση" for i in range(n_teams)]
)

# DataFrame με qualification odds
qual_df = pd.DataFrame({
    "Squad": teams,
    "Prob Top-8": top8_probs,
    "Prob 9-24": p9_24_probs,
    "Prob 25-36": p25_36_probs
}).set_index("Squad")

# merge σε ένα excel (δύο sheets)
with pd.ExcelWriter(OUTPUT_EXCEL) as writer:
    pos_df.to_excel(writer, sheet_name="Position probabilities")
    qual_df.to_excel(writer, sheet_name="Qualification odds")

print(f"Αποθηκεύτηκε το Excel: {OUTPUT_EXCEL}")


# ==========================
#  HEATMAP ΚΑΤΑΤΑΞΗΣ
# ==========================

eps = 1e-12  # για να πιάσουμε "σχεδόν μηδέν" λόγω rounding

top24_probs = pos_probs[:, :24].sum(axis=1)

has_top8 = top8_probs > eps

idx_top8 = np.where(has_top8)[0]
idx_rest = np.where(~has_top8)[0]

# 1) ομάδες με P(Top8)>0: sort by Top8 desc
idx_top8_sorted = idx_top8[np.argsort(-top8_probs[idx_top8])]

# 2) οι υπόλοιπες: sort by Top24 desc
idx_rest_sorted = idx_rest[np.argsort(-top24_probs[idx_rest])]

order_idx = np.concatenate([idx_top8_sorted, idx_rest_sorted])


ordered_teams = [teams[i] for i in order_idx]
ordered_matrix = pos_probs[order_idx, :]


plt.figure(figsize=(10, 12))
plt.imshow(ordered_matrix, aspect="auto", origin="upper")
plt.colorbar(label="Probability")
plt.yticks(ticks=np.arange(n_teams), labels=ordered_teams)
plt.xticks(ticks=np.arange(n_teams), labels=[str(i+1) for i in range(n_teams)])
plt.xlabel("Τελική θέση")
plt.ylabel("Ομάδα")
plt.title("Κατανομή Πιθανοτήτων Τελικής Θέσης (ταξινόμηση κατά P(Top24))")
plt.tight_layout()
plt.savefig(HEATMAP_PNG, dpi=300)
plt.close()

print(f"Αποθηκεύτηκε heatmap: {HEATMAP_PNG}")


# ==========================
#  HISTOGRAM ΤΕΛΙΚΩΝ ΠΟΝΤΩΝ
# ==========================
import re
import unicodedata

def safe_filename(team):
    # 1. Αντικατάσταση non-breaking space με κανονικό space
    team = team.replace("\xa0", " ")

    # 2. Απλοποίηση unicode (ώστε π.χ. Bodø → Bodo)
    team = unicodedata.normalize("NFKD", team)
    team = "".join(ch for ch in team if not unicodedata.combining(ch))

    # 3. Αντικατάσταση απαγορευμένων χαρακτήρων για filenames
    #    / \ : * ? " < > |  →  _
    team = re.sub(r'[\\/:\*\?"<>|]', "_", team)

    # 4. Συμμάζεμα κενών
    team = re.sub(r"\s+", " ", team).strip()

    return team

# ==========================
#  HISTOGRAM ΤΕΛΙΚΩΝ ΠΟΝΤΩΝ
# ==========================

for team in teams:
    pts_arr = np.array(final_points_per_team[team])
    plt.figure(figsize=(6, 4))
    plt.hist(
        pts_arr,
        bins=range(int(pts_arr.min()), int(pts_arr.max()) + 2),
        density=True
    )
    plt.xlabel("Τελικοί βαθμοί")
    plt.ylabel("Πυκνότητα πιθανοτήτων")
    plt.title(f"Κατανομή τελικών βαθμών – {team}")
    plt.tight_layout()

    safe_name = safe_filename(team)
    fname = os.path.join(HIST_DIR, f"{safe_name}_hist.png")

    plt.savefig(fname, dpi=200)
    plt.close()

print(f"Αποθηκεύτηκαν histograms στο φάκελο: {HIST_DIR}")



# ==========================
#  ΓΡΑΦΙΚΟ QUALIFICATION ODDS
# ==========================

# αναδιάταξη πιθανοτήτων και ονομάτων με βάση order_idx
ordered_top8   = top8_probs[order_idx]
ordered_p9_24  = p9_24_probs[order_idx]
ordered_teams  = [teams[i] for i in order_idx]

x = np.arange(n_teams)

plt.figure(figsize=(12, 6))
plt.bar(x, ordered_top8, label="Top-8")
plt.bar(x, ordered_p9_24, bottom=ordered_top8, label="9-24")

plt.xticks(x, ordered_teams, rotation=90)
plt.ylabel("Πιθανότητα")
plt.title("Qualification odds (ταξινόμηση κατά P(Top24))")
plt.legend()
plt.tight_layout()
plt.savefig(QUAL_PNG, dpi=300)
plt.close()

