from task import Task


task_a = Task(instruction="Calculate monthly revenue")

task_b = Task(instruction="Calculate annual revenue", dependencies=[task_a.id])

assert task_a.dependencies == []
assert task_a.id != task_b.id
assert task_a.id in task_b.dependencies
assert task_a.execution_status == "pending" and task_b.execution_status == "pending"
assert task_a.result is None and task_b.result is None
assert task_a.dependencies is not task_b.dependencies

print("All task tests passed.")