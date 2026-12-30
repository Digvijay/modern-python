"""Twelve lines for a linter to judge. This file is read by ruff and never run."""

import hashlib
import logging
import pickle
import ssl
import subprocess
import tarfile

import httpx


def twelve(db, where, name, path, url, token, stored, data, password):
    db.execute(f"SELECT bird FROM sightings WHERE {where}")
    db.execute(" ".join(["SELECT bird FROM sightings WHERE", where]))
    print(f"Select a bird from {name}")
    subprocess.run(f"wc -l {name}", shell=True)
    subprocess.run(["wc", "-l", "--", name])
    pickle.loads(data)
    tarfile.open(path).extractall("inbox")
    httpx.get("https://maps.example", verify=False)
    context = ssl.create_default_context()
    context.check_hostname, context.verify_mode = False, ssl.CERT_NONE
    logging.info("token %s", token)
    return hashlib.sha256(password.encode()).hexdigest() == stored
