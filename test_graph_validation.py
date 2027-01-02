from task import Task
from plan import Plan



task_d= Task(instruction="Calculate monthly revenue",id="task_d",dependencies=["task_a"])
task_b= Task(instruction="Calculate monthly revenue",id="task_b",dependencies=[task_d.id])
task_c= Task(instruction="Calculate monthly revenue",id="task_c",dependencies=[task_d.id])
task_a= Task(instruction="Calculate annual revenue",id="task_a",dependencies=[task_b.id,task_c.id])

task_list = [task_a,task_b,task_c,task_d]
plan = Plan(objective="Evaluate the profitability of an online store",tasks=task_list)

visiting = set()
visited =set()
task_map = {task.id: task for task in plan.tasks}

def visit(task: Task) -> None:
    print("visiting",visiting)
    print (len(visiting))
  
    if task.id in visiting:
        raise ValueError(f"Circular dependency detected: {task.id}")
    if task.id in visited:
        return
    print(task)
    visiting.add(task.id)
    print("Visiting: ",task.id)

    for dependency in task.dependencies:
       
        
        visit(task_map[dependency])
    visited.add(task.id)
    print("visited",visited)
    print("visiting2",visiting)
    print (len(visiting))
    
    visiting.remove(task.id)
    

for task in plan.tasks:
    visit(task)



    
