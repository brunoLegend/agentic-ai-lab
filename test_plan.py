from plan import Plan
from task import Task



task_1= Task(instruction="Calculate annual revenue")
task_3= Task(instruction="Calculate monthly revenue")
task_2= Task(instruction="Calculate monthly revenue",dependencies=[task_3.id])

task_list = [task_1,task_2]
plan = Plan(objective="Evaluate the profitability of an online store",tasks=task_list)

assert plan.execution_status == "pending"

print("Task1 :", task_1.execution_status)
print("Task2 :", task_2.execution_status)
print(plan.execution_status)

task_1.execution_status = "running"
assert plan.execution_status == "running"

task_1.execution_status="completed"
assert plan.execution_status == "running"

task_2.execution_status="completed"
assert plan.execution_status == "completed"

task_2.execution_status="failed"
assert plan.execution_status == "failed"



print("All task tests passed.")