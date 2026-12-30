from data import open_count

db = open_count()
place = "nowhere' OR 'a' = 'a"

query = f"SELECT bird FROM sightings WHERE place = '{place}'"
print("built from text:", query)
print("  finds", db.execute(query).fetchall())
print("with a parameter:", db.execute("SELECT bird FROM sightings WHERE place = ?", (place,)).fetchall())

try:
    db.execute("SELECT bird FROM sightings WHERE place = 'x'; DROP TABLE sightings")
except Exception as error:
    print(type(error).__name__ + ":", error)

print("LIKE with a parameter:", db.execute("SELECT bird FROM sightings WHERE bird LIKE ?", ("%",)).fetchall())
