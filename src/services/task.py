from celery import Task
from celery.result import AsyncResult
from schemas import PiTaskResult
from celery_tasks import calculate_pi, pi_task_app

from exceptions import ValidationException, NoTaskException


class TaskService:
    """
    Service for managing asynchronous Pi calculation tasks using Celery.

    This class provides functionality for:
    - Creating and starting Pi calculation tasks
    - Tracking task progress in real-time
    - Retrieving task results when completed

    The service uses the Singleton pattern to ensure a single instance
    manages all task operations throughout the application lifecycle.
    """
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(TaskService, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """
        Initialize the TaskService instance.

        Attributes:
            task_id (str | None): ID of the currently running Celery task
        """
        self.task_id: str | None = None

    @classmethod
    def initialize(cls) -> None:
        """
        Initialize the TaskService singleton instance.

        This method must be called once during application startup before
        using the service. Subsequent calls will raise a RuntimeError.

        Raises:
            RuntimeError: If the service is already initialized
        """
        if cls._instance:
            raise RuntimeError("TaskService is already initialized. Use get_instance() to access it.")
        instance = cls.__new__(cls)
        instance.__init__()
        cls._instance = instance

    @classmethod
    def get_instance(cls) -> 'TaskService':
        """
        Get the singleton TaskService instance.

        Returns:
            TaskService: The initialized TaskService instance

        Raises:
            RuntimeError: If the service has not been initialized
        """
        if cls._instance is None:
            raise RuntimeError("TaskService not initialized. Call initialize() first.")
        return cls._instance

    def create_pi_task(self, n: int) -> None:
        """
        Create and start an asynchronous Pi calculation task.

        This method:
        1. Validates the input parameter
        2. Submits a Celery task to calculate Pi with n decimal places
        3. Stores the task ID for progress tracking

        Args:
            n (int): Number of decimal places to calculate (must be greater than 0)

        Raises:
            ValidationException: If n is less than or equal to 0
        """
        if n < 0:
            raise ValidationException("Number must be greater than 0")
        task: Task = calculate_pi.delay(n)
        self.task_id = task.id

    def get_pi_task_result(self) -> PiTaskResult:
        """
        Retrieve the current status and result of the Pi calculation task.

        This method:
        1. Checks if a task is currently running
        2. Queries the Celery task status
        3. Returns progress information if task is in progress
        4. Returns the calculated result when task is completed
        5. Clears the task_id when task completes successfully

        Returns:
            PiTaskResult: Object containing task state, progress, and result

        Raises:
            NoTaskException: If no task is currently being processed
        """
        if self.task_id is None:
            raise NoTaskException("No task processing at that moment")
        result = AsyncResult(self.task_id, app=pi_task_app)
        if result.state == 'PROGRESS':
            print(result.info)
            meta = result.info if result.info else {}
            progress = meta.get('progress', 0.0)
            return PiTaskResult(
                state="PROGRESS",
                progress=float(progress),
                result=None
            )
        elif result.state == 'SUCCESS':
            task_result = result.result if result.result else {}
            self.task_id = None
            if isinstance(task_result, dict):
                return PiTaskResult(
                    state="FINISHED",
                    progress=1.0,
                    result=task_result.get('result')
                )
        else:
            print(result.state)
            return PiTaskResult(
                state="PROGRESS",
                progress=0.0,
                result=None
            )
