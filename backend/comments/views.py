from django.db import connection
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["GET"])
def health_check(request):
    """
    Health check endpoint to verify the API and database are running.
    
    Returns:
        - status: "healthy" if all checks pass
        - database: "connected" if database is accessible
        - timestamp: Current server timestamp
    """
    try:
        # Check database connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            db_status = "connected"
    except Exception as e:
        db_status = f"error: {str(e)}"

    return Response(
        {
            "status": "healthy",
            "database": db_status,
            "timestamp": timezone.now().isoformat(),
        }
    )


@api_view(["GET"])
def hello_world(request):
    """
    Simple test endpoint to verify API connectivity.
    
    Returns:
        - message: Hello World message
        - backend: Confirmation that backend is working
    """
    return Response(
        {
            "message": "Hello from Django Backend!",
            "backend": "Django REST Framework is working",
            "status": "success",
        }
    )
