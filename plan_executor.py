from plan import Plan
from task import Task


TASK_PROMPT = """
            You are a task execution agent.
            Execute only the assigned task.
            Use the overall objective to understand its purpose.
            Use dependency results as context.
            Do not invent missing information.
            Return the result of the assigned task.
            """

class PlanExecutor:

    def __init__(self, llm):
        self.llm = llm

    def execute(self, plan: Plan):

        while plan.execution_status!="completed" and plan.execution_status!="failed" :

            #returns pending tasks ready to run
            ready_tasks = plan.get_ready_tasks()

            #if there are no pending tasks
            if not ready_tasks:
                 raise RuntimeError("No ready tasks available in a non-terminal plan")


            for task in ready_tasks:
                task.execution_status="running"
              
                try:
                    dependency_results=plan.get_dependency_results(task)    
                    task.result=self.execute_task(task,dependency_results,plan.objective)
                except Exception as e:
                    task.execution_status="failed"
                    task.result= str(e)
                    print(str(e))
                    break
                task.execution_status="completed"




    def build_task_messages(self,task: Task,dependency_results: dict[str, str | None],objective: str) -> list[dict[str, str]]:
        
        user_prompt = f"""
            Overall objective:
            {objective}

            Task instruction:
            {task.instruction}

            Dependency results:
            {dependency_results}
            """
         
        
        task_message = [
            {"role": "system", "content": TASK_PROMPT},
            {"role": "user", "content": user_prompt}
        ]    
        return task_message                                                                           

            
    def execute_task(self,task: Task, dependency_results: dict [str,str | None],objective: str) ->str:
        task_messages=self.build_task_messages(task,dependency_results,objective)
        response=self.llm.call_model(task_messages,available_tools=None)
        print(task.instruction)
        print(task.id, "executed successfully")
        print(dependency_results)
        return response.message.content
   
