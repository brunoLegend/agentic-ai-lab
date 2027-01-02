from pydantic import   BaseModel, Field
import uuid
from task import Task
from pydantic import model_validator

class Plan (BaseModel):
    id : str = Field(default_factory=lambda: str(uuid.uuid4()))
    objective: str = Field (min_length=1)
    tasks: list[Task] = Field(min_length=1)
    
    @property
    def execution_status(self) -> str:
        
            if any (task.execution_status== "failed" for task in self.tasks ) :
                return "failed"
            elif all(task.execution_status== "completed" for task in self.tasks ):
                return "completed"
            elif all(task.execution_status== "pending" for task in self.tasks ):
                return "pending"
            else: 
                return "running"
    
    def get_ready_tasks(self) ->list[Task]:

        task_map = {task.id: task for task in self.tasks}
        ready_tasks =[]

        for task in self.tasks:
            if task.execution_status == "pending" and all(task_map[dependency].execution_status=="completed" for dependency in task.dependencies):
                ready_tasks.append(task)

        return ready_tasks

    def get_dependency_results(self, task: Task) -> dict [str,str | None]:
        #task_id ->dependency
        dependency_results = {}

        task_map = {task.id: task for task in self.tasks}

        for dependency in task.dependencies:
            dependency_results[dependency]=task_map[dependency].result
        return dependency_results





    @model_validator(mode="after")                       
    def validate_tasks(self) :

        task_map = {task.id: task for task in self.tasks}
        if len(task_map) != len(self.tasks):
            raise ValueError("Duplicate task IDs detected")
        
        visiting = set()
        visited =  set()

        

        for task in self.tasks:
             
            for dependency in task.dependencies:
                  
                if dependency not in task_map or dependency==task.id:
                   raise ValueError("Invalid task dependency")   
        
        for task in self.tasks:
            visit(task,visiting,visited, task_map)                    
        return self

def visit(task: Task, visiting: set[str], visited: set[str],task_map: dict[str,Task]) -> None:
   
  
    if task.id in visiting:
        raise ValueError(f"Circular dependency detected: {task.id}")
    if task.id in visited:
        return
   
    visiting.add(task.id)
   

    for dependency in task.dependencies:     
        visit(task_map[dependency],visiting,visited,task_map)
    visited.add(task.id) 
    visiting.remove(task.id)

