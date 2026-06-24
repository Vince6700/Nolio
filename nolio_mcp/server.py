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


if __name__ == "__main__":
    mcp.run()
