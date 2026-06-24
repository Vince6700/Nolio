from mcp.server.fastmcp import FastMCP

from . import auth, client

mcp = FastMCP("nolio")


@mcp.tool()
def nolio_auth() -> str:
    """
    Authenticate with Nolio via OAuth 2.0.
    Opens your browser, waits for the callback, and saves tokens locally.
    Run this once before using any other Nolio tool.
    """
    return auth.login()


@mcp.tool()
def get_profile() -> dict:
    """Get the profile of the authenticated coach."""
    return client.get("/get/user/")


@mcp.tool()
def get_athletes(limit: int = 30) -> list:
    """
    Get the list of athletes managed by the coach.

    Args:
        limit: Number of results (max 300, default 30).
    """
    return client.get("/get/athletes/", {"limit": limit})


@mcp.tool()
def get_workouts(
    athlete_id: int = None,
    from_date: str = None,
    to_date: str = None,
    limit: int = 30,
) -> list:
    """
    Get completed workouts.

    Args:
        athlete_id: Nolio athlete ID. Omit to get the coach's own workouts.
        from_date: Start date (YYYY-MM-DD).
        to_date: End date (YYYY-MM-DD).
        limit: Number of results (max 300, default 30).
    """
    return client.get("/get/training/", {
        "athlete_id": athlete_id,
        "from": from_date,
        "to": to_date,
        "limit": limit,
    })


@mcp.tool()
def get_workout_detail(workout_id: int) -> dict:
    """
    Get full details for a single completed workout.

    Args:
        workout_id: Nolio workout ID.
    """
    return client.get("/get/training/info/", {"id": workout_id})


@mcp.tool()
def get_planned_workouts(
    athlete_id: int = None,
    from_date: str = None,
    to_date: str = None,
    limit: int = 30,
) -> list:
    """
    Get planned workouts.

    Args:
        athlete_id: Nolio athlete ID. Omit to get the coach's own planned workouts.
        from_date: Start date (YYYY-MM-DD).
        to_date: End date (YYYY-MM-DD).
        limit: Number of results (max 300, default 30).
    """
    return client.get("/get/planned/training/", {
        "athlete_id": athlete_id,
        "from": from_date,
        "to": to_date,
        "limit": limit,
    })


@mcp.tool()
def reply_to_workout(
    content: str,
    workout_id: int = None,
    id_partner: str = None,
    athlete_id: int = None,
) -> dict:
    """
    Reply to an athlete's comment on a workout (training message).

    Args:
        content: Message text (max 10,000 characters).
        workout_id: Nolio training ID. Either this or id_partner is required.
        id_partner: Your own training ID (partner key). Either this or workout_id is required.
        athlete_id: Nolio athlete ID. Omit to post as a message on the coach's own workout.
    """
    if workout_id is None and id_partner is None:
        raise ValueError("Either workout_id or id_partner is required.")
    return client.post("/create/training/message/", {
        "content": content,
        "id_training": workout_id,
        "id_partner": id_partner,
        "athlete_id": athlete_id,
    })


@mcp.tool()
def get_records(
    cat: str,
    record_type: str,
    from_date: str = None,
    to_date: str = None,
    sports: str = None,
    items: str = None,
    athlete_id: int = None,
) -> list:
    """
    Get personal records (best efforts).

    Note: this endpoint has a stricter rate limit (20 req/min) than the rest of the API.

    Args:
        cat: Record category — one of ppr, phrr, par, ptr, pvar, pcadr.
        record_type: "time" (best value over duration) or "distance" (best value over distance).
        from_date: Start date (YYYY-MM-DD).
        to_date: End date (YYYY-MM-DD).
        sports: Comma-separated sport IDs (e.g. "9,23").
        items: Comma-separated durations/distances (e.g. "300,1200").
        athlete_id: Nolio athlete ID. Omit to get the coach's own records.
    """
    return client.get("/get/records/", {
        "cat": cat,
        "record_type": record_type,
        "from": from_date,
        "to": to_date,
        "sports": sports,
        "items": items,
        "athlete_id": athlete_id,
    })


if __name__ == "__main__":
    mcp.run()
