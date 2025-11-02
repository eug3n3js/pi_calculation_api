from pydantic import BaseModel


class PiTaskResult(BaseModel):
    """
    Model representing the result of a Pi calculation task.

    Attributes:
        state (str): Current state of the task ("PROGRESS" or "FINISHED")
        progress (float): Task completion progress as a float between 0.0 and 1.0
        result (float | str | None): Calculated Pi value. 
            - float for n ≤ 15 to preserve standard precision
            - str for n > 15 to preserve high precision
            - None when task is still in progress
    """
    state: str
    progress: float
    result: float | str | None = None
