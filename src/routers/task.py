from fastapi import APIRouter, Query, Depends, status
from services import TaskService
from schemas import PiTaskResult

router = APIRouter(
    tags=["Pi Calculation Tasks"]
)


@router.get(
    "/calculate_pi",
    summary="Start Pi Calculation Task",
    description="Starts an asynchronous task to calculate Pi (π) with the specified number of decimal places.",
    response_model=None,
    responses={
        200: {
            "description": "Task started successfully"
        },
        422: {
            "description": "Validation error - number must be greater than 0",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Number must be greater than 0",
                        "type": "http_error"
                    }
                }
            }
        }
    }
)
async def create_pi_task(
    n: int = Query(
        ...,
        description="Number of decimal places to calculate (must be greater than 0)",
        example=200,
        gt=0
    ),
    task_service: TaskService = Depends(TaskService.get_instance)
) -> None:
    """
    Initiates a Celery task to calculate Pi with n decimal places.
    
    The calculation uses the Leibniz formula for π, which is computationally 
    intensive and runs asynchronously. Use the `/check_progress` endpoint 
    to monitor the task status.
    
    Args:
        n: Number of decimal places to calculate (must be > 0)
    
    Raises:
        ValidationException: If n is less than or equal to 0
    """
    task_service.create_pi_task(n)


@router.get(
    "/check_progress",
    summary="Check Task Progress",
    description="Returns the current status, progress, and result of the Pi calculation task.",
    response_model=PiTaskResult,
    responses={
        200: {
            "description": "Task status retrieved successfully",
            "model": PiTaskResult
        },
        400: {
            "description": "No task is currently running",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "No task processing at that moment",
                        "type": "http_error"
                    }
                }
            }
        }
    }
)
async def check_progress(
    task_service: TaskService = Depends(TaskService.get_instance)
) -> PiTaskResult:
    """
    Retrieves the status and result of the currently running Pi calculation task.
    
    Returns:
        PiTaskResult: Object containing task state, progress, and result
        
    Response States:
        - PROGRESS: Task is still running (progress: 0.0 to 1.0, result: null)
        - FINISHED: Task completed successfully (progress: 1.0, result: calculated Pi value)
    
    Result Format:
        - For n ≤ 15: Returns as float
        - For n > 15: Returns as string to preserve precision
        - null when task is still in progress
    
    Raises:
        NoTaskException: If no task is currently running
    """
    return task_service.get_pi_task_result()
