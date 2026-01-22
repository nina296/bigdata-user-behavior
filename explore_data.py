# explore_data.py
import pandas as pd
import matplotlib.pyplot as plt

# Charger un échantillon du fichier principal
print("📊 Chargement des données...")
df = pd.read_csv("intrusion-detection/Network_logs.csv", nrows=10000)

# Vérifier la colonne 'Intrusion'
if "Intrusion" not in df.columns:
    print("⚠️ Colonne 'Intrusion' non trouvée. Colonnes disponibles :", df.columns.tolist())
else:
    # Compter les valeurs
    counts = df["Intrusion"].value_counts().sort_index()
    print("Distribution :")
    print(counts)

    # Créer le graphique
    plt.figure(figsize=(6, 4))
    plt.bar(["Normal (0)", "Intrusion (1)"], counts.values, color=["green", "red"])
    plt.title("Distribution des comportements dans Network_logs.csv")
    plt.ylabel("Nombre d'observations")
    plt.tight_layout()

    # Sauvegarder
    plt.savefig("distribution_intrusion.png")
    print("✅ Visualisation sauvegardée : distribution_intrusion.png")

    # Optionnel : afficher
    # plt.show()