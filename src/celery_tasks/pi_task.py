from celery import Celery, Task
import time
import os
from decimal import Decimal, getcontext
from dotenv import load_dotenv

broker_url = os.getenv("CELERY_BROKER_URL")
result_backend = os.getenv("CELERY_RESULT_BACKEND")

app = Celery('tasks')
app.conf.broker_url = broker_url
app.conf.result_backend = result_backend
app.conf.task_serializer = "json"
app.conf.accept_content = ["json"]
app.conf.result_serializer = "json"
app.conf.task_time_limit = 30 * 60
app.conf.task_soft_time_limit = 25 * 60
app.conf.worker_prefetch_multiplier = 1
app.conf.worker_max_tasks_per_child = 1000
app.conf.task_routes = {
    'src.celery_tasks.pi_task.calculate_pi': {'queue': 'celery'}
}


@app.task(bind=True, name='src.celery_tasks.pi_task.calculate_pi')
def calculate_pi(task: Task, n):
    """
    Calculate Pi (π) with specified decimal precision using the Leibniz formula.

    This Celery task:
    1. Sets up high-precision Decimal arithmetic context
    2. Performs iterative calculation using the Leibniz series
    3. Updates task progress periodically during computation
    4. Returns the result rounded to n decimal places

    The Leibniz formula for π:
        π/4 = 1 - 1/3 + 1/5 - 1/7 + 1/9 - ...

    Args:
        task (Task): Celery task instance for progress updates
        n (int): Number of decimal places to calculate

    Returns:
        dict: Dictionary containing the calculated Pi value
            - 'result': float for n ≤ 15, str for n > 15
    """
    getcontext().prec = n + 10
    iterations = n * 1000
    pi_estimate = Decimal(0)
    for k in range(iterations):
        term = Decimal(4) / Decimal(2 * k + 1) * Decimal((-1) ** k)
        pi_estimate += term
        if k % 100 == 0:
            task.update_state(
                state='PROGRESS',
                meta={'progress': k / iterations}
            )
            time.sleep(0.001)
    rounded_pi = round(pi_estimate, n)
    pi_str = f"{rounded_pi:.{n}f}"
    
    if n <= 15:
        return {
            'result': float(pi_str)
        }
    else:
        return {
            'result': pi_str
        }
