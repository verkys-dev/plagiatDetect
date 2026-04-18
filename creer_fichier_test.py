texte = """L’intelligence artificielle permet aux machines d’exécuter des tâches autrefois réservées aux humains. Elle repose sur des algorithmes capables d'apprendre à partir de données. Les applications vont de la reconnaissance vocale aux voitures autonomes."""

with open("test_original.txt", "w", encoding="utf-8") as f:
    f.write(texte)

print("✅ Fichier test_original.txt créé avec succès.")
