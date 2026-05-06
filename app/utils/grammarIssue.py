import httpx


async def check_grammar(text: str):
    url = "https://api.languagetool.org/v2/check"

    data = {
        "text": text,
        "language": "en-US"
    }

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(url, data=data)
            response.raise_for_status()

            result = response.json()

    except Exception as e:
        print("Grammar API error:", e)
        return []

    issues = []

    for match in result.get("matches", []):
        replacements = match.get("replacements", [])

        issues.append({
            "message": match.get("message"),
            "suggestion": replacements[0]["value"] if replacements else None,
            "offset": match.get("offset"),
            "length": match.get("length")
        })

    return issues