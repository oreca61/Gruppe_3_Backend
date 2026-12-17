import os

from fastapi import Header, HTTPException, status


def check_api_key(api_key: str = Header(default=None)):
    # Der Schlüssel steht NICHT im Code, sondern in der Umgebungsvariable API_KEY
    expected = os.getenv("API_KEY")

    if not expected:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API-Schlüssel ist auf dem Server nicht gesetzt")

    if api_key != expected:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Ungültiger oder fehlender API-Schlüssel")