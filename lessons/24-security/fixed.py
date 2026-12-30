import secrets

from data import NOTES, open_count

db = open_count()
SEARCHABLE = {"bird", "place"}


def search(**filters: str) -> list[tuple[str, str]]:
    """Return public sightings that match every filter, for example search(bird="robin")."""
    if unknown := filters.keys() - SEARCHABLE:
        raise ValueError(f"cannot search by {sorted(unknown)}")
    where = "".join(f" AND {column} = ?" for column in filters)
    query = f"SELECT bird, place FROM sightings WHERE public = 1{where}"  # noqa: S608 - names come from SEARCHABLE
    return db.execute(query, list(filters.values())).fetchall()


def read_note(name: str) -> str:
    """Return the text of a note. Only files in the notes folder can be read."""
    path = (NOTES / name).resolve()
    if not path.is_relative_to(NOTES):
        raise PermissionError(f"not in the notes folder: {name}")
    return path.read_text()


def invitation() -> str:
    """Return a 128-bit invitation code that cannot be guessed."""
    return secrets.token_hex(16)


def delete(user: dict[str, str], sighting_id: int) -> None:
    """Delete a sighting. Only for organisers."""
    if user["role"] != "organiser":
        raise PermissionError("only organisers may delete")
    with db:  # commits
        if db.execute("DELETE FROM sightings WHERE id = ?", (sighting_id,)).rowcount == 0:
            raise LookupError(f"there is no sighting {sighting_id}")


if __name__ == "__main__":
    print(search(bird="robin"))
    print(read_note("robins.txt").splitlines()[0])
    print("invitation of", len(invitation()), "characters")
    delete({"name": "Olga", "role": "organiser"}, 2)
    print(search())
