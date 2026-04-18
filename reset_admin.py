import bcrypt

# Remplace "monNouveauMDP" par le mot de passe que tu veux mettre
nouveau_mdp = "admin123"

# Génère le hash bcrypt
hashed = bcrypt.hashpw(nouveau_mdp.encode('utf-8'), bcrypt.gensalt())

# Affiche le hash
print(hashed.decode('utf-8'))
